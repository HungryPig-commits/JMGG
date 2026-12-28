namespace JMGG.Core
{
    /// <summary>시제품에서만 쓰는 값과 아직 능력치 표에 없는 값. 해 보면서 고칠 것은 여기에 모아 둔다.</summary>
    public static class Rules
    {
        public const int LastStage = 4;              // 시제품은 첫 보스까지
        public const float SkillPrice = .4f;         // 시제품에서 스킬 다섯 개를 모두 써 보도록 가격을 낮춤. 원래 가격은 1
        public const bool UltimateNeedsBoss = false; // 원래는 첫 보스를 잡아야 T를 살 수 있음

        public static readonly float[] SkillCost = { 0, 60, 130, 150, 230 };
        public static readonly int[] WeaponCost = { 0, 60, 120, 450, 900, 1800 }, OtherCost = { 0, 30, 60, 210, 420, 840 };

        // 첫 구간 400실버를 사냥 70%, 웨이브 30%로 나눔
        public static float HuntSilver(string mob) => mob == "황금 딱정벌레" ? 3.3f : mob == "이끼 멧돼지" ? 1.5f : .7f;
        public static readonly float[] WaveSilver = { 25, 25, 30, 40 };

        // 스테이지마다 전투 레벨이 1쯤 오르게 맞춤
        public const float XpPerLevel = 88, WaveXp = 28;
        public static float HuntXp(string mob) => HuntSilver(mob);

        // 자리
        public const float ArenaRadius = 27, SpawnDistance = 24, ZoneRadius = 17, ZoneSpacing = 60, ZoneY = -120;
        public const int Packs = 6;
        public const float PackRespawn = 2.2f, GatherWarning = 10, RewardSeconds = 4;
    }
}
