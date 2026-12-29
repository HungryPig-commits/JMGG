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

        // 자리
        public const float ArenaRadius = 42, SpawnDistance = 38, BossDistance = 26, ZoneRadius = 17, ZoneSpacing = 60, ZoneY = -120;
        public const float CampDistance = 10, RewardSeconds = 4, ReturnSeconds = 3;

        // 포탈과 소집
        public const float PortalDistance = 11, PortalRadius = 1.3f, GatherSeconds = 5, GatherWarning = 15;
        public const float HuntSwitch = 1; // 사냥 스테이지를 바꾼 뒤 새 몬스터가 나올 때까지
    }
}
