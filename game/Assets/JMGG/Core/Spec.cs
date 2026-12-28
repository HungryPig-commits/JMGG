using System;
using System.Collections.Generic;

namespace JMGG.Core
{
    public enum Slot { Weapon, Hat, Armor, Boots, Gloves, Trinket }

    /// <summary>spec.json의 능력치 표. 수치를 바꿀 때는 코드가 아니라 표를 고친다.</summary>
    public class Spec
    {
        public class Gear { public float weapon, hp, def, move, atkSpeed, haste, crit, regen, support; public string open; }
        public class Char
        {
            public CharDef def; public string name, cls;
            public float hp, armor, basicPerSec, range, interval, move, selfAmp = 1, allyAmp = 1;
            public bool glovesHaste; public int trinket; // 직업군 추천 장비. 장신구 0 치명타, 1 재생, 2 회복 효과
        }
        public class Mob { public string name; public float hp, atk, interval, def, move, range; public Aim aim; public float radius = .45f, silver, xp; public int pack; }
        public class Pattern { public string name, kind, desc; public float period, warn, mult; }
        public class Boss : Mob { public float basicMult; public List<Pattern> patterns = new List<Pattern>(); }
        public enum Aim { PlayerThenBase, Player, Base }

        public readonly Json raw;
        public readonly List<Gear> gear = new List<Gear>();
        public readonly List<Char> chars = new List<Char>();
        public readonly Dictionary<string, Mob> enemies = new Dictionary<string, Mob>();
        /// <summary>사냥 스테이지. 0번이 사냥 1스테이지다.</summary>
        public readonly List<Mob> hunt = new List<Mob>();
        public readonly int camps;
        public readonly List<string> enemyOrder = new List<string>();
        public readonly float atkPerLevel, hpPerLevel, baseAttack, baseRegen, respawn, baseCrit, critDamage, soloDealt, soloTaken, soloRespawn, baseHp, bossHeal, timeoutHits, defBase, huntRespawn, springHeal, springCooldown, springRadius;
        public readonly int maxLevel;

        public Spec(string json)
        {
            raw = Json.Parse(json);
            foreach (int i in Range(raw["gear"].Count))
            {
                var g = raw["gear"][i]; var gl = g["glove"]; var tr = g["trinket"];
                gear.Add(new Gear { open = g["open"].S, weapon = g["weapon"].F, hp = g["hp"].F, def = g["def"].F, move = g["move"].F, atkSpeed = gl["atkspd"].F, haste = gl["haste"].F, crit = tr["crit"].F, regen = tr["regen_pct_per_sec"].F, support = tr["support"].F });
            }
            foreach (var def in CharDef.All)
            {
                var c = raw["character"][def.name]; string cls = c["cls"].S; var k = raw["class"][cls]; var pick = raw["gear_default"][cls];
                chars.Add(new Char
                {
                    def = def, name = def.name, cls = cls, hp = k["hp"].F, armor = k["def"].F, basicPerSec = k["basic_pct_per_sec"].F / 100,
                    range = c["range_m"].F, interval = c["attack_interval"].F, move = c["move_mps"].F,
                    selfAmp = c.Has("self_amp") ? c["self_amp"].F : 1, allyAmp = c.Has("ally_amp") ? c["ally_amp"].F : 1,
                    glovesHaste = pick[0].S == "haste", trinket = pick[1].S == "crit" ? 0 : pick[1].S == "support" ? 2 : 1
                });
            }
            foreach (var n in raw["enemy"].Keys)
            {
                var e = raw["enemy"][n]; string t = e["target"].S;
                enemies[n] = new Mob { name = n, hp = e["hp"].F, atk = e["atk"].F, interval = e["itv"].F, def = e["def"].F, move = e["move"].F, range = e["range"].F, aim = t == "거점만" ? Aim.Base : t.Contains("없으면") ? Aim.PlayerThenBase : Aim.Player, radius = n == "돌등 짐승" ? .8f : .45f };
                enemyOrder.Add(n);
            }
            var ht = raw["hunt"]; camps = ht["camps"].I; huntRespawn = ht["respawn_sec"].F;
            for (int i = 0; i < ht["stages"].Count; i++)
            {
                var e = ht["stages"][i];
                hunt.Add(new Mob { name = e["name"].S, hp = e["hp"].F, atk = e["atk"].F, interval = 1.8f, def = e["def"].F, move = e["move"].F, range = 1.3f, aim = Aim.Player, radius = e["size"].F, silver = e["silver"].F, xp = e["xp"].F, pack = e["pack"].I });
            }
            var sp = raw["spring"]; springHeal = sp["heal_pct"].F / 100; springCooldown = sp["cooldown_sec"].F; springRadius = sp["radius_m"].F;
            var l = raw["level"]; maxLevel = l["max"].I; atkPerLevel = l["atk_per_level"].F; hpPerLevel = l["hp_per_level"].F; baseAttack = l["base_attack"].F; baseRegen = l["regen_pct_per_sec"].F; respawn = l["respawn_sec"].F; baseCrit = l["base_crit"].F;
            critDamage = raw["damage_rule"]["crit_damage"].F; defBase = raw["damage_rule"]["def_base"].F;
            var s = raw["solo_bonus"]; soloDealt = s["damage_dealt"].F; soloTaken = s["damage_taken"].F; soloRespawn = s["respawn_sec"].F;
            var b = raw["base"]; baseHp = b["hp"].F; bossHeal = b["boss_kill_heal_pct"].F / 100; timeoutHits = b["timeout_hits"].F;
        }

        static IEnumerable<int> Range(int n) { for (int i = 0; i < n; i++) yield return i; }

        public bool IsBoss(int stage) => raw["boss"].Has(stage.ToString());
        public float Curve(int stage, string key)
        {
            var m = raw["stage"][key]; float v = 1;
            for (int i = 2; i <= stage; i++) v *= IsBoss(i - 1) ? m["after_boss"].F : m["per_stage"].F;
            return v;
        }
        public float PrepSeconds(int stage) => raw["stage"]["prep_sec"][IsBoss(stage) ? "boss" : "normal"].F;
        public float LimitSeconds(int stage)
        {
            var t = raw["stage"]["time_limit_sec"]; int last = raw["stage"]["count"].I;
            return t[stage == last ? "final_boss" : IsBoss(stage) ? "boss" : stage < 8 ? "wave_1_7" : "wave_9_19"].F;
        }
        public float DifficultyMult(string diff, string key) => raw["difficulty"][diff][key].F;
        public float EnemyCount(int players) => raw["party"]["enemy_count"][players - 1].F;
        public float BossHp(int players) => raw["party"]["boss_hp"][players - 1].F;
        public float[] Wave(int stage) => raw["wave"][stage.ToString()].Floats;

        /// <summary>본인 구역에서 직업군마다 주는 피해 보정. 장비 등급(1~6)을 따른다.</summary>
        public float HuntMult(string cls, int tier) => raw["hunt_damage_mult"][cls][tier - 1].F;

        public Boss GetBoss(int stage)
        {
            var b = raw["boss"][stage.ToString()];
            var r = new Boss { name = b["name"].S, hp = b["hp"].F, atk = b["atk"].F, def = b["def"].F, interval = b["itv"].F, move = b["move"].F, range = 2.2f, basicMult = b["basic_mult"].F };
            for (int i = 0; i < b["patterns"].Count; i++)
            {
                var p = b["patterns"][i];
                r.patterns.Add(new Pattern { name = p[0].S, period = p[1].F, warn = p[2].F, mult = p[3].F, kind = p[4].S, desc = p[5].S });
            }
            return r;
        }
    }
}
