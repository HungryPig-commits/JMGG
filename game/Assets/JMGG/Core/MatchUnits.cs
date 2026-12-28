using System;

namespace JMGG.Core
{
    // 플레이어와 적의 움직임, 기본 공격, 피해 계산
    public partial class Match
    {
        const float Windup = .22f; // 적이 휘두르기 시작해서 맞을 때까지. 이 사이에 벗어나면 피한다

        void TickPlayer(Player p)
        {
            if (p.dead) { if (now >= p.respawnAt) { V2 at = phase == Phase.Prep ? p.Home : core.pos + new V2(0, -4); p.pos = p.prev = at; Revive(p, 1); } return; }
            p.hp = Math.Min(p.maxHp, p.hp + p.maxHp * Regen(p) * Step);
            for (int i = 0; i < 5; i++) p.cd[i] = Math.Max(0, p.cd[i] - Step);
            if (now < p.dashEnd) { p.pos = Clamp(V2.Lerp(p.dashFrom, p.dashTo, Math.Max(0, Math.Min(1, (now - p.dashStart) / (p.dashEnd - p.dashStart)))), p.radius); return; }
            if (p.dashEnd > 0) { p.pos = Clamp(p.dashTo, p.radius); p.dashEnd = 0; }
            if (p.ch.def.id == "Swiftblade") TickOpening(p);
            if (now < p.holdUntil || p.channel != 0) return;
            if (p.focus != null && p.focus.dead) p.focus = null;

            // 적을 지정했으면 따라가고, 이동 명령이 있으면 먼저 움직이고, 가만히 있으면 가까운 적을 공격한다.
            var target = p.focus;
            if (target == null && (!p.hasMove || p.attackMove)) target = Nearest(p.pos, p.ch.range + (p.hasMove ? 0 : Math.Max(0, 4 - p.ch.range)));
            if (target != null)
            {
                float gap = V2.Dist(target.pos, p.pos) - target.radius;
                if (gap <= p.ch.range) { p.dir = (target.pos - p.pos).Norm; if (now >= p.nextAttack) Swing(p, target); return; }
                Walk(p, target.pos); return;
            }
            if (p.hasMove && Walk(p, p.moveTo)) p.hasMove = false;
        }

        bool Walk(Player p, V2 to)
        {
            var d = to - p.pos; float step = MoveSpeed(p) * Step; if (d.Len > .01f) p.dir = d.Norm;
            if (d.Len <= step) { p.pos = to; return true; }
            var before = p.pos; p.pos = Clamp(p.pos + d.Norm * step, p.radius);
            // 거점에 막히면 옆으로 돌아간다
            if (phase != Phase.Prep && V2.Dist(p.pos, before) < step * .7f && V2.Dist(p.pos, core.pos) < core.radius + p.radius + .1f)
            { var o = (p.pos - core.pos).Norm; var side = V2.Dot(o.Right, d) >= 0 ? o.Right : o.Right * -1; p.pos = Clamp(before + side * step, p.radius); }
            return false;
        }

        void Swing(Player p, Enemy target)
        {
            float itv = p.ch.interval / AttackSpeed(p); p.nextAttack = now + itv; p.attackCount++;
            Emit(new GameEvent { type = Ev.Attack, unit = p, other = target, value = AttackSpeed(p) });
            float pct = p.ch.basicPerSec * p.ch.interval, delay = Math.Min(.18f, itv * .35f); bool dive = p.ch.def.id == "Falconer" && p.attackCount % 5 == 0;
            string kind = p.ch.def.id;
            After(delay, () =>
            {
                if (p.dead || target.dead) return;
                if (p.ch.range > 3) shots.Add(new Shot { id = nextId++, pos = p.pos, prev = p.pos, dir = p.dir, from = p, to = target, speed = 22, left = 30, damage = pct, kind = kind });
                else Hit(p, target, pct);
                if (dive) { Emit(new GameEvent { type = Ev.Dive, unit = p, other = target, pos = target.pos }); After(.25f, () => Hit(p, target, 1)); }
            });
        }

        /// <summary>쾌검사의 빈틈. 6초마다 싸우는 적에게 생긴다.</summary>
        void TickOpening(Player p)
        {
            if (p.marked != null && (p.marked.dead || V2.Dist(p.marked.pos, p.pos) > 12)) p.marked = null;
            if (p.marked == null && now >= p.nextMark) p.marked = p.focus != null && !p.focus.dead ? p.focus : Nearest(p.pos, 5);
        }

        public Enemy Nearest(V2 at, float range, Enemy except = null)
        {
            Enemy best = null; float d = range;
            foreach (var e in enemies) { if (e.dead || e == except) continue; float g = V2.Dist(e.pos, at) - e.radius; if (g <= d) { d = g; best = e; } }
            return best;
        }

        // ---------- 적 ----------
        void TickEnemy(Enemy e)
        {
            if (e.Get(Buff.Stun, now) > 0) { if (e.casting != null) { e.castEnd += Step; e.mark.end += Step; } e.strikeAt = e.strikeAt > 0 ? e.strikeAt + Step : 0; return; }
            if (e.boss != null && TickBoss(e)) return;
            if (e.strikeAt > 0) { if (now >= e.strikeAt) { e.strikeAt = 0; Strike(e); } return; }

            var t = ChooseTarget(e); e.target = t;
            if (t == null) { if (V2.Dist(e.pos, e.home) > .3f && e.zoneOwner != null) Step1(e, e.home); return; }
            float gap = V2.Dist(t.pos, e.pos) - t.radius - (e.boss != null ? e.radius : 0);
            if (gap <= e.mob.range) { e.dir = (t.pos - e.pos).Norm; if (now >= e.nextAttack) { e.nextAttack = now + e.mob.interval; e.strikeAt = now + Windup; Emit(new GameEvent { type = Ev.Attack, unit = e, other = t, value = 1 }); } return; }
            Step1(e, t.pos);
        }

        Unit ChooseTarget(Enemy e)
        {
            if (e.tauntedBy != null && now < e.tauntUntil && !e.tauntedBy.dead) return e.tauntedBy;
            if (e.zoneOwner != null)
            {
                var o = e.zoneOwner; if (o.dead) { e.angry = false; return null; }
                float d = V2.Dist(o.pos, e.pos); if (d < 4) e.angry = true; if (V2.Dist(e.pos, e.home) > 11 && d > 5) e.angry = false;
                return e.angry ? o : null;
            }
            if (e.mob.aim == Spec.Aim.Base) return core;
            Player best = null; float near = e.mob.aim == Spec.Aim.PlayerThenBase && e.boss == null ? 8 : 999;
            foreach (var p in players) { float d = V2.Dist(p.pos, e.pos); if (!p.dead && d < near) { near = d; best = p; } }
            return best != null ? (Unit)best : core;
        }

        void Step1(Enemy e, V2 to)
        {
            var d = (to - e.pos).Norm; e.dir = d;
            var next = e.pos + d * (e.mob.move * (1 - e.Get(Buff.Slow, now)) * Step);
            foreach (var w in walls) if (V2.DistToSegment(next, w.a, w.b) < e.radius + .25f && V2.DistToSegment(next, w.a, w.b) < V2.DistToSegment(e.pos, w.a, w.b)) return;
            e.pos = next;
        }

        void Strike(Enemy e)
        {
            var t = e.target; if (t == null || t.dead) return;
            float dmg = e.atk * (e.boss != null ? e.boss.basicMult : 1);
            if (e.mob.range > 3) { shots.Add(new Shot { id = nextId++, pos = e.pos, prev = e.pos, dir = (t.pos - e.pos).Norm, from = e, speed = 11, left = e.mob.range + 4, damage = dmg, kind = "enemy" }); return; }
            float gap = V2.Dist(t.pos, e.pos) - t.radius - (e.boss != null ? e.radius : 0);
            if (gap <= e.mob.range + .35f) HurtBy(e, t, dmg);
        }

        // ---------- 보스 ----------
        bool TickBoss(Enemy b)
        {
            if (b.casting != null)
            {
                if (now < b.castEnd) return true;
                var c = b.casting; b.casting = null; Emit(new GameEvent { type = Ev.Boom, unit = b, pos = b.mark.pos, value = b.mark.radius, key = b.mark.inner > 0 ? 1 : 0, text = c.name });
                if (c.kind == "소환")
                {
                    int n = (int)Math.Round(5 * spec.EnemyCount(players.Count));
                    for (int i = 0; i < n; i++) MakeEnemy(spec.enemies["진흙 졸개"], Clamp(b.pos + V2.FromAngle(i * 360f / n) * 3, .5f));
                }
                else foreach (var p in players) if (!p.dead && b.mark.Contains(p.pos, p.radius * .5f)) HurtBy(b, p, b.atk * c.mult);
                b.nextAttack = Math.Max(b.nextAttack, now + .6f); return true;
            }
            if (b.strikeAt > 0) return false;
            for (int i = 0; i < b.patternAt.Length; i++)
            {
                if (now < b.patternAt[i]) continue;
                var c = b.boss.patterns[i]; var t = ChooseTarget(b); if (c.kind != "소환" && !(t is Player)) continue;
                if (c.name == "진흙 내려치기" && V2.Dist(t.pos, b.pos) > 6.5f) continue; // 닿을 만큼 다가간 뒤에 쓴다
                b.patternAt[i] = now + c.period; b.casting = c; b.castEnd = now + c.warn; b.dir = (t.pos - b.pos).Norm;
                bool wave = c.name == "진흙 파도";
                b.mark = new Telegraph { id = nextId++, pos = b.pos, dir = b.dir, radius = wave ? 9 : c.kind == "소환" ? 3.5f : 5 + b.radius, inner = wave ? 3 : 0, half = c.name == "진흙 내려치기" ? 75 : 180, start = now, end = b.castEnd };
                if (c.kind != "소환") telegraphs.Add(b.mark);
                Emit(new GameEvent { type = Ev.Attack, unit = b, other = t, value = 1, key = 1 }); if (c.kind != "소환") Say(b.name + ": " + c.name);
                return true;
            }
            return false;
        }

        // ---------- 겹치지 않게 밀기 ----------
        void Separate()
        {
            for (int i = 0; i < enemies.Count; i++)
            {
                var a = enemies[i]; if (a.dead) continue;
                for (int j = i + 1; j < enemies.Count; j++)
                {
                    var b = enemies[j]; if (b.dead) continue; var d = b.pos - a.pos; float need = (a.radius + b.radius) * .95f, l = d.Len; if (l >= need) continue;
                    if (l < .01f) d = V2.FromAngle(i * 73 + j * 31);
                    var push = d.Norm * ((need - l) * .5f); float wa = b.boss != null ? 2 : a.boss != null ? 0 : 1; a.pos -= push * wa; b.pos += push * (2 - wa);
                }
                foreach (var f in fields) if (f.caged != null && f.caged.Contains(a)) { var o = a.pos - f.pos; if (o.Len > f.radius - a.radius) a.pos = f.pos + o.Norm * (f.radius - a.radius); }
                if (a.zoneOwner == null) { var o = a.pos - core.pos; if (o.Len < core.radius + a.radius) a.pos = core.pos + o.Norm * (core.radius + a.radius); }
            }
        }

        void TickShots()
        {
            for (int i = shots.Count - 1; i >= 0; i--)
            {
                var s = shots[i]; float step = s.speed * Step; s.left -= step; bool gone = s.left <= 0;
                if (s.to != null) // 플레이어의 공격은 대상을 따라간다
                {
                    if (s.to.dead) gone = true;
                    else { s.dir = (s.to.pos - s.pos).Norm; if (V2.Dist(s.to.pos, s.pos) <= step + s.to.radius) { Hit((Player)s.from, (Enemy)s.to, s.damage); gone = true; } }
                }
                else
                {
                    foreach (var w in walls) if (V2.SegmentsCross(s.pos, s.pos + s.dir * step, w.a, w.b)) gone = true;
                    if (!gone) foreach (var p in players) if (!p.dead && V2.Dist(p.pos, s.pos) < p.radius + .15f) { HurtBy((Enemy)s.from, p, s.damage); gone = true; break; }
                    if (!gone && V2.Dist(core.pos, s.pos) < core.radius) { HurtBy((Enemy)s.from, core, s.damage); gone = true; }
                }
                s.pos += s.dir * step; if (gone) shots.RemoveAt(i);
            }
        }

        // ---------- 피해 ----------
        /// <summary>플레이어가 적에게 주는 피해. pct는 공격력의 배수(2.2는 220%)다.</summary>
        public void Hit(Player p, Enemy e, float pct)
        {
            if (e.dead || pct <= 0) return;
            if (p.marked == e) { p.marked = null; p.nextMark = now + 6; Emit(new GameEvent { type = Ev.React, unit = e, pos = e.pos, text = "빈틈!" }); Hit(p, e, 1.2f); if (e.dead) return; }
            float amp = p.ch.selfAmp; if (amp <= 1) foreach (var o in players) if (o != p && !o.dead && o.ch.allyAmp > 1 && V2.Dist(o.pos, p.pos) <= 8) { amp = o.ch.allyAmp; break; }
            bool crit = rng.NextDouble() < Crit(p);
            float dmg = AttackPower(p) * pct * amp * (crit ? spec.critDamage : 1) * spec.defBase / (spec.defBase + e.def);
            if (e.zoneOwner != null) dmg *= spec.HuntMult(p.ch.cls, p.tier[0]); else if (Solo) dmg *= spec.soloDealt;
            if (e.zoneOwner != null) foreach (var o in enemies) if (o.zoneOwner == e.zoneOwner && o.pack == e.pack) o.angry = true;
            p.dealt += Math.Min(dmg, e.hp); e.hp -= dmg; Emit(new GameEvent { type = Ev.Damage, unit = e, other = p, value = dmg, crit = crit, pos = e.pos });
            if (e.hp <= 0) Kill(e, p);
        }

        void Kill(Enemy e, Player by)
        {
            if (e.dead) return; e.dead = true; e.hp = 0; if (by != null) by.kills++;
            if (e.mark != null) telegraphs.Remove(e.mark);
            Emit(new GameEvent { type = Ev.Death, unit = e, pos = e.pos });
            if (e.zoneOwner != null) { GiveSilver(e.zoneOwner, e.mob.silver); GiveXp(e.zoneOwner, e.mob.xp); huntQueue.Add((now + spec.huntRespawn, e.zoneOwner, e.pack, e.slot)); }
        }

        void HurtBy(Enemy e, Unit t, float dmg)
        {
            if (phase != Phase.Prep && phase != Phase.Fight) return;
            dmg *= 1 - e.Get(Buff.Weak, now); if (t is Player p) HurtPlayer(p, dmg); else HurtCore(dmg);
        }

        float FieldGuard(Unit t, float extra) { float g = 0; foreach (var f in fields) if (f.guard > g && V2.Dist(f.pos, t.pos) <= f.radius + extra) g = f.guard; return g; }

        void HurtPlayer(Player p, float dmg)
        {
            if (p.dead) return;
            dmg *= spec.defBase / (spec.defBase + Defense(p)) * (1 - p.Get(Buff.Guard, now)) * (1 - FieldGuard(p, 0)); if (Solo && phase == Phase.Fight) dmg *= spec.soloTaken;
            if (p.ch.def.id == "Bulwark" && now >= p.nextBlock) { p.nextBlock = now + 5; dmg *= .5f; Emit(new GameEvent { type = Ev.Block, unit = p, pos = p.pos }); }
            p.taken += dmg; dmg = Absorb(p, dmg); p.hp -= dmg; Emit(new GameEvent { type = Ev.Damage, unit = p, value = dmg, pos = p.pos });
            if (p.hp > 0) return;
            p.hp = 0; p.dead = true; p.deaths++; p.channel = 0; p.hasMove = false; p.focus = null; p.dashEnd = 0; p.ClearBuffs();
            p.respawnAt = now + (Solo && phase == Phase.Fight ? spec.soloRespawn : spec.respawn); Emit(new GameEvent { type = Ev.Death, unit = p, pos = p.pos });
        }

        void HurtCore(float dmg)
        {
            dmg *= 1 - FieldGuard(core, core.radius); if (Solo) dmg *= spec.soloTaken;
            dmg = Absorb(core, dmg); core.hp = Math.Max(0, core.hp - dmg); if (dmg > .1f) Emit(new GameEvent { type = Ev.Damage, unit = core, value = dmg, pos = core.pos });
        }

        float Absorb(Unit u, float dmg) { float s = Math.Min(u.Shield(now), dmg); u.shield -= s; return dmg - s; }

        void Heal(Unit u, float v, Player by) { if (u.dead) return; v = Math.Min(v, u.maxHp - u.hp); if (v < .1f) return; u.hp += v; by.healed += v; Emit(new GameEvent { type = Ev.Heal, unit = u, value = v, pos = u.pos }); }

        void Revive(Player p, float ratio) { p.dead = false; p.hp = p.maxHp * ratio; p.holdUntil = 0; Emit(new GameEvent { type = Ev.Revive, unit = p, pos = p.pos }); }
    }
}
