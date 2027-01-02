namespace JMGG.Core
{
    /// <summary>시제품에서만 쓰는 값과 아직 능력치 표에 없는 값. 해 보면서 고칠 것은 여기에 모아 둔다.</summary>
    public static class Rules
    {
        public const int LastStage = 4;              // 시제품은 첫 보스까지
        public const float SkillPrice = .8f;         // 시제품은 첫 보스까지라 스킬 다섯 개를 모두 써 보도록 조금 낮춤. 원래 가격은 1
        public const bool UltimateNeedsBoss = false; // 원래는 첫 보스를 잡아야 T를 살 수 있음

        public static readonly float[] SkillCost = { 0, 60, 130, 150, 230 };
        public static readonly int[] WeaponCost = { 0, 60, 120, 450, 900, 1800 }, OtherCost = { 0, 30, 60, 210, 420, 840 };

        // 사냥 실버는 spec.json의 사냥 스테이지마다 적혀 있다. 첫 보스까지 사냥과 웨이브를 합쳐 600~800쯤 번다
        public static readonly float[] WaveSilver = { 25, 25, 30, 40 };

        // 스테이지마다 전투 레벨이 1쯤 오르게 맞춤
        public const float XpPerLevel = 88, WaveXp = 28;

        // 자리. 맵 배치판 1안 (2027-01-02). 땅은 둘 다 네모이고 Radius는 가운데에서 변까지의 거리다
        public const float ArenaRadius = 30, ZoneRadius = 15, ZoneSpacing = 60, ZoneY = -120;
        // 공용 전투구역. 구역 가운데가 (0, 0)
        public static readonly V2 Temple = new V2(0, -15.5f), Return = new V2(0, -26), Arrive = new V2(0, -10.5f), Boss = new V2(0, 25);
        public static readonly V2[] Gates = { new V2(-23.5f, 9), new V2(0, 18.5f), new V2(23.5f, 9) };
        // 본인 구역. 구역 가운데에서 잰 자리
        public static readonly V2 Spring = new V2(0, -11.5f), Portal = new V2(12, 0), Camp = new V2(0, 11);
        public const float RewardSeconds = 4, ReturnSeconds = 3;

        // 포탈과 소집
        public const float PortalRadius = 1.5f, ReturnRadius = 2, GatherSeconds = 5, GatherWarning = 15;
        public const float HuntSwitch = 1; // 사냥 스테이지를 바꾼 뒤 새 몬스터가 나올 때까지
    }
}
