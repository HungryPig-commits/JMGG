using System;
using System.Collections.Generic;
using JMGG.Core;
using UnityEngine;
using UnityEngine.UI;

namespace JMGG
{
    /// <summary>게임 중 화면. 시간표, 체력, 스킬, 상점, 피해 숫자.</summary>
    public class Hud
    {
        class SkillSlot { public Image icon, cool; public Text time, price; public GameObject locked; public Button button; }
        class ShopRow { public Text now, price; public Button buy; public readonly List<Button> kinds = new List<Button>(); }
        class PopText { public Text t; public RectTransform r; public Vector3 at; public float age, side; public Color c; }

        readonly Match match; readonly Player me; readonly Camera cam; readonly Canvas canvas, world; readonly RectTransform worldRect;
        readonly SkillSlot[] slots = new SkillSlot[5]; readonly List<ShopRow> rows = new List<ShopRow>(); readonly List<PopText> pops = new List<PopText>(); int popNext;
        readonly Dictionary<Unit, Bar> bars = new Dictionary<Unit, Bar>(); readonly List<Unit> gone = new List<Unit>();
        Text title, timer, left, name, level, silver, stats, toast, tip, tipTitle, respawn; Bar core, boss, hp, xp; GameObject bossBox, shop, hunt, tipBox, cheat; readonly List<Button> hunts = new List<Button>(), counts = new List<Button>(); Text spring, portal, people; Button ready; float toastLeft, coreFlash; Image coreBox;

        /// <summary>상점을 열어 두었는지. 살 수 있는 본인 구역에서만 실제로 보인다.</summary>
        public bool ShopOpen = true;
        public void ToggleCheat() => cheat.SetActive(!cheat.activeSelf);

        static readonly string[] SlotNames = { "무기", "모자", "갑옷", "신발", "장갑", "장신구" };
        static Vector2 V(float x, float y) => new Vector2(x, y);

        public Hud(Match m, Player me, Camera cam)
        {
            match = m; this.me = me; this.cam = cam; world = UiKit.Canvas("WorldUI", 5); worldRect = (RectTransform)world.transform; world.GetComponent<GraphicRaycaster>().enabled = false; canvas = UiKit.Canvas("HUD", 10);
            for (int i = 0; i < 48; i++) { var t = UiKit.Label(worldRect, "", V(.5f, .5f), default, V(260, 50), 24, Color.white, TextAnchor.MiddleCenter, true, true); t.gameObject.SetActive(false); pops.Add(new PopText { t = t, r = t.rectTransform }); }
            BuildTop(); BuildBottom(); BuildShop(); BuildHunt(); BuildCheat();
            Text Sign() => UiKit.Label(worldRect, "", V(.5f, .5f), default, V(300, 40), 20, Art.Hex("9af0ff"), TextAnchor.MiddleCenter, true, true); spring = Sign(); portal = Sign();
        }

        // ---------- 위 ----------
        void BuildTop()
        {
            var top = UiKit.Box(canvas.transform, "Top", V(.5f, 1), V(0, -14), V(560, 172)); coreBox = UiKit.Image(top, UiKit.Panel);
            title = UiKit.Label(top, "", V(0, 1), V(20, -10), V(340, 34), 22, UiKit.Text, TextAnchor.MiddleLeft, true); left = UiKit.Label(top, "", V(0, 1), V(20, -46), V(340, 28), 18, UiKit.Dim, TextAnchor.MiddleLeft);
            timer = UiKit.Label(top, "", V(1, 1), V(-20, -8), V(190, 64), 46, UiKit.Gold, TextAnchor.MiddleRight, true);
            people = UiKit.Label(top, "", V(0, 1), V(20, -78), V(280, 30), 19, UiKit.Text, TextAnchor.MiddleLeft, true);
            core = new Bar(top, V(.5f, 0), V(0, 16), V(520, 34), Art.Hex("3aa8e8"), 18);
            var b = UiKit.Box(canvas.transform, "Boss", V(.5f, 1), V(0, -200), V(820, 46)); bossBox = b.gameObject; boss = new Bar(b, V(.5f, .5f), default, V(820, 40), Art.Hex("d8453a"), 20);
            ready = UiKit.Button(UiKit.Box(top, "Ready", V(1, 1), V(-20, -76), V(230, 34)), UiKit.Accent, "5초 뒤 시작하기 (Space)", 16, () => match.Ready(me));
            toast = UiKit.Label(canvas.transform, "", V(.5f, 1), V(0, -256), V(1200, 50), 30, UiKit.Gold, TextAnchor.MiddleCenter, true, true); respawn = UiKit.Label(canvas.transform, "", V(.5f, .5f), V(0, 60), V(900, 90), 48, UiKit.Bad, TextAnchor.MiddleCenter, true, true);
            UiKit.Label(canvas.transform, "이동 오른쪽 클릭   스킬 QWERT   공격하며 이동 A   멈춤 S   상점 B   일시정지 Esc", V(0, 1), V(20, -14), V(620, 28), 15, Art.Hex("d8dce8", .75f), TextAnchor.MiddleLeft, false, true);
        }

        // ---------- 아래 ----------
        void BuildBottom()
        {
            var p = UiKit.Box(canvas.transform, "Me", V(.5f, 0), V(0, 14), V(960, 168)); UiKit.Image(p, UiKit.Panel, true, true);
            var face = UiKit.Box(p, "Face", V(0, .5f), V(14, 0), V(112, 140)); UiKit.Image(face, UiKit.PanelLight); UiKit.Picture(UiKit.Fill(face, "Portrait"), "JMGG/Icons/Portraits/" + me.ch.def.id + "_portrait");
            name = UiKit.Label(p, me.ch.name, V(0, 1), V(142, -12), V(200, 32), 23, UiKit.Text, TextAnchor.MiddleLeft, true); level = UiKit.Label(p, "", V(0, 1), V(142, -46), V(230, 26), 17, UiKit.Dim, TextAnchor.MiddleLeft);
            hp = new Bar(p, V(0, 1), V(142, -78), V(258, 32), Art.Hex("4fc46a"), 17); xp = new Bar(p, V(0, 1), V(142, -114), V(258, 12), Art.Hex("b98aff")); silver = UiKit.Label(p, "", V(0, 0), V(142, 8), V(258, 30), 21, UiKit.Gold, TextAnchor.MiddleLeft, true);
            for (int i = 0; i < 5; i++)
            {
                int k = i; var s = slots[i] = new SkillSlot(); var r = UiKit.Box(p, "Skill" + CharDef.Keys[i], V(0, .5f), V(420 + i * 105, 8), V(96, 96));
                s.button = UiKit.Button(r, UiKit.Line, null, 0, () => { if (!me.unlocked[k]) match.Unlock(me, k); }); var ir = UiKit.Fill(r, "Icon"); ir.offsetMin = V(4, 4); ir.offsetMax = V(-4, -4); s.icon = UiKit.Picture(ir, "JMGG/Icons/" + me.ch.def.id + "_" + CharDef.Keys[i]);
                var cr = UiKit.Fill(r, "Cool"); cr.offsetMin = V(4, 4); cr.offsetMax = V(-4, -4); s.cool = UiKit.Image(cr, new Color(0, 0, 0, .68f)); s.cool.type = Image.Type.Filled; s.cool.fillMethod = Image.FillMethod.Radial360; s.cool.fillOrigin = 2; s.cool.fillClockwise = false;
                s.time = UiKit.Label(r, "", V(.5f, .5f), default, V(96, 50), 32, Color.white, TextAnchor.MiddleCenter, true, true); var key = UiKit.Box(r, "Key", V(0, 1), V(-4, 6), V(30, 28)); UiKit.Image(key, Art.Hex("0d1018", .95f)); UiKit.Label(key, CharDef.Keys[i].ToString(), V(.5f, .5f), default, V(30, 28), 18, UiKit.Gold, TextAnchor.MiddleCenter, true);
                var lk = UiKit.Fill(r, "Locked"); lk.offsetMin = V(4, 4); lk.offsetMax = V(-4, -4); UiKit.Image(lk, new Color(.05f, .06f, .1f, .72f)); s.locked = lk.gameObject; s.price = UiKit.Label(lk, "", V(.5f, .5f), default, V(96, 60), 18, UiKit.Gold, TextAnchor.MiddleCenter, true, true);
                UiKit.Label(p, me.ch.def.skills[i].name, V(0, .5f), V(420 + i * 105, -58), V(96, 26), 15, UiKit.Text); r.gameObject.AddComponent<Hover>().changed = on => Tip(on, me.ch.def.skills[k].name + "  " + CharDef.Keys[k], match.Describe(me, k) + "\n<color=#9aa4ba>대기시간 " + match.Cooldown(me, k).ToString("0.#") + "초" + (me.unlocked[k] ? "" : "   배우는 값 실버 " + match.SkillPrice(k)) + "</color>");
            }
            face.gameObject.AddComponent<Hover>().changed = on => Tip(on, "고유 능력: " + me.ch.def.passiveName, me.ch.def.passive); face.GetComponent<Image>().raycastTarget = true;
            var tb = UiKit.Box(canvas.transform, "Tip", V(.5f, 0), V(0, 194), V(620, 122)); UiKit.Image(tb, UiKit.Panel); tipBox = tb.gameObject; tipTitle = UiKit.Label(tb, "", V(0, 1), V(20, -10), V(580, 30), 21, UiKit.Gold, TextAnchor.MiddleLeft, true); tip = UiKit.Label(tb, "", V(0, 1), V(20, -44), V(580, 74), 18, UiKit.Text, TextAnchor.UpperLeft); tipBox.SetActive(false);
            var st = UiKit.Box(canvas.transform, "Stats", V(0, 0), V(14, 14), V(250, 226)); UiKit.Image(st, UiKit.Panel); stats = UiKit.Label(st, "", V(0, 1), V(18, -12), V(220, 204), 17, UiKit.Text, TextAnchor.UpperLeft); stats.lineSpacing = 1.12f;
        }
        void Tip(bool on, string t, string d) { tipBox.SetActive(on); tipTitle.text = t; tip.text = d; }

        // ---------- 상점 ----------
        void BuildShop()
        {
            var p = UiKit.Box(canvas.transform, "Shop", V(1, .5f), V(-14, 40), V(420, 676)); UiKit.Image(p, UiKit.Panel, true, true); shop = p.gameObject;
            UiKit.Label(p, "상점", V(0, 1), V(20, -14), V(200, 34), 25, UiKit.Text, TextAnchor.MiddleLeft, true); UiKit.Label(p, "본인 구역에서만 살 수 있습니다", V(1, 1), V(-20, -16), V(260, 30), 15, UiKit.Dim, TextAnchor.MiddleRight); float y = -60;
            for (int i = 0; i < 6; i++)
            {
                var slot = (Slot)i; float h = i < 4 ? 78 : 126; var r = UiKit.Box(p, SlotNames[i], V(.5f, 1), V(0, y), V(392, h)); UiKit.Image(r, UiKit.PanelLight); var row = new ShopRow(); rows.Add(row);
                UiKit.Label(r, SlotNames[i], V(0, 1), V(14, -8), V(120, 28), 19, UiKit.Text, TextAnchor.MiddleLeft, true); row.now = UiKit.Label(r, "", V(0, 1), V(14, -38), V(250, 30), 16, UiKit.Dim, TextAnchor.MiddleLeft);
                row.buy = UiKit.Button(UiKit.Box(r, "Buy", V(1, 1), V(-12, -12), V(116, 54)), UiKit.Accent, "", 17, () => match.Buy(me, slot)); row.price = UiKit.TextOf(row.buy);
                if (i == 4) { Kind(r, row, 0, 2, "공격속도", () => match.ChooseGloves(me, false)); Kind(r, row, 1, 2, "스킬 가속", () => match.ChooseGloves(me, true)); }
                if (i == 5) { Kind(r, row, 0, 3, "치명타", () => match.ChooseTrinket(me, 0)); Kind(r, row, 1, 3, "체력 재생", () => match.ChooseTrinket(me, 1)); Kind(r, row, 2, 3, "회복 효과", () => match.ChooseTrinket(me, 2)); }
                y -= h + 7;
            }
        }
        static void Kind(RectTransform r, ShopRow row, int i, int n, string text, Action pick) { float w = (368 - 6 * (n - 1)) / (float)n; row.kinds.Add(UiKit.Button(UiKit.Box(r, text, V(0, 0), V(12 + i * (w + 6), 10), V(w, 32)), UiKit.Line, text, 15, pick)); }

        string Effect(Slot s, int tier)
        {
            var g = match.spec.gear[tier - 1]; string P(float v) => "+" + (v * 100).ToString("0") + "%";
            switch (s)
            {
                case Slot.Weapon: return "공격력 " + (g.weapon * match.spec.baseAttack).ToString("0"); case Slot.Hat: return "체력 " + (g.hp * 100).ToString("0") + "%"; case Slot.Armor: return "방어력 +" + g.def; case Slot.Boots: return "이동속도 " + P(g.move);
                case Slot.Gloves: return me.glovesHaste ? "스킬 가속 " + P(g.haste) : "공격속도 " + P(g.atkSpeed); default: return me.trinket == 0 ? "치명타 " + P(g.crit) : me.trinket == 1 ? "1초마다 재생 +" + g.regen + "%" : "회복과 보호막 " + P(g.support);
            }
        }

        // ---------- 사냥 스테이지 ----------
        void BuildHunt()
        {
            int n = match.spec.hunt.Count; var p = UiKit.Box(canvas.transform, "Hunt", V(0, 1), V(14, -52), V(384, 150 + n * 46)); UiKit.Image(p, UiKit.Panel, true, true); hunt = p.gameObject;
            UiKit.Label(p, "사냥 스테이지", V(0, 1), V(18, -12), V(200, 32), 22, UiKit.Text, TextAnchor.MiddleLeft, true); UiKit.Label(p, "숫자 키 1~" + n, V(1, 1), V(-18, -12), V(140, 32), 15, UiKit.Dim, TextAnchor.MiddleRight);
            UiKit.Label(p, "공격력", V(1, 1), V(-86, -42), V(60, 24), 14, UiKit.Dim, TextAnchor.MiddleRight); UiKit.Label(p, "체력", V(1, 1), V(-148, -42), V(60, 24), 14, UiKit.Dim, TextAnchor.MiddleRight); UiKit.Label(p, "실버", V(1, 1), V(-24, -42), V(60, 24), 14, UiKit.Dim, TextAnchor.MiddleRight);
            for (int i = 0; i < n; i++)
            {
                int stage = i + 1; var m = match.spec.hunt[i]; var r = UiKit.Box(p, "Hunt" + stage, V(.5f, 1), V(0, -68 - i * 46), V(360, 40)); hunts.Add(UiKit.Button(r, UiKit.PanelLight, null, 0, () => match.ChooseHunt(me, stage)));
                UiKit.Label(r, stage.ToString(), V(0, .5f), V(12, 0), V(24, 32), 18, UiKit.Gold, TextAnchor.MiddleLeft, true); UiKit.Label(r, m.name, V(0, .5f), V(40, 0), V(150, 32), 17, UiKit.Text, TextAnchor.MiddleLeft, true);
                UiKit.Label(r, m.atk.ToString("0.0"), V(1, .5f), V(-74, 0), V(60, 32), 17, Art.Hex("ff9a8a"), TextAnchor.MiddleRight); UiKit.Label(r, m.hp.ToString("0"), V(1, .5f), V(-136, 0), V(60, 32), 17, UiKit.Text, TextAnchor.MiddleRight); UiKit.Label(r, m.silver.ToString("0.0"), V(1, .5f), V(-12, 0), V(56, 32), 17, UiKit.Gold, TextAnchor.MiddleRight);
            }
            UiKit.Label(p, "몬스터 마리 수", V(0, 0), V(18, 48), V(200, 26), 16, UiKit.Dim, TextAnchor.MiddleLeft); float w = (360 - 6 * (match.spec.huntMax - 1)) / (float)match.spec.huntMax;
            for (int i = 0; i < match.spec.huntMax; i++) { int c = i + 1; counts.Add(UiKit.Button(UiKit.Box(p, "Count" + c, V(0, 0), V(12 + i * (w + 6), 10), V(w, 36)), UiKit.PanelLight, c + "마리", 16, () => match.ChooseHuntCount(me, c))); }
        }

        // ---------- 시험 도구 ----------
        void BuildCheat()
        {
            var p = UiKit.Box(canvas.transform, "Test", V(0, .5f), V(412, 60), V(230, 304)); UiKit.Image(p, UiKit.Panel, true, true); cheat = p.gameObject; UiKit.Label(p, "시험 도구 (F1)", V(0, 1), V(16, -10), V(200, 28), 18, UiKit.Gold, TextAnchor.MiddleLeft, true);
            void B(int i, string t, Action a) => UiKit.Button(UiKit.Box(p, t, V(.5f, 1), V(0, -46 - i * 42), V(204, 36)), UiKit.PanelLight, t, 16, a);
            B(0, "실버 +100", () => match.CheatSilver(me, 100)); B(1, "지금 단계 넘기기", () => match.CheatSkipPhase()); B(2, "첫 보스 앞으로", () => match.CheatStage(Rules.LastStage)); B(3, "느리게 / 원래대로", () => Time.timeScale = Time.timeScale < 1 ? 1 : .3f); B(4, "2배속 / 원래대로", () => Time.timeScale = Time.timeScale > 1 ? 1 : 2); B(5, "신전 / 본인 구역 이동", () => match.CheatWarp(me)); cheat.SetActive(false);
        }

        // ---------- 매 프레임 ----------
        public void Tick(float dt, float alpha, WorldView view)
        {
            bool prep = match.InPrep, fight = match.phase == Phase.Fight, isBoss = match.spec.IsBoss(match.stage), home = !me.away;
            title.text = "스테이지 " + match.stage + " / " + Rules.LastStage + "   " + (prep ? isBoss ? "보스 준비" : "정비 시간" : fight ? isBoss ? "보스전" : "웨이브" : "방어 성공"); left.text = prep ? match.Gathered ? "곧 보스가 나옵니다" : isBoss ? "5초 전에 모두 신전으로 소집됩니다" : home ? "사냥해서 장비와 스킬을 사세요" : "본인 구역에서 장비를 살 수 있습니다" : fight ? isBoss ? home ? "보스를 잡을 때까지 포탈이 잠깁니다" : "시간이 지나면 신전을 직접 공격합니다" : "남은 적 " + match.EnemiesLeft + (home ? ". 포탈로 신전에 가세요" : "") : isBoss ? home ? "본인 구역에 있습니다" : "곧 본인 구역으로 돌아갑니다" : "곧 다음 정비 시간입니다";
            int there = match.PlayersAtTemple; people.text = "신전에 있는 사람  " + there + " / " + match.players.Count + "명"; people.color = there > 0 ? UiKit.Good : fight ? UiKit.Bad : UiKit.Dim;
            int s = Mathf.CeilToInt(match.TimeLeft); timer.text = s / 60 + ":" + (s % 60).ToString("00"); timer.color = prep && s <= 10 || fight && s <= 10 ? UiKit.Bad : UiKit.Gold;
            core.Set(match.core.hp / match.core.maxHp, match.core.Shield(match.now) / match.core.maxHp); core.text.text = "신전  " + match.core.hp.ToString("N0") + " / " + match.core.maxHp.ToString("N0"); coreFlash = Mathf.MoveTowards(coreFlash, 0, dt * 3); coreBox.color = Color.Lerp(UiKit.Panel, Art.Hex("7a2020", .95f), coreFlash);
            bool hasBoss = match.boss != null && !match.boss.dead; bossBox.SetActive(hasBoss); if (hasBoss) { boss.Set(match.boss.hp / match.boss.maxHp); boss.text.text = match.boss.name + "   " + Mathf.CeilToInt(100 * match.boss.hp / match.boss.maxHp) + "%"; }
            ready.gameObject.SetActive(prep && match.TimeLeft > Rules.GatherSeconds); toastLeft -= dt; var tc = toast.color; tc.a = Mathf.Clamp01(toastLeft * 2); toast.color = tc; respawn.text = me.dead ? "쓰러졌습니다. " + Mathf.CeilToInt(Mathf.Max(0, me.respawnAt - match.now)) + "초 뒤 부활" : "";

            level.text = "전투 레벨 " + me.level + "   " + me.ch.cls; hp.Set(me.hp / me.maxHp, me.Shield(match.now) / me.maxHp); hp.text.text = me.hp.ToString("N0") + " / " + me.maxHp.ToString("N0"); xp.Set(me.xp / Rules.XpPerLevel); silver.text = "실버 " + (int)me.silver;
            for (int i = 0; i < 5; i++)
            {
                var k = slots[i]; bool open = me.unlocked[i]; k.locked.SetActive(!open); k.cool.fillAmount = me.cd[i] / me.cdMax[i]; k.time.text = open && me.cd[i] > 0 ? me.cd[i] >= 1 ? Mathf.CeilToInt(me.cd[i]).ToString() : me.cd[i].ToString("0.0") : "";
                if (!open) { bool can = match.WhyNotUnlock(me, i) == null; k.price.text = can ? "배우기\n" + match.SkillPrice(i) : "잠김\n" + match.SkillPrice(i); k.price.color = can ? UiKit.Gold : UiKit.Dim; k.button.targetGraphic.color = can ? UiKit.Gold : UiKit.Line; } else k.button.targetGraphic.color = me.cd[i] > 0 ? UiKit.Line : Art.Hex("7f92bf");
            }
            stats.text = "공격력  " + match.AttackPower(me).ToString("N0") + "\n방어력  " + match.Defense(me).ToString("0.#") + "\n공격속도  +" + ((match.AttackSpeed(me) - 1) * 100).ToString("0") + "%\n스킬 가속  +" + (match.Haste(me) * 100).ToString("0") + "%\n치명타  " + (match.Crit(me) * 100).ToString("0") + "%\n체력 재생  1초 " + (match.Regen(me) * 100).ToString("0.0") + "%\n회복 효과  +" + ((match.Support(me) - 1) * 100).ToString("0") + "%\n이동속도  " + match.MoveSpeed(me).ToString("0.0");
            bool showShop = ShopOpen && home; if (shop.activeSelf != showShop) shop.SetActive(showShop);
            if (showShop) for (int i = 0; i < 6; i++)
            {
                var r = rows[i]; var slot = (Slot)i; int t = me.tier[i]; string no = match.WhyNotBuy(me, slot); r.now.text = t + "등급  " + Effect(slot, t) + (t < 6 ? "\n<color=#6adf8a>" + (t + 1) + "등급  " + Effect(slot, t + 1) + "</color>" : ""); r.price.text = t >= 6 ? "최고 등급" : t + 1 > match.unlockedTier ? "보스 뒤 열림" : "실버 " + match.GearPrice(slot, t + 1); r.buy.interactable = no == null;
                for (int j = 0; j < r.kinds.Count; j++) { bool on = i == 4 ? me.glovesHaste == (j == 1) : me.trinket == j; r.kinds[j].targetGraphic.color = on ? UiKit.Accent : UiKit.Line; r.kinds[j].interactable = home || on; }
            }
            if (hunt.activeSelf != home) hunt.SetActive(home); for (int i = 0; i < counts.Count; i++) counts[i].targetGraphic.color = me.huntCount == i + 1 ? UiKit.Accent : UiKit.PanelLight; for (int i = 0; i < hunts.Count; i++) hunts[i].targetGraphic.color = me.huntStage == i + 1 ? UiKit.Accent : UiKit.PanelLight;
            float wait = me.springReady - match.now; PlaceSign(spring, home, match.SpringPos(me) + new V2(0, -2.5f), .4f, wait > 0 ? "회복 샘 " + Mathf.CeilToInt(wait) + "초" : "회복 샘", wait <= 0);
            bool gate = home ? match.PortalOpen : match.ReturnOpen; PlaceSign(portal, true, home ? match.PortalPos(me) : match.ReturnPos, 4, gate ? home ? "신전으로 가는 포탈" : "본인 구역으로 가는 포탈" : "포탈 잠김", gate);
            TickBars(alpha, view); TickPops(dt);
        }

        /// <summary>땅 위의 한 자리에 붙는 글자.</summary>
        void PlaceSign(Text t, bool show, V2 at, float height, string text, bool bright)
        {
            Vector2 p = default; show = show && ToUi(Art.World(at, height), out p); if (t.gameObject.activeSelf != show) t.gameObject.SetActive(show); if (!show) return; t.rectTransform.anchoredPosition = p; t.text = text; t.color = bright ? Art.Hex("9af0ff") : UiKit.Dim;
        }
        bool ToUi(Vector3 at, out Vector2 p) { var s = cam.WorldToScreenPoint(at); p = default; if (s.z <= 0) return false; return RectTransformUtility.ScreenPointToLocalPointInRectangle(worldRect, s, null, out p); }

        void TickBars(float alpha, WorldView view)
        {
            foreach (var v in view.Views)
            {
                var u = v.unit; bool show = !u.dead && u != match.boss && (u is Player || u.hp < u.maxHp); if (!show) continue;
                if (!bars.TryGetValue(u, out var b)) bars[u] = b = new Bar(worldRect, V(.5f, .5f), default, u is Player ? V(96, 11) : V(60, 8), u == me ? UiKit.Good : u is Player ? Art.Hex("5ab4ff") : Art.Hex("e0503f"));
                bool on = ToUi(v.root.transform.position + Vector3.up * (v.height + .35f), out var p); b.root.gameObject.SetActive(on); if (on) { b.root.anchoredPosition = p; b.Set(u.hp / u.maxHp, u.Shield(match.now) / u.maxHp); }
            }
            gone.Clear(); foreach (var kv in bars) if (kv.Key.dead || view.Of(kv.Key) == null) gone.Add(kv.Key); foreach (var u in gone) { UnityEngine.Object.Destroy(bars[u].root.gameObject); bars.Remove(u); }
        }

        public void Pop(Vector3 at, string text, Color c, int size)
        {
            var p = pops[popNext++ % pops.Count]; p.t.gameObject.SetActive(true); p.t.text = text; p.t.fontSize = size; p.c = c; p.at = at; p.age = 0; p.side = UnityEngine.Random.Range(-34f, 34f); p.r.SetAsLastSibling();
        }
        void TickPops(float dt)
        {
            foreach (var p in pops)
            {
                if (!p.t.gameObject.activeSelf) continue; p.age += dt; if (p.age > .8f || !ToUi(p.at, out var pos)) { p.t.gameObject.SetActive(false); continue; }
                float f = p.age / .8f; p.r.anchoredPosition = pos + V(p.side, 14 + 62 * (1 - (1 - f) * (1 - f))); var c = p.c; c.a = Mathf.Clamp01((1 - f) * 2.5f); p.t.color = c; p.r.localScale = Vector3.one * (1 + .35f * Mathf.Clamp01(1 - p.age * 9));
            }
        }
        public void Toast(string s) { toast.text = s; toastLeft = 2.6f; }
        public void CoreHit() => coreFlash = 1;
        public void Destroy() { UnityEngine.Object.Destroy(canvas.gameObject); UnityEngine.Object.Destroy(world.gameObject); }
    }
}
