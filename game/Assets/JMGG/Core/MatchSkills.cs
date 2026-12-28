using System;
using System.Collections.Generic;

namespace JMGG.Core
{
    // 캐릭터 6종의 QWERT
    public partial class Match
    {
        float Pct(Player p, int k) => spec.raw["character"][p.ch.name]["skills"][CharDef.Keys[k].ToString()][0].F / 100;
        public float Cooldown(Player p, int k) => spec.raw["character"][p.ch.name]["skills"][CharDef.Keys[k].ToString()][1].F / (1 + Haste(p));
        /// <summary>표에는 합계 피해가 적혀 있다. 여러 번 나눠 때리는 스킬은 횟수로 나눈다.</summary>
        static int Ticks(string skill) => skill == "하늘 사냥" ? 5 : skill == "산성 웅덩이" ? 4 : skill == "매 날리기" ? 3 : skill == "치유의 노래" ? 6 : 1;
        public string Describe(Player p, int k) { var s = p.ch.def.skills[k]; float v = Pct(p, k) * 100; return string.Format(s.desc, Math.Round(v), Math.Round(v / Ticks(s.name))); }

        /// <summary>스킬을 쓴다. aim은 마우스가 가리키는 바닥 위치다.</summary>
        public bool UseSkill(Player p, int k, V2 aim)
        {
            if (!Can(p) || !p.unlocked[k] || p.cd[k] > 0 || now < p.holdUntil || now < p.dashEnd) return false;
            var s = p.ch.def.skills[k]; var d = aim - p.pos; var dir = d.Len > .1f ? d.Norm : p.dir; V2 at = p.pos; Enemy target = null; float dist = 0;
            switch (s.cast)
            {
                case Cast.Dir: at = p.pos + dir * s.range; dist = s.range; break;
                case Cast.Point: dist = Math.Min(d.Len, s.range); at = p.pos + dir * dist; break;
                case Cast.Target:
                    float best = 999; foreach (var e in enemies) { float g = V2.Dist(e.pos, aim); if (!e.dead && V2.Dist(e.pos, p.pos) - e.radius <= s.range && g < best) { best = g; target = e; } }
                    if (target == null) { Say("닿는 곳에 적이 없습니다"); return false; }
                    at = target.pos; dir = (at - p.pos).Norm; dist = V2.Dist(at, p.pos); break;
            }
            Unit attachTo = s.attach ? p : null;
            if (s.name == "수호의 노래") attachTo = p.away && V2.Dist(aim, core.pos) <= core.radius + 1 ? core : NearestAlly(aim, p);
            p.dir = dir; p.cd[k] = p.cdMax[k] = Cooldown(p, k); p.holdUntil = now + s.HoldTime; p.channel = 0; if (s.HoldTime > .1f) p.hasMove = false;
            Emit(new GameEvent { type = Ev.Cast, unit = p, other = attachTo, key = k, pos = at, dir = dir, value = dist });
            Run(p, k, s, dir, at, dist, target, attachTo); return true;
        }

        Unit NearestAlly(V2 at, Player self) { Unit best = self; float d = 3; foreach (var p in players) if (!p.dead && V2.Dist(p.pos, at) < d) { d = V2.Dist(p.pos, at); best = p; } return best; }

        void Dash(Player p, V2 to, float start, float end) { int w = p.warps; After(start, () => { if (p.warps != w) return; p.dashFrom = p.pos; p.dashTo = Clamp(to, p.radius); p.dashStart = now; p.dashEnd = now + end - start; }); }

        List<Enemy> InCircle(V2 at, float r) { var l = new List<Enemy>(); foreach (var e in enemies) if (!e.dead && V2.Dist(e.pos, at) <= r + e.radius) l.Add(e); return l; }
        List<Enemy> InLine(V2 a, V2 b, float half) { var l = new List<Enemy>(); foreach (var e in enemies) if (!e.dead && V2.DistToSegment(e.pos, a, b) <= half + e.radius) l.Add(e); return l; }
        List<Enemy> InCone(V2 at, V2 dir, float r, float half)
        {
            var l = new List<Enemy>(); float c = (float)Math.Cos(half * Math.PI / 180);
            foreach (var e in InCircle(at, r)) if (V2.Dist(e.pos, at) < e.radius + .3f || V2.Dot((e.pos - at).Norm, dir) >= c) l.Add(e);
            return l;
        }
        void HitAll(Player p, List<Enemy> l, float pct) { foreach (var e in l) Hit(p, e, pct); }
        void Taunt(Player p, List<Enemy> l, float seconds) { foreach (var e in l) if (!e.dead) { e.tauntedBy = p; e.tauntUntil = now + seconds; e.angry = true; } }

        /// <summary>연금술사의 약병. 5초 안에 다른 약병이 겹치면 터진다.</summary>
        void Flask(Player p, int kind, V2 at, float r, float pct)
        {
            foreach (var e in InCircle(at, r))
            {
                bool react = e.lastFlask >= 0 && e.lastFlask != kind && now - e.flaskAt <= 5 && now - e.reactAt >= 5;
                e.lastFlask = kind; e.flaskAt = now; Hit(p, e, pct);
                if (react && !e.dead) { e.reactAt = now; Emit(new GameEvent { type = Ev.React, unit = e, pos = e.pos, text = "혼합!" }); Hit(p, e, .8f); }
            }
        }

        void Run(Player p, int k, SkillDef s, V2 dir, V2 at, float dist, Enemy target, Unit ally)
        {
            float pct = Pct(p, k), hit = s.HitDelay, sp = s.speed; V2 from = p.pos; int n = Ticks(s.name);
            switch (s.name)
            {
                // ----- 매사냥꾼 -----
                case "관통 화살": After(hit, () => HitAll(p, InLine(from, at, s.radius), pct)); break;
                case "매 날리기": case "하늘 사냥": for (int i = 0; i < n; i++) After(hit + i, () => HitAll(p, InCircle(at, s.radius), pct / n)); break;
                case "뒤로 뛰기":
                    Dash(p, from - dir * 5, .08f / sp, .42f / sp); After(hit, () => HitAll(p, InCone(from, dir, s.range, 40), pct)); After(.42f / sp, () => p.Add(Buff.MoveSpeed, .2f, now, 2)); break;
                case "강한 한 발": After(hit, () => Hit(p, target, pct)); break;

                // ----- 쾌검사 -----
                case "찌르기": After(hit, () => HitAll(p, InLine(from, at, s.radius), pct)); break;
                case "돌진 찌르기": Dash(p, from + dir * 5, .27f / sp, .44f / sp); After(hit, () => HitAll(p, InLine(from, at, s.radius), pct)); break;
                case "받아치기": p.Add(Buff.Guard, .6f, now, 1.5f); After(hit, () => { if (!p.dead) HitAll(p, InCone(p.pos, p.dir, s.radius, 80), pct); }); break;
                case "연속 찌르기":
                    p.holdUntil = now + .15f; p.channel = ++channelId; int ch = p.channel;
                    for (int i = 0; i < 10; i++) { bool last = i == 9; After(hit + i * .186f, () => { HitAll(p, InLine(p.pos, p.pos + p.dir * s.range, s.radius), pct / 10); if (last) p.channel = 0; }, p, ch); }
                    break;
                case "결정타":
                    if (dist > 1.8f) Dash(p, at - dir * 1.6f, .86f / sp, .97f / sp);
                    After(hit, () => { if (!target.dead) Hit(p, target, 7 * (target.hp <= target.maxHp * .3f ? 1.5f : 1)); }); break;

                // ----- 연금술사 -----
                case "화염병": case "서리 약병": case "대폭발": After(hit, () => Flask(p, k, at, s.radius, pct)); break;
                case "산성 웅덩이": for (int i = 0; i < n; i++) After(hit + i, () => Flask(p, k, at, s.radius, pct / n)); break;
                case "연막 도약": Dash(p, from + dir * 6, .08f / sp, .5f / sp); p.Add(Buff.Guard, .3f, now, 2 + hit); break;

                // ----- 방벽기사 -----
                case "방패치기": After(hit, () => { var l = InCone(from, dir, s.radius, 60); HitAll(p, l, pct); foreach (var e in l) e.Add(Buff.Stun, 1, now, 1); }); break;
                case "방벽 세우기": After(hit, () => { var c = from + dir * s.range; walls.Add(new Wall { a = c - dir.Right * s.radius, b = c + dir.Right * s.radius, until = now + 4 }); }); break;
                case "도발": After(hit, () => { if (p.dead) return; Taunt(p, InCircle(p.pos, s.radius), 3); p.Add(Buff.Armor, 3, now, 4); }); break;
                case "내려찍기": After(hit, () => { var l = InCircle(from, s.radius); HitAll(p, l, pct); foreach (var e in l) e.Add(Buff.Slow, .4f, now, 2); }); break;
                case "철옹성": After(hit, () => { HitAll(p, InCircle(from, s.radius), pct); fields.Add(new Field { pos = from, radius = s.radius, until = now + 8, guard = .4f }); }); break;

                // ----- 검투사 -----
                case "철퇴 휘두르기": After(hit, () => HitAll(p, InCone(from, dir, s.radius, 95), pct)); break;
                case "사슬 던지기":
                    After(hit, () => { if (target.dead) return; Hit(p, target, pct); target.Add(Buff.Stun, 1, now, .45f); target.angry = true; });
                    for (int i = 1; i <= 12; i++) { float f = i / 12f; V2 start = target.pos; After(hit + f * .3f, () => { if (!target.dead) target.pos = V2.Lerp(start, from + dir * (1.4f + target.radius), f); }); }
                    break;
                case "도약 강타": Dash(p, at, .08f / sp, .49f / sp); After(hit, () => { var l = InCircle(at, s.radius); HitAll(p, l, pct); Taunt(p, l, 2); }); break;
                case "전투 함성": After(hit, () => { if (p.dead) return; HitAll(p, InCircle(p.pos, s.radius), pct); p.Add(Buff.Guard, .35f, now, 4); Heal(p, (p.maxHp - p.hp) * .15f * Support(p), p); }); break;
                case "사슬 투기장":
                    After(hit, () => { var l = InCircle(from, s.radius); HitAll(p, l, pct); p.Add(Buff.AttackSpeed, .5f, now, 8); fields.Add(new Field { pos = from, radius = s.radius, until = now + 8, caged = new HashSet<Enemy>(l) }); }); break;

                // ----- 음유시인 -----
                case "울림 화살":
                    After(hit, () =>
                    {
                        if (target.dead) return; Hit(p, target, pct);
                        Player low = null; foreach (var o in players) if (!o.dead && V2.Dist(o.pos, p.pos) <= 12 && (low == null || o.hp / o.maxHp < low.hp / low.maxHp)) low = o;
                        if (low != null) Heal(low, low.maxHp * .04f * Support(p), p);
                    }); break;
                case "수호의 노래": After(hit, () => { if (ally.dead) return; ally.shield = p.maxHp * .2f * Support(p); ally.shieldUntil = now + 4; }); break;
                case "불협화음": After(hit, () => { var l = InCircle(at, s.radius); HitAll(p, l, pct); foreach (var e in l) e.Add(Buff.Weak, .15f, now, 5); }); break;
                case "치유의 노래":
                    for (int i = 0; i < n; i++) After(hit + i, () => { if (p.dead) return; HitAll(p, InCircle(p.pos, s.radius), pct / n); foreach (var o in players) if (V2.Dist(o.pos, p.pos) <= s.radius) Heal(o, o.maxHp * .02f * Support(p), p); }); break;
                case "영웅의 노래":
                    After(hit, () =>
                    {
                        foreach (var o in players) if (V2.Dist(o.pos, p.pos) <= s.radius) { if (o.dead) Revive(o, .3f); else Heal(o, o.maxHp * .3f * Support(p), p); }
                        var l = InCircle(p.pos, s.radius); HitAll(p, l, pct); foreach (var e in l) e.Add(Buff.Weak, .2f, now, 5);
                    }); break;
                default: throw new InvalidOperationException("동작이 없는 스킬입니다: " + s.name);
            }
        }
    }
}
