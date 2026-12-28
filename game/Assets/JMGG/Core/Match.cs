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
        readonly List<(float at, Player owner, int camp, int slot)> huntQueue = new List<(float, Player, int, int)>();
        int nextId = 1, channelId; bool warned;
        float hpCurve, atkCurve, diffHp, diffAtk;

        public bool Solo => players.Count == 1;
        public float TimeLeft => Math.Max(0, phaseEnd - now);
        public bool InPrep => phase == Phase.Prep;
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
                var p = new Player { id = nextId++, index = i, ch = ch, Home = new V2(i * Rules.ZoneSpacing, Rules.ZoneY), glovesHaste = ch.glovesHaste, trinket = ch.trinket };
                players.Add(p); Refresh(p); p.hp = p.maxHp;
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
            TickPhase();
        }

        void TickPhase()
        {
            switch (phase)
            {
                case Phase.Prep:
                    TickZones();
                    if (!warned && TimeLeft <= Rules.GatherWarning) { warned = true; Say("잠시 뒤 거점으로 모입니다"); }
                    bool all = true; foreach (var p in players) all &= p.ready;
                    if (now >= phaseEnd || all) BeginFight();
                    break;
                case Phase.Fight: TickFight(); break;
                case Phase.Reward: if (now >= phaseEnd) { SetStage(stage + 1); BeginPrep(); } break;
            }
        }

        void SetStage(int s)
        {
            stage = s; hpCurve = spec.Curve(s, "hp_mult"); atkCurve = spec.Curve(s, "atk_mult");
            float ratio = core.maxHp > 0 ? core.hp / core.maxHp : 1;
            core.maxHp = spec.baseHp * atkCurve; core.hp = core.maxHp * ratio;
        }

        void SetPhase(Phase p, float seconds) { phase = p; phaseStart = now; phaseEnd = now + seconds; Emit(new GameEvent { type = Ev.Phase, key = (int)p }); }

        void ClearField()
        {
            foreach (var e in enemies) e.dead = true;
            enemies.Clear(); shots.Clear(); walls.Clear(); fields.Clear(); telegraphs.Clear(); tasks.Clear(); plan.Clear(); huntQueue.Clear(); boss = null; core.ClearBuffs();
            foreach (var p in players) { p.marked = null; p.focus = null; p.channel = 0; p.holdUntil = 0; p.dashEnd = 0; p.hasMove = false; p.ready = false; p.ClearBuffs(); }
        }

        void Place(Player p, V2 at) { p.pos = p.prev = at; p.hasMove = false; if (p.dead) Revive(p, 1); p.hp = p.maxHp; }

        void BeginPrep()
        {
            ClearField(); warned = false; SetPhase(Phase.Prep, spec.PrepSeconds(stage));
            foreach (var p in players) { Place(p, p.Home); FillCamps(p, 0); }
        }

        void BeginFight()
        {
            ClearField(); float limit = spec.LimitSeconds(stage); SetPhase(Phase.Fight, limit);
            for (int i = 0; i < players.Count; i++) Place(players[i], V2.FromAngle(180 + (i - (players.Count - 1) / 2f) * 35) * 5);
            float count = spec.EnemyCount(players.Count);
            if (spec.IsBoss(stage))
            {
                var b = spec.GetBoss(stage); boss = MakeEnemy(b, new V2(0, Rules.SpawnDistance - 4)); boss.boss = b; boss.radius = 1.8f;
                boss.maxHp = boss.hp *= spec.BossHp(players.Count);
                boss.patternAt = new float[b.patterns.Count]; for (int i = 0; i < boss.patternAt.Length; i++) boss.patternAt[i] = now + 3 + b.patterns[i].period * .6f;
                Say(b.name + " 등장"); return;
            }
            var wave = spec.Wave(stage);
            for (int k = 0; k < wave.Length; k++)
            {
                int n = (int)Math.Round(wave[k] * count);
                for (int i = 0; i < n; i++) { int g = i * 8 / n; plan.Add(new SpawnPlan { at = now + 1 + limit * .55f * g / 8 + i * .12f % 1, mob = spec.enemyOrder[k], side = g }); }
            }
            plan.Sort((a, b) => a.at.CompareTo(b.at));
            Say("스테이지 " + stage + " 시작");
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
                if (!boss.enraged) { boss.enraged = true; Say("제한시간이 지났습니다. 보스가 거점을 직접 공격합니다"); }
                HurtCore(boss.atk * 2 * Step); if (core.hp <= 0) End(false); return;
            }
            float hit = 0; int left = 0;
            foreach (var e in enemies) { hit += e.atk * spec.timeoutHits; left++; }
            foreach (var s in plan) { hit += spec.enemies[s.mob].atk * atkCurve * diffAtk * spec.timeoutHits; left++; }
            HurtCore(hit); Say("시간 초과. 남은 적 " + left + "마리가 거점을 공격했습니다");
            if (core.hp <= 0) End(false); else Reward();
        }

        void Reward()
        {
            Record();
            float silver = Rules.WaveSilver[Math.Min(stage, Rules.WaveSilver.Length) - 1];
            foreach (var p in players) { GiveSilver(p, silver); GiveXp(p, Rules.WaveXp); }
            if (spec.IsBoss(stage)) { core.hp = Math.Min(core.maxHp, core.hp + core.maxHp * spec.bossHeal); unlockedTier = Math.Min(6, unlockedTier + 1); }
            foreach (var e in enemies) if (!e.dead) { e.dead = true; Emit(new GameEvent { type = Ev.Death, unit = e, pos = e.pos }); }
            enemies.Clear(); shots.Clear(); telegraphs.Clear(); tasks.Clear(); plan.Clear(); foreach (var p in players) p.channel = 0;
            if (stage >= Rules.LastStage) { End(true); return; }
            SetPhase(Phase.Reward, Rules.RewardSeconds); Say("스테이지 " + stage + " 방어 성공. 실버 +" + (int)silver);
        }

        void Record() => log.Add(stage + "스테이지 " + (now - phaseStart).ToString("0") + "초, 거점 " + (100 * Math.Max(0, core.hp) / core.maxHp).ToString("0") + "%");
        void End(bool win) { if (!win) Record(); SetPhase(win ? Phase.Victory : Phase.Defeat, 0); }

        // ---------- 본인 구역 ----------
        /// <summary>몬스터가 나오는 고정된 자리. 구역의 왼쪽 위, 위, 오른쪽 위에 있다.</summary>
        public V2 CampPos(Player p, int camp) => p.Home + V2.FromAngle((camp - (spec.camps - 1) / 2f) * 75) * Rules.CampDistance;
        public V2 SpringPos(Player p) => p.Home + new V2(0, -7);
        public Spec.Mob HuntMob(Player p) => spec.hunt[p.huntStage - 1];

        /// <summary>사냥 스테이지를 고른다. 지금 있던 몬스터는 보상 없이 사라지고 잠시 뒤 새 몬스터가 나온다.</summary>
        public void ChooseHunt(Player p, int huntStage)
        {
            if (!InPrep || huntStage == p.huntStage || huntStage < 1 || huntStage > spec.hunt.Count) return;
            p.huntStage = huntStage; p.focus = null; p.marked = null;
            foreach (var e in enemies) if (e.zoneOwner == p) e.dead = true;
            huntQueue.RemoveAll(q => q.owner == p); FillCamps(p, Rules.HuntSwitch); Say("사냥 " + huntStage + "스테이지: " + HuntMob(p).name);
        }

        void FillCamps(Player p, float delay)
        {
            for (int c = 0; c < spec.camps; c++) for (int i = 0; i < HuntMob(p).pack; i++) if (delay > 0) huntQueue.Add((now + delay, p, c, i)); else SpawnHunt(p, c, i);
        }

        void SpawnHunt(Player p, int camp, int slot)
        {
            var m = HuntMob(p); var e = MakeEnemy(m, CampPos(p, camp) + V2.FromAngle(slot * 360f / m.pack + 60 * camp) * (m.pack > 1 ? .6f + m.radius * 1.6f : 0)); e.zoneOwner = p; e.pack = camp; e.slot = slot; e.home = e.pos;
            e.maxHp = e.hp = m.hp; e.atk = m.atk; e.dir = (p.Home - e.pos).Norm; // 웨이브 스테이지와 난이도 배수는 받지 않음
        }

        void TickZones()
        {
            for (int i = huntQueue.Count - 1; i >= 0; i--) if (huntQueue[i].at <= now) { var q = huntQueue[i]; huntQueue.RemoveAt(i); SpawnHunt(q.owner, q.camp, q.slot); }
            foreach (var p in players)
            {
                if (p.dead || now < p.springReady || p.hp >= p.maxHp * .9f || V2.Dist(p.pos, SpringPos(p)) > spec.springRadius) continue;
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
        public string WhyNotUnlock(Player p, int k) => p.unlocked[k] ? "이미 배웠습니다" : !InPrep ? "정비 시간에만 배울 수 있습니다" : k == 4 && Rules.UltimateNeedsBoss && unlockedTier < 3 ? "첫 보스를 잡은 뒤에 배울 수 있습니다" : p.silver < SkillPrice(k) ? "실버가 모자랍니다" : null;
        public bool Unlock(Player p, int k)
        {
            string no = WhyNotUnlock(p, k); if (no != null) { Say(no); return false; }
            p.silver -= SkillPrice(k); p.unlocked[k] = true; Emit(new GameEvent { type = Ev.Bought, unit = p, text = p.ch.def.skills[k].name }); return true;
        }

        public int GearPrice(Slot s, int tier) => (s == Slot.Weapon ? Rules.WeaponCost : Rules.OtherCost)[tier - 1];
        public string WhyNotBuy(Player p, Slot s)
        {
            int t = p.tier[(int)s] + 1;
            return t > 6 ? "최고 등급입니다" : !InPrep ? "정비 시간에만 살 수 있습니다" : t > unlockedTier ? spec.gear[t - 1].open + " 뒤에 열립니다" : p.silver < GearPrice(s, t) ? "실버가 모자랍니다" : null;
        }
        public bool Buy(Player p, Slot s)
        {
            string no = WhyNotBuy(p, s); if (no != null) { Say(no); return false; }
            int t = ++p.tier[(int)s]; p.silver -= GearPrice(s, t); Refresh(p); Emit(new GameEvent { type = Ev.Bought, unit = p, text = t + "등급 장비" }); return true;
        }
        /// <summary>장갑과 장신구의 종류를 바꾼다. 시제품에서는 비교해 보기 쉽게 정비 시간에 공짜로 바꾼다.</summary>
        public void ChooseGloves(Player p, bool haste) { if (InPrep) { p.glovesHaste = haste; Refresh(p); } }
        public void ChooseTrinket(Player p, int kind) { if (InPrep) { p.trinket = kind; Refresh(p); } }

        // ---------- 시험 도구 ----------
        public void CheatSilver(Player p, float v) => GiveSilver(p, v);
        public void CheatSkipPhase() { if (phase == Phase.Prep) phaseEnd = now; else if (phase == Phase.Fight) { plan.Clear(); foreach (var e in enemies.ToArray()) Kill(e, null); } }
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
        /// <summary>싸움터 밖으로 나가지 않게 한다. 정비 시간에는 본인 구역, 싸울 때는 거점 둘레가 싸움터다.</summary>
        V2 Clamp(V2 p, float pad, Player owner = null)
        {
            V2 c = default; float r = Rules.ArenaRadius;
            if (phase == Phase.Prep)
            {
                Player near = owner; if (near == null) foreach (var q in players) if (near == null || V2.Dist(q.Home, p) < V2.Dist(near.Home, p)) near = q;
                c = near.Home; r = Rules.ZoneRadius;
            }
            var d = p - c; if (d.Len > r - pad) p = c + d.Norm * (r - pad);
            if (phase != Phase.Prep) { d = p - core.pos; if (d.Len < core.radius + pad) p = core.pos + d.Norm * (core.radius + pad); }
            return p;
        }
    }
}
