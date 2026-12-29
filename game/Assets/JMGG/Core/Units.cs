using System;
using System.Collections.Generic;

namespace JMGG.Core
{
    /// <summary>잠깐 걸리는 효과. 같은 종류는 가장 강한 것 하나만 적용한다.</summary>
    public enum Buff { Guard, Armor, AttackSpeed, MoveSpeed, Stun, Slow, Weak, Count }

    public abstract class Unit
    {
        public int id; public V2 pos, prev; public V2 dir = new V2(0, -1);
        public float hp, maxHp, def, radius = .5f, shield, shieldUntil; public bool dead;
        readonly float[] amount = new float[(int)Buff.Count], until = new float[(int)Buff.Count];

        public void Add(Buff b, float value, float now, float seconds)
        {
            int i = (int)b;
            if (until[i] > now && amount[i] > value) return;
            until[i] = amount[i] == value ? Math.Max(until[i], now + seconds) : now + seconds; amount[i] = value;
        }
        public float Get(Buff b, float now) => until[(int)b] > now ? amount[(int)b] : 0;
        public void ClearBuffs() { Array.Clear(until, 0, until.Length); shield = 0; }
        public float Shield(float now) => shieldUntil > now ? shield : 0;
    }

    public class BaseCore : Unit { public BaseCore() { radius = 3; } }

    public class Player : Unit
    {
        public Spec.Char ch; public int index;
        public int level = 1; public float xp, silver;
        public readonly int[] tier = { 1, 1, 1, 1, 1, 1 };
        public bool glovesHaste; public int trinket;
        public readonly bool[] unlocked = { true, false, false, false, false };
        public readonly float[] cd = new float[5], cdMax = { 1, 1, 1, 1, 1 };

        public bool hasMove, attackMove, ready; public V2 moveTo; public Enemy focus;
        public float holdUntil, nextAttack, respawnAt; public int attackCount;
        public int channel; // 움직이면 끊기는 스킬의 번호. 0이면 없음
        public float nextBlock, nextMark; public Enemy marked;
        // 돌진과 도약
        public V2 dashFrom, dashTo; public float dashStart, dashEnd;
        // 기록
        public float dealt, taken, healed; public int kills, deaths; public float silverEarned;

        public V2 Home; // 본인 구역의 가운데
        public int huntStage = 1, huntCount; public float springReady; // 고른 사냥 스테이지와 마리 수, 회복 샘을 다시 쓸 수 있는 때
        public bool away; // 공용 전투구역에 있으면 참, 본인 구역이면 거짓
        public float portalReady, portalNotice; public int warps; // 포탈을 다시 쓸 수 있는 때, 잠김 안내를 다시 띄울 때, 순간이동한 횟수
    }

    public class Enemy : Unit
    {
        public Spec.Mob mob; public Spec.Boss boss; public string name;
        public Player zoneOwner; public int slot; // 본인 구역 몬스터일 때 몇 번째 자리인지
        public float atk, nextAttack, strikeAt; public Unit target;
        public Player tauntedBy; public float tauntUntil;
        public bool angry; public V2 home;
        // 연금술사의 혼합 반응
        public int lastFlask = -1; public float flaskAt = -99, reactAt = -99;
        // 보스
        public float[] patternAt; public Spec.Pattern casting; public float castEnd; public Telegraph mark; public bool enraged;
    }

    /// <summary>날아가는 것. 적의 것은 피할 수 있고, 플레이어의 것은 대상을 따라간다.</summary>
    public class Shot { public int id; public V2 pos, prev, dir; public Unit from, to; public float speed, left, damage; public bool crit; public string kind; }

    /// <summary>방벽기사의 방벽.</summary>
    public class Wall { public V2 a, b; public float until; }

    /// <summary>한곳에 남아 있는 효과. 철옹성은 받는 피해 감소, 투기장은 적을 가둔다.</summary>
    public class Field { public V2 pos; public float radius, until, guard; public HashSet<Enemy> caged; }

    /// <summary>적의 큰 공격이 떨어질 자리. inner가 0보다 크면 안쪽은 안전하고, half가 180보다 작으면 부채꼴이다.</summary>
    public class Telegraph
    {
        public int id; public V2 pos, dir; public float radius, inner, half = 180, start, end;
        public bool Contains(V2 p, float pad)
        {
            var d = p - pos; float l = d.Len;
            if (l > radius + pad || l < inner - pad) return false;
            return half >= 180 || l < .3f || V2.Dot(d.Norm, dir) >= Math.Cos(half * Math.PI / 180);
        }
    }

    public enum Ev { Damage, Heal, Cast, Attack, Death, Spawn, LevelUp, Message, Phase, Silver, Dive, React, Revive, Bought, Block, Boom, Spring, Warp }

    /// <summary>화면에 알리는 일. 전투 규칙은 화면을 모르고, 화면은 이것만 보고 그린다.</summary>
    public struct GameEvent { public Ev type; public Unit unit, other; public int key; public float value; public bool crit; public V2 pos, dir; public string text; }
}
