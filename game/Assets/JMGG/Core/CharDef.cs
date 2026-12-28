namespace JMGG.Core
{
    /// <summary>스킬을 어디에 쓰는지. Dir 마우스 방향, Point 마우스 위치, Target 마우스에 가까운 적, Self 내 주변.</summary>
    public enum Cast { Dir, Point, Target, Self }

    /// <summary>스킬 하나. 피해(%)와 대기시간은 spec.json에서 읽고, 모양과 시간은 여기에 적는다.</summary>
    public class SkillDef
    {
        public string name, desc;
        public Cast cast;
        public float range;   // 쓸 수 있는 거리. Dir이면 뻗는 길이
        public float radius;  // 범위 반지름. Dir이면 폭의 절반이나 부채꼴 반지름
        public float hit;     // 맞는 순간(이펙트 시각, 초)
        public float hold;    // 그동안 움직일 수 없음(이펙트 시각, 초)
        public float speed;   // 이펙트와 동작의 재생 속도
        public float fxDist;  // 이펙트가 만들어진 거리. 0이면 거리를 맞추지 않음
        public bool attach;   // 이펙트가 시전자를 따라다님
        public SkillDef(string name, Cast cast, float range, float radius, float hit, float hold, float speed, float fxDist, bool attach, string desc)
        { this.name = name; this.cast = cast; this.range = range; this.radius = radius; this.hit = hit; this.hold = hold; this.speed = speed; this.fxDist = fxDist; this.attach = attach; this.desc = desc; }
        /// <summary>키를 누른 뒤 실제로 맞을 때까지 걸리는 시간.</summary>
        public float HitDelay => hit / speed;
        public float HoldTime => hold / speed;
    }

    public class CharDef
    {
        public const string Keys = "QWERT";
        public string id, name, trait, passiveName, passive;
        public SkillDef[] skills;

        static SkillDef S(string n, Cast c, float range, float radius, float hit, float hold, float speed, float fxDist, bool attach, string d) => new SkillDef(n, c, range, radius, hit, hold, speed, fxDist, attach, d);

        public static readonly CharDef[] All =
        {
            new CharDef { id = "Falconer", name = "매사냥꾼", trait = "매가 함께 싸움", passiveName = "매의 눈", passive = "기본 공격 5번마다 매가 같은 적을 덮쳐 100% 피해를 더합니다.", skills = new[]
            {
                S("관통 화살", Cast.Dir, 10, .8f, .62f, .55f, 2, 0, false, "직선의 적을 모두 꿰뚫어 {0}% 피해"),
                S("매 날리기", Cast.Point, 9, 3, .9f, .4f, 1, 5, false, "매가 반경 3m를 돌며 3초 동안 1초마다 {1}% 피해"),
                S("뒤로 뛰기", Cast.Dir, 5, 1.8f, .3f, .42f, 1.2f, 0, false, "뒤로 5m 물러나며 앞의 적에게 {0}% 피해. 2초 동안 이동속도 +20%"),
                S("강한 한 발", Cast.Target, 10, 0, 1.13f, .94f, 2, 6, false, "한 대상에게 {0}% 피해"),
                S("하늘 사냥", Cast.Point, 10, 4, 1.5f, .8f, 1, 5, false, "매 떼가 반경 4m를 5초 동안 덮쳐 1초마다 {1}% 피해") } },
            new CharDef { id = "Swiftblade", name = "쾌검사", trait = "적의 빈틈을 찾아 찌름", passiveName = "빈틈", passive = "6초마다 싸우는 적에게 빈틈이 표시됩니다. 표시된 적을 때리면 120% 피해를 더합니다.", skills = new[]
            {
                S("찌르기", Cast.Dir, 4, .8f, .38f, .45f, 1.6f, 0, false, "앞쪽 4m 직선에 {0}% 피해"),
                S("돌진 찌르기", Cast.Dir, 5, 1.1f, .4f, .5f, 1.5f, 0, false, "5m 돌진하며 지나간 적에게 {0}% 피해"),
                S("받아치기", Cast.Dir, 3, 3, 1.55f, 0, 1, 0, true, "1.5초 동안 받는 피해 60% 감소. 끝날 때 앞쪽에 {0}% 피해"),
                S("연속 찌르기", Cast.Dir, 3.6f, 1.1f, .36f, 2, 1, 0, true, "2초 동안 앞쪽에 합계 {0}% 피해. 움직이면 멈춤"),
                S("결정타", Cast.Target, 6, 0, 1.2f, 1.25f, 1.7f, 5, false, "한 대상에게 700% 피해. 체력이 30% 이하면 1.5배") } },
            new CharDef { id = "Alchemist", name = "연금술사", trait = "약병을 섞어 폭발시킴", passiveName = "혼합 반응", passive = "5초 안에 서로 다른 약병 두 가지를 맞은 적은 터져서 80% 피해를 더 받습니다. 같은 적에게는 5초에 한 번입니다.", skills = new[]
            {
                S("화염병", Cast.Point, 8, 2.5f, .84f, .42f, 1.8f, 5, false, "반경 2.5m에 {0}% 피해"),
                S("서리 약병", Cast.Point, 8, 3, .84f, .48f, 1.6f, 5, false, "반경 3m에 {0}% 피해"),
                S("연막 도약", Cast.Dir, 6, 0, .5f, .5f, 1.2f, 0, false, "6m를 뛰어 피하고, 2초 동안 받는 피해 30% 감소"),
                S("산성 웅덩이", Cast.Point, 8, 3.5f, 1, .42f, 1, 5, false, "반경 3.5m에 4초 동안 1초마다 {1}% 피해"),
                S("대폭발", Cast.Point, 9, 6, 1.8f, 1.2f, 1.6f, 6, false, "1초 뒤 반경 6m에 {0}% 피해") } },
            new CharDef { id = "Bulwark", name = "방벽기사", trait = "방패를 꽂아 벽을 세움", passiveName = "방패 막기", passive = "5초마다 한 번, 받는 공격의 피해를 절반으로 줄입니다.", skills = new[]
            {
                S("방패치기", Cast.Dir, 3.2f, 3.2f, .45f, .45f, 1.5f, 0, false, "앞쪽 적에게 {0}% 피해, 1초 기절"),
                S("방벽 세우기", Cast.Dir, 2.4f, 2.5f, .6f, .5f, 1, 0, false, "폭 5m의 벽을 4초 동안 세움. 적과 날아오는 공격을 막고 동료는 지나감"),
                S("도발", Cast.Self, 0, 5, .35f, 0, 1, 0, true, "주변 5m의 적이 3초 동안 나를 공격하게 함. 4초 동안 방어력 +3"),
                S("내려찍기", Cast.Self, 0, 5, .53f, .55f, 1.3f, 0, false, "주변 5m에 {0}% 피해, 2초 동안 40% 느리게 함"),
                S("철옹성", Cast.Self, 0, 6, .77f, .8f, 1, 0, false, "주변에 {0}% 피해. 8초 동안 6m 안의 동료와 신전이 받는 피해 40% 감소") } },
            new CharDef { id = "Gladiator", name = "검투사", trait = "둘러싸일수록 단단해짐", passiveName = "투기장의 투지", passive = "주변 5m의 적 하나마다 방어력이 0.5씩, 최대 4까지 오릅니다.", skills = new[]
            {
                S("철퇴 휘두르기", Cast.Dir, 3.4f, 3.4f, .43f, .45f, 1.5f, 0, false, "앞쪽 넓은 부채꼴에 {0}% 피해"),
                S("사슬 던지기", Cast.Target, 7, 0, .7f, .7f, 1.6f, 7, false, "7m 안의 적 하나를 끌어와 {0}% 피해"),
                S("도약 강타", Cast.Point, 6, 3.5f, .5f, .5f, 1.1f, 6, false, "6m를 뛰어 반경 3.5m에 {0}% 피해, 2초 동안 적이 나를 공격하게 함"),
                S("전투 함성", Cast.Self, 0, 5, .3f, 0, 1, 0, true, "주변에 {0}% 피해. 4초 동안 받는 피해 35% 감소, 잃은 체력의 15% 회복"),
                S("사슬 투기장", Cast.Self, 0, 6, 1.42f, 1, 1, 0, false, "주변에 {0}% 피해. 8초 동안 반경 6m에 적을 가두고 공격속도 +50%") } },
            new CharDef { id = "Bard", name = "음유시인", trait = "노래가 나를 따라다님", passiveName = "격려의 선율", passive = "내가 주는 피해가 25%, 8m 안의 동료가 주는 피해가 5% 오릅니다.", skills = new[]
            {
                S("울림 화살", Cast.Target, 9, 0, .82f, .52f, 1.8f, 6, false, "한 대상에게 {0}% 피해. 체력이 가장 낮은 아군을 4% 회복"),
                S("수호의 노래", Cast.Self, 0, 0, .5f, 0, 1, 0, true, "나 또는 신전에 4초 동안 최대 체력 20%의 보호막. 마우스를 신전에 두면 신전에 씀"),
                S("불협화음", Cast.Point, 8, 4, .84f, .52f, 1.5f, 5, false, "반경 4m에 {0}% 피해, 5초 동안 그 적이 주는 피해 15% 감소"),
                S("치유의 노래", Cast.Self, 0, 4, .5f, 0, 1, 0, true, "6초 동안 나를 따라다니는 반경 4m. 1초마다 아군 2% 회복, 적에게 {1}% 피해"),
                S("영웅의 노래", Cast.Self, 0, 10, .8f, .6f, 1.2f, 0, false, "반경 10m 아군 30% 회복, 쓰러진 동료 부활. 적에게 {0}% 피해, 5초 동안 적이 주는 피해 20% 감소") } },
        };
    }
}
