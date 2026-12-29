using System;
using System.Collections.Generic;

namespace JMGG.Core
{
    public enum Phase { Prep, Fight, Reward, Victory, Defeat }

    /// <summary>
    /// 한 판의 규칙. 유니티를 쓰지 않아서 화면 없이도 돌아간다.
    /// 플레이어는 처음부터 여러 명으로 다루고, 피해와 보상은 모두 여기에서만 판정한다. 나중에 방장 PC가 이 클래스를 돌리면 협동이 된다.
    /// </summary>
    public partial class Match
    {
        public const float Step = 1f / 60;

        public readonly Spec spec; public readonly string difficulty; public readonly Random rng;
        public readonly List<Player> players = new List<Player>();
        public readonly List<Enemy> enemies = new List<Enemy>();
        public readonly List<Shot> shots = new List<Shot>();
        public readonly List<Wall> walls = new List<Wall>();
        public readonly List<Field> fields = new List<Field>();
        public readonly List<Telegraph> telegraphs = new List<Telegraph>();
        public readonly List<GameEvent> events = new List<GameEvent>();
        public readonly BaseCore core = new BaseCore();

        public float now, phaseEnd, phaseStart; public int stage = 1; public Phase phase;
        public Enemy boss;
        public int unlockedTier = 2;
        public readonly List<string> log = new List<string>(); // 스테이지별 기록

        class Task { public float at; public Action run; public Player owner; public int channel; }
        class SpawnPlan { public float at; public string mob; public int side; }
        readonly List<Task> tasks = new List<Task>();
        readonly List<SpawnPlan> plan = new List<SpawnPlan>();
        readonly List<(float at, Player owner, int slot)> huntQueue = new List<(float, Player, int)>();
        int nextId = 1, channelId; bool warned, returned;
        float hpCurve, atkCurve, diffHp, diffAtk;

        public bool Solo => players.Count == 1;
        public float TimeLeft => Math.Max(0, phaseEnd - now);
        public bool InPrep => phase == Phase.Prep;
        /// <summary>보스 스테이지 직전에 모두 신전으로 불러 모았는지.</summary>
        public bool Gathered { get; private set; }
        /// <summary>남은 적. 아직 나오지 않은 적도 센다.</summary>
        public int EnemiesLeft { get { int n = plan.Count; foreach (var e in enemies) if (e.zoneOwner == null) n++; return n; } }

        public Match(Spec spec, string difficulty, IEnumerable<int> characters, int seed)
        {
            this.spec = spec; this.difficulty = difficulty; rng = new Random(seed);
            diffHp = spec.DifficultyMult(difficulty, "hp"); diffAtk = spec.DifficultyMult(difficulty, "atk");
            core.id = nextId++;
            foreach (int c in characters)
            {
                var ch = spec.chars[c]; int i = players.Count;
                var p = new Player { id = nextId++, index = i, ch = ch, Home = new V2(i * Rules.ZoneSpacing, Rules.ZoneY), glovesHaste = ch.glovesHaste, trinket = ch.trinket, huntCount = spec.huntDefault };
                players.Add(p); Refresh(p); p.hp = p.maxHp; p.pos = p.prev = p.Home; for (int k = 0; k < p.huntCount; k++) SpawnHunt(p, k);
            }
            SetStage(1); core.hp = core.maxHp; BeginPrep();
        }

        // ---------- 진행 ----------
        public void Tick()
        {
            if (phase == Phase.Victory || phase == Phase.Defeat) return;
            now += Step;
            foreach (var p in players) p.prev = p.pos;
            foreach (var e in enemies) e.prev = e.pos;
            foreach (var s in shots) s.prev = s.pos;
            RunTasks();
            foreach (var p in players) TickPlayer(p);
            for (int i = 0; i < enemies.Count; i++) if (!enemies[i].dead) TickEnemy(enemies[i]);
            Separate(); TickShots();
            walls.RemoveAll(w => w.until <= now); fields.RemoveAll(f => f.until <= now); telegraphs.RemoveAll(t => t.end <= now); enemies.RemoveAll(e => e.dead);
            TickZones(); TickPortals(); TickPhase();
        }

        void TickPhase()
        {
            switch (phase)
            {
                case Phase.Prep:
                    bool bossNext = spec.IsBoss(stage), all = true; foreach (var p in players) all &= p.ready;
                    if (all && TimeLeft > Rules.GatherSeconds) phaseEnd = now + Rules.GatherSeconds;
                    if (!warned && TimeLeft <= Rules.GatherWarning) { warned = true; Say(bossNext ? "곧 보스가 옵니다. 시작 5초 전에 모두 신전으로 소집됩니다" : "곧 적이 몰려옵니다. 포탈을 타고 신전으로 가세요"); }
                    if (bossNext && !Gathered && TimeLeft <= Rules.GatherSeconds) Gather();
                    if (now >= phaseEnd) BeginFight();
                    break;
                case Phase.Fight: TickFight(); break;
                case Phase.Reward:
                    if (now < phaseEnd) break;
                    if (spec.IsBoss(stage) && !returned) { returned = true; foreach (var p in players) ReturnHome(p); if (stage >= Rules.LastStage) { phaseEnd = now + Rules.ReturnSeconds; break; } }
                    if (stage >= Rules.LastStage) End(true); else { SetStage(stage + 1); BeginPrep(); }
                    break;
            }
        }

        void SetStage(int s)
        {
            stage = s; hpCurve = spec.Curve(s, "hp_mult"); atkCurve = spec.Curve(s, "atk_mult");
            float ratio = core.maxHp > 0 ? core.hp / core.maxHp : 1;
            core.maxHp = spec.baseHp * atkCurve; core.hp = core.maxHp * ratio;
        }

        void SetPhase(Phase p, float seconds) { phase = p; phaseStart = now; phaseEnd = now + seconds; Emit(new GameEvent { type = Ev.Phase, key = (int)p }); }

        /// <summary>공용 전투구역의 적과 적의 공격을 모두 치운다. 본인 구역은 그대로 둔다.</summary>
        void ClearWave()
        {
            foreach (var e in enemies) if (e.zoneOwner == null && !e.dead) { e.dead = true; Emit(new GameEvent { type = Ev.Death, unit = e, pos = e.pos }); }
            enemies.RemoveAll(e => e.dead); shots.RemoveAll(s => s.to == null); telegraphs.Clear(); plan.Clear(); boss = null;
        }

        void BeginPrep() { ClearWave(); warned = returned = Gathered = false; foreach (var p in players) p.ready = false; SetPhase(Phase.Prep, spec.PrepSeconds(stage)); }

        void BeginFight()
        {
            bool isBoss = spec.IsBoss(stage); if (isBoss && !Gathered) Gather();
            ClearWave(); float limit = spec.LimitSeconds(stage), count = spec.EnemyCount(players.Count); SetPhase(Phase.Fight, limit);
            if (isBoss)
            {
                var b = spec.GetBoss(stage); boss = MakeEnemy(b, new V2(0, Rules.BossDistance)); boss.boss = b; boss.radius = 1.8f;
                boss.maxHp = boss.hp *= spec.BossHp(players.Count);
                boss.patternAt = new float[b.patterns.Count]; for (int i = 0; i < boss.patternAt.Length; i++) boss.patternAt[i] = now + 3 + b.patterns[i].period * .6f;
                Say(b.name + " 등장"); return;
            }
            // 멀리서 걸어오는 시간이 있어서 제한시간의 앞쪽 40% 안에 모두 나온다
            var wave = spec.Wave(stage);
            for (int k = 0; k < wave.Length; k++)
            {
                int n = (int)Math.Round(wave[k] * count);
                for (int i = 0; i < n; i++) { int g = i * 8 / n; plan.Add(new SpawnPlan { at = now + 1 + limit * .4f * g / 8 + i * .12f % 1, mob = spec.enemyOrder[k], side = g }); }
            }
            plan.Sort((a, b) => a.at.CompareTo(b.at));
            Say("스테이지 " + stage + " 시작. 적이 신전으로 몰려옵니다");
        }

        // ---------- 포탈과 소집 ----------
        /// <summary>본인 구역에서 신전으로 가는 포탈.</summary>
        public V2 PortalPos(Player p) => p.Home + new V2(-Rules.PortalDistance, 0);
        /// <summary>신전 옆에서 본인 구역으로 돌아가는 포탈.</summary>
        public V2 ReturnPos => core.pos + V2.FromAngle(225) * Rules.PortalDistance;
        /// <summary>보스 스테이지에는 포탈이 잠긴다. 돌아가는 포탈은 소집한 때부터 잠긴다.</summary>
        public bool PortalOpen => !(spec.IsBoss(stage) && phase != Phase.Prep);
        public bool ReturnOpen => PortalOpen && !Gathered;
        /// <summary>공용 전투구역에 살아 있는 사람 수.</summary>
        public int PlayersAtTemple { get { int n = 0; foreach (var p in players) if (p.away && !p.dead) n++; return n; } }

        void Warp(Player p, V2 at, bool away)
        {
            p.pos = p.prev = at; p.away = away; p.warps++; p.hasMove = false; p.focus = p.marked = null; p.channel = 0; p.dashEnd = 0; p.portalReady = now + 1;
            p.dir = (away ? core.pos - at : p.Home - at).Norm; Emit(new GameEvent { type = Ev.Warp, unit = p, pos = at });
        }

        /// <summary>보스 스테이지 직전에 모두 신전으로 옮긴다. 이때 쓰러져 있는 사람은 옮기지 않는다.</summary>
        void Gather()
        {
            Gathered = true; int n = players.Count;
            for (int i = 0; i < n; i++) { var p = players[i]; if (p.dead) SayTo(p, "쓰러져 있어서 신전으로 소집되지 못했습니다"); else if (!p.away) Warp(p, core.pos + V2.FromAngle(180 + (i - (n - 1) / 2f) * 35) * 6, true); }
        }

        /// <summary>보스를 잡은 뒤 본인 구역의 회복 샘으로 돌아온다. 쓰러져 있던 사람도 일어난다.</summary>
        void ReturnHome(Player p) { if (p.dead) Revive(p, 1); p.hp = p.maxHp; Warp(p, SpringPos(p), false); }

        void TickPortals()
        {
            foreach (var p in players)
            {
                if (p.dead || now < p.portalReady || V2.Dist(p.pos, p.away ? ReturnPos : PortalPos(p)) > Rules.PortalRadius) continue;
                if (p.away ? !ReturnOpen : !PortalOpen) { if (now >= p.portalNotice) { p.portalNotice = now + 3; SayTo(p, "알 수 없는 힘에 의해 포탈 사용이 불가능합니다"); } continue; }
                if (p.away) Warp(p, PortalPos(p) + new V2(3.5f, 0), false); else Warp(p, core.pos + new V2((p.index - (players.Count - 1) / 2f) * 1.5f, -6), true);
            }
        }

        /// <summary>적이 오는 방향. 싱글은 두 곳, 여럿이면 네 곳까지 늘어난다.</summary>
        public int Gates => Math.Min(4, players.Count + 1);
        public V2 GatePos(int i) => V2.FromAngle(Gates == 2 ? (i % 2 == 0 ? -45 : 45) : i % Gates * 360f / Gates) * Rules.SpawnDistance;

        void TickFight()
        {
            while (plan.Count > 0 && plan[0].at <= now)
            {
                var s = plan[0]; plan.RemoveAt(0);
                MakeEnemy(spec.enemies[s.mob], GatePos(s.side) + new V2(Rand(-3, 3), Rand(-3, 3)));
            }
            if (core.hp <= 0) { End(false); return; }
            bool cleared = boss != null ? boss.dead : EnemiesLeft == 0;
            if (cleared) { Reward(); return; }
            if (now < phaseEnd) return;
            if (boss != null)
            {
                if (!boss.enraged) { boss.enraged = true; Say("제한시간이 지났습니다. 보스가 신전을 직접 공격합니다"); }
                HurtCore(boss.atk * 2 * Step); if (core.hp <= 0) End(false); return;
            }
            float hit = 0; int left = 0;
            foreach (var e in enemies) if (e.zoneOwner == null) { hit += e.atk * spec.timeoutHits; left++; }
            foreach (var s in plan) { hit += spec.enemies[s.mob].atk * atkCurve * diffAtk * spec.timeoutHits; left++; }
            HurtCore(hit); Say("시간 초과. 남은 적 " + left + "마리가 신전을 공격했습니다");
            if (core.hp <= 0) End(false); else Reward();
        }

        void Reward()
        {
            Record();
            float silver = Rules.WaveSilver[Math.Min(stage, Rules.WaveSilver.Length) - 1];
            foreach (var p in players) { GiveSilver(p, silver); GiveXp(p, Rules.WaveXp); }
            if (spec.IsBoss(stage)) { core.hp = Math.Min(core.maxHp, core.hp + core.maxHp * spec.bossHeal); unlockedTier = Math.Min(6, unlockedTier + 1); }
            ClearWave();
            SetPhase(Phase.Reward, Rules.RewardSeconds); Say("스테이지 " + stage + " 방어 성공. 실버 +" + (int)silver);
        }

        void Record() => log.Add(stage + "스테이지 " + (now - phaseStart).ToString("0") + "초, 신전 " + (100 * Math.Max(0, core.hp) / core.maxHp).ToString("0") + "%");
        void End(bool win) { if (!win) Record(); SetPhase(win ? Phase.Victory : Phase.Defeat, 0); }

        // ---------- 본인 구역 ----------
        /// <summary>몬스터가 나오는 고정된 자리. 구역의 위쪽 한 곳이다.</summary>
        public V2 CampPos(Player p) => p.Home + new V2(0, Rules.CampDistance);
        public V2 SpringPos(Player p) => p.Home;
        public Spec.Mob HuntMob(Player p) => spec.hunt[p.huntStage - 1];

        /// <summary>사냥 스테이지를 고른다. 지금 있던 몬스터는 보상 없이 사라지고 잠시 뒤 새 몬스터가 나온다.</summary>
        public void ChooseHunt(Player p, int huntStage)
        {
            if (p.away || huntStage == p.huntStage || huntStage < 1 || huntStage > spec.hunt.Count) return;
            p.huntStage = huntStage; p.focus = null; p.marked = null; RemoveHunt(p, 0);
            for (int i = 0; i < p.huntCount; i++) huntQueue.Add((now + Rules.HuntSwitch, p, i));
            SayTo(p, "사냥 " + huntStage + "스테이지: " + HuntMob(p).name);
        }

        /// <summary>한 번에 나오는 마리 수를 고른다. 늘리면 모자란 만큼 더 나오고, 줄이면 남는 몬스터가 보상 없이 사라진다.</summary>
        public void ChooseHuntCount(Player p, int count)
        {
            if (p.away || count == p.huntCount || count < 1 || count > spec.huntMax) return;
            for (int i = p.huntCount; i < count; i++) huntQueue.Add((now + Rules.HuntSwitch, p, i));
            p.huntCount = count; RemoveHunt(p, count); SayTo(p, "몬스터 " + count + "마리 소환");
        }

        void RemoveHunt(Player p, int fromSlot) { foreach (var e in enemies) if (e.zoneOwner == p && e.slot >= fromSlot) e.dead = true; huntQueue.RemoveAll(q => q.owner == p && q.slot >= fromSlot); }

        void SpawnHunt(Player p, int slot)
        {
            var m = HuntMob(p); var e = MakeEnemy(m, CampPos(p) + V2.FromAngle(slot * 90 + 45) * (.7f + m.radius * 1.6f)); e.zoneOwner = p; e.slot = slot; e.home = e.pos;
            e.maxHp = e.hp = m.hp; e.atk = m.atk; e.dir = (p.Home - e.pos).Norm; // 웨이브 스테이지와 난이도 배수는 받지 않음
        }

        void TickZones()
        {
            for (int i = huntQueue.Count - 1; i >= 0; i--) if (huntQueue[i].at <= now) { var q = huntQueue[i]; huntQueue.RemoveAt(i); SpawnHunt(q.owner, q.slot); }
            foreach (var p in players)
            {
                if (p.dead || p.away || now < p.springReady || p.hp >= p.maxHp * .9f || V2.Dist(p.pos, SpringPos(p)) > spec.springRadius) continue;
                float v = Math.Min(p.maxHp - p.hp, p.maxHp * spec.springHeal); p.hp += v; p.springReady = now + spec.springCooldown; Emit(new GameEvent { type = Ev.Spring, unit = p, value = v, pos = p.pos });
            }
        }

        Enemy MakeEnemy(Spec.Mob m, V2 at)
        {
            var e = new Enemy { id = nextId++, mob = m, name = m.name, pos = at, prev = at, def = m.def, dir = (core.pos - at).Norm, radius = m.radius };
            e.maxHp = e.hp = m.hp * hpCurve * diffHp; e.atk = m.atk * atkCurve * diffAtk; enemies.Add(e);
            Emit(new GameEvent { type = Ev.Spawn, unit = e, pos = at }); return e;
        }

        // ---------- 명령 ----------
        bool Can(Player p) => !p.dead && (phase == Phase.Prep || phase == Phase.Fight || phase == Phase.Reward);

        public void Move(Player p, V2 to, bool attackMove = false)
        {
            if (!Can(p)) return;
            p.moveTo = Clamp(to, p.radius); p.hasMove = true; p.attackMove = attackMove; p.focus = null; p.channel = 0;
        }
        public void Attack(Player p, Enemy e) { if (Can(p) && e != null && !e.dead) { p.focus = e; p.hasMove = false; p.channel = 0; } }
        public void Stop(Player p) { p.hasMove = false; p.focus = null; p.channel = 0; }
        public void Ready(Player p) { if (InPrep) p.ready = true; }

        public float SkillPrice(int k) => (float)Math.Round(Rules.SkillCost[k] * Rules.SkillPrice / 5) * 5;
        public string WhyNotUnlock(Player p, int k) => p.unlocked[k] ? "이미 배웠습니다" : p.away ? "본인 구역에서만 배울 수 있습니다" : k == 4 && Rules.UltimateNeedsBoss && unlockedTier < 3 ? "첫 보스를 잡은 뒤에 배울 수 있습니다" : p.silver < SkillPrice(k) ? "실버가 모자랍니다" : null;
        public bool Unlock(Player p, int k)
        {
            string no = WhyNotUnlock(p, k); if (no != null) { Say(no); return false; }
            p.silver -= SkillPrice(k); p.unlocked[k] = true; Emit(new GameEvent { type = Ev.Bought, unit = p, text = p.ch.def.skills[k].name }); return true;
        }

        public int GearPrice(Slot s, int tier) => (s == Slot.Weapon ? Rules.WeaponCost : Rules.OtherCost)[tier - 1];
        public string WhyNotBuy(Player p, Slot s)
        {
            int t = p.tier[(int)s] + 1;
            return t > 6 ? "최고 등급입니다" : p.away ? "본인 구역에서만 살 수 있습니다" : t > unlockedTier ? spec.gear[t - 1].open + " 뒤에 열립니다" : p.silver < GearPrice(s, t) ? "실버가 모자랍니다" : null;
        }
        public bool Buy(Player p, Slot s)
        {
            string no = WhyNotBuy(p, s); if (no != null) { Say(no); return false; }
            int t = ++p.tier[(int)s]; p.silver -= GearPrice(s, t); Refresh(p); Emit(new GameEvent { type = Ev.Bought, unit = p, text = t + "등급 장비" }); return true;
        }
        /// <summary>장갑과 장신구의 종류를 바꾼다. 시제품에서는 비교해 보기 쉽게 본인 구역에서 공짜로 바꾼다.</summary>
        public void ChooseGloves(Player p, bool haste) { if (!p.away) { p.glovesHaste = haste; Refresh(p); } }
        public void ChooseTrinket(Player p, int kind) { if (!p.away) { p.trinket = kind; Refresh(p); } }

        // ---------- 시험 도구 ----------
        public void CheatSilver(Player p, float v) => GiveSilver(p, v);
        public void CheatSkipPhase() { if (phase == Phase.Prep) phaseEnd = now; else if (phase == Phase.Fight) { plan.Clear(); foreach (var e in enemies.ToArray()) if (e.zoneOwner == null) Kill(e, null); } }
        /// <summary>포탈 없이 신전과 본인 구역을 오간다.</summary>
        public void CheatWarp(Player p) { if (!p.dead) Warp(p, p.away ? SpringPos(p) : core.pos + new V2(0, -6), !p.away); }
        public void CheatStage(int s) { if (phase != Phase.Prep) return; SetStage(Math.Max(1, Math.Min(Rules.LastStage, s))); BeginPrep(); }

        // ---------- 성장 ----------
        void GiveSilver(Player p, float v)
        {
            int before = (int)p.silver; p.silver += v; p.silverEarned += v;
            if ((int)p.silver > before) Emit(new GameEvent { type = Ev.Silver, unit = p, value = (int)p.silver - before, pos = p.pos });
        }
        void GiveXp(Player p, float v)
        {
            if (p.level >= spec.maxLevel) return;
            p.xp += v;
            while (p.xp >= Rules.XpPerLevel && p.level < spec.maxLevel) { p.xp -= Rules.XpPerLevel; p.level++; Refresh(p); Emit(new GameEvent { type = Ev.LevelUp, unit = p, value = p.level }); }
        }

        Spec.Gear G(Player p, Slot s) => spec.gear[p.tier[(int)s] - 1];
        public float AttackPower(Player p) => spec.baseAttack * (float)Math.Pow(spec.atkPerLevel, p.level - 1) * G(p, Slot.Weapon).weapon;
        public float AttackSpeed(Player p) => 1 + (p.glovesHaste ? 0 : G(p, Slot.Gloves).atkSpeed) + p.Get(Buff.AttackSpeed, now);
        public float Haste(Player p) => p.glovesHaste ? G(p, Slot.Gloves).haste : 0;
        public float Crit(Player p) => spec.baseCrit + (p.trinket == 0 ? G(p, Slot.Trinket).crit : 0);
        public float Regen(Player p) => (spec.baseRegen + (p.trinket == 1 ? G(p, Slot.Trinket).regen : 0)) / 100;
        public float Support(Player p) => 1 + (p.trinket == 2 ? G(p, Slot.Trinket).support : 0);
        public float MoveSpeed(Player p) => p.ch.move * (1 + G(p, Slot.Boots).move + p.Get(Buff.MoveSpeed, now));
        public float Defense(Player p)
        {
            float d = p.ch.armor + G(p, Slot.Armor).def + p.Get(Buff.Armor, now);
            if (p.ch.def.id == "Gladiator") { int n = 0; foreach (var e in enemies) if (!e.dead && V2.Dist(e.pos, p.pos) <= 5 + e.radius) n++; d += Math.Min(4, n * .5f); }
            return d;
        }
        void Refresh(Player p)
        {
            float ratio = p.maxHp > 0 ? p.hp / p.maxHp : 1;
            p.maxHp = p.ch.hp * (float)Math.Pow(spec.hpPerLevel, p.level - 1) * G(p, Slot.Hat).hp; p.hp = p.maxHp * ratio;
        }

        // ---------- 도우미 ----------
        void Emit(GameEvent e) => events.Add(e);
        void Say(string s) => Emit(new GameEvent { type = Ev.Message, text = s });
        void SayTo(Player p, string s) => Emit(new GameEvent { type = Ev.Message, unit = p, text = s });
        float Rand(float a, float b) => a + (float)rng.NextDouble() * (b - a);
        void After(float seconds, Action run, Player owner = null, int channel = 0) => tasks.Add(new Task { at = now + seconds, run = run, owner = owner, channel = channel });
        void RunTasks()
        {
            for (int i = 0; i < tasks.Count; i++)
            {
                var t = tasks[i]; if (t.at > now) continue;
                tasks.RemoveAt(i--);
                if (t.channel == 0 || t.owner.channel == t.channel && !t.owner.dead) t.run();
            }
        }
        /// <summary>갈 수 있는 곳 밖으로 나가지 않게 한다. 신전 둘레와 본인 구역은 멀리 떨어져 있어서 가까운 쪽을 따른다.</summary>
        V2 Clamp(V2 p, float pad)
        {
            V2 c = core.pos; float r = Rules.ArenaRadius; bool home = p.y < (Rules.ZoneY + Rules.ZoneRadius - Rules.ArenaRadius) / 2;
            if (home) { r = Rules.ZoneRadius; c = players[0].Home; foreach (var q in players) if (V2.Dist(q.Home, p) < V2.Dist(c, p)) c = q.Home; }
            var d = p - c; if (d.Len > r - pad) p = c + d.Norm * (r - pad);
            if (!home) { d = p - core.pos; if (d.Len < core.radius + pad) p = core.pos + d.Norm * (core.radius + pad); }
            return p;
        }
    }
}
