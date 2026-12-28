using System;
using JMGG.Core;
using UnityEngine;
using UnityEngine.UI;

namespace JMGG
{
    /// <summary>캐릭터 선택, 일시정지, 결과 화면.</summary>
    public class Menu
    {
        readonly Canvas canvas; static Vector2 V(float x, float y) => new Vector2(x, y);
        public static int Character = 0; public static string Difficulty = "쉬움";
        Menu(string name) { canvas = UiKit.Canvas(name, 20); }
        public void Destroy() => UnityEngine.Object.Destroy(canvas.gameObject);

        public static Menu Select(Spec spec, Action start)
        {
            var m = new Menu("Select"); var root = m.canvas.transform; UiKit.Image(UiKit.Fill(root, "Back"), Art.Hex("141824"), false, true);
            UiKit.Label(root, "JMGG 시제품", V(.5f, 1), V(0, -36), V(900, 60), 42, UiKit.Text, TextAnchor.MiddleCenter, true); UiKit.Label(root, "본인 구역에서 사냥해 장비와 스킬을 사고, 포탈을 타고 신전으로 가서 몰려오는 적을 막습니다. 4스테이지의 첫 보스를 잡으면 끝입니다.", V(.5f, 1), V(0, -94), V(1300, 34), 20, UiKit.Dim);
            var cards = new Image[6]; var names = new Text[5]; var info = UiKit.Box(root, "Info", V(.5f, 0), V(0, 128), V(1740, 316)); UiKit.Image(info, UiKit.Panel); var icons = new Image[6]; var descs = new Text[6]; var title = UiKit.Label(info, "", V(0, 1), V(28, -14), V(1200, 40), 26, UiKit.Gold, TextAnchor.MiddleLeft, true);
            for (int i = 0; i < 6; i++) { var box = UiKit.Box(info, "Skill", V(0, 1), V(28 + i % 3 * 566, -66 - i / 3 * 122), V(550, 112)); UiKit.Image(box, UiKit.PanelLight); icons[i] = UiKit.Picture(UiKit.Box(box, "Icon", V(0, .5f), V(10, 0), V(88, 88)), ""); descs[i] = UiKit.Label(box, "", V(0, .5f), V(110, 0), V(430, 100), 16, UiKit.Text, TextAnchor.MiddleLeft); }
            void Show()
            {
                var c = spec.chars[Character]; title.text = c.name + "   <size=19><color=#9aa4ba>" + c.cls + ", " + c.def.trait + ". 체력 " + c.hp + ", 방어력 " + c.armor + ", 사거리 " + c.range + "m</color></size>"; for (int i = 0; i < 6; i++) cards[i].color = i == Character ? UiKit.Accent : UiKit.Line;
                var probe = new Match(spec, "쉬움", new[] { Character }, 1); var p = probe.players[0];
                for (int i = 0; i < 6; i++) { string key = i == 0 ? "P" : CharDef.Keys[i - 1].ToString(); icons[i].sprite = Resources.Load<Sprite>("JMGG/Icons/" + c.def.id + "_" + key); descs[i].text = i == 0 ? "<b>고유  " + c.def.passiveName + "</b>\n" + c.def.passive : "<b>" + key + "  " + c.def.skills[i - 1].name + "</b>\n" + probe.Describe(p, i - 1); }
            }
            for (int i = 0; i < 6; i++)
            {
                int k = i; var c = spec.chars[i]; var r = UiKit.Box(root, c.name, V(.5f, 1), V((i - 2.5f) * 290, -146), V(276, 440)); var b = UiKit.Button(r, UiKit.Line, null, 0, () => { Character = k; Show(); }); cards[i] = (Image)b.targetGraphic; var inner = UiKit.Fill(r, "Inner"); inner.offsetMin = V(5, 5); inner.offsetMax = V(-5, -5); UiKit.Image(inner, UiKit.PanelLight);
                UiKit.Picture(UiKit.Box(inner, "Portrait", V(.5f, 1), V(0, -6), V(262, 328)), "JMGG/Icons/Portraits/" + c.def.id + "_portrait"); UiKit.Label(inner, c.name, V(.5f, 0), V(0, 50), V(260, 36), 25, UiKit.Text, TextAnchor.MiddleCenter, true); UiKit.Label(inner, c.cls, V(.5f, 0), V(0, 16), V(260, 28), 18, c.cls == "딜러" ? Art.Hex("ff8a7a") : c.cls == "탱커" ? Art.Hex("7ab4ff") : Art.Hex("7adf9a"));
            }
            Show(); var diffs = new[] { "쉬움", "보통" }; var db = new Button[2]; void Diff() { for (int i = 0; i < 2; i++) db[i].targetGraphic.color = diffs[i] == Difficulty ? UiKit.Accent : UiKit.Line; }
            for (int i = 0; i < 2; i++) { int k = i; db[i] = UiKit.Button(UiKit.Box(root, diffs[i], V(.5f, 0), V(-470 + i * 190, 34), V(180, 66)), UiKit.Line, diffs[i], 23, () => { Difficulty = diffs[k]; Diff(); }); }
            Diff(); UiKit.Button(UiKit.Box(root, "Start", V(.5f, 0), V(190, 34), V(460, 66)), Art.Hex("d9822b"), "시작", 28, start); return m;
        }

        public static Menu Pause(Action resume, Action select)
        {
            var m = new Menu("Pause"); var p = m.Dialog(620, 580, "일시정지");
            UiKit.Label(p, "오른쪽 클릭   이동, 적을 누르면 그 적을 공격\nQ W E R T   스킬. 누르고 있으면 범위가 보이고 떼면 나감\nA   마우스 쪽으로 가면서 공격\nS   멈춤\nB   상점 열고 닫기\n숫자 1~8   사냥 스테이지 고르기\n포탈   걸어 들어가면 신전과 본인 구역을 오감\nSpace   5초 뒤 바로 시작하기\n마우스 휠   가까이, 멀리\nF1   시험 도구 (실버, 단계 넘기기, 배속)", V(.5f, 1), V(0, -92), V(540, 320), 19, UiKit.Text, TextAnchor.UpperLeft).lineSpacing = 1.3f;
            UiKit.Button(UiKit.Box(p, "Resume", V(.5f, 0), V(0, 96), V(420, 56)), UiKit.Accent, "계속하기 (Esc)", 22, resume); UiKit.Button(UiKit.Box(p, "Select", V(.5f, 0), V(0, 28), V(420, 56)), UiKit.Line, "캐릭터 선택으로", 22, select); return m;
        }

        public static Menu Result(Match match, Player me, Action again, Action select)
        {
            bool win = match.phase == Phase.Victory; var m = new Menu("Result"); var p = m.Dialog(760, 640, win ? "첫 보스를 잡았습니다" : match.stage + "스테이지에서 신전이 무너졌습니다"); int t = (int)match.now;
            string s = me.ch.name + ", " + match.difficulty + "\n걸린 시간  " + t / 60 + "분 " + t % 60 + "초\n전투 레벨  " + me.level + "      처치  " + me.kills + "      쓰러짐  " + me.deaths + "\n준 피해  " + WorldView.Short(me.dealt) + "      받은 피해  " + WorldView.Short(me.taken) + "      회복  " + WorldView.Short(me.healed) + "\n번 실버  " + (int)me.silverEarned + "\n\n<color=#9aa4ba>" + string.Join("\n", match.log) + "</color>";
            UiKit.Label(p, s, V(.5f, 1), V(0, -98), V(660, 380), 21, UiKit.Text, TextAnchor.UpperLeft).lineSpacing = 1.25f; UiKit.Button(UiKit.Box(p, "Again", V(.5f, 0), V(-170, 30), V(320, 60)), UiKit.Accent, "다시 하기", 23, again); UiKit.Button(UiKit.Box(p, "Select", V(.5f, 0), V(170, 30), V(320, 60)), UiKit.Line, "캐릭터 선택으로", 23, select); return m;
        }

        RectTransform Dialog(float w, float h, string title)
        {
            UiKit.Image(UiKit.Fill(canvas.transform, "Shade"), new Color(0, 0, 0, .6f), false, true); var p = UiKit.Box(canvas.transform, "Dialog", V(.5f, .5f), default, V(w, h)); UiKit.Image(p, Art.Hex("1b2030"), true, true); UiKit.Label(p, title, V(.5f, 1), V(0, -26), V(w - 40, 48), 31, UiKit.Gold, TextAnchor.MiddleCenter, true); return p;
        }
    }
}
