using System;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace JMGG
{
    /// <summary>화면 부품을 코드로 만드는 도우미. 기준 해상도는 1920x1080이다.</summary>
    public static class UiKit
    {
        public static readonly Color Panel = Art.Hex("161a26", .9f), PanelLight = Art.Hex("262d40", .96f), Line = Art.Hex("3b455f"), Text = Art.Hex("f1eee4"), Dim = Art.Hex("9aa4ba"), Gold = Art.Hex("ffd36a"), Good = Art.Hex("6adf8a"), Bad = Art.Hex("ff6a5a"), Accent = Art.Hex("3f7fd9");
        static Font font; static Sprite round;

        public static Font Font
        {
            get
            {
                if (font == null) font = Font.CreateDynamicFontFromOSFont(new[] { "Malgun Gothic", "맑은 고딕", "Apple SD Gothic Neo", "Noto Sans CJK KR", "NanumGothic" }, 24);
                return font;
            }
        }
        static Sprite Round
        {
            get
            {
                if (round != null) return round;
                const int n = 32, r = 9; var t = new Texture2D(n, n, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp }; var px = new Color[n * n];
                for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) { float dx = Mathf.Max(0, Mathf.Max(r - x - .5f, x + .5f - (n - r))), dy = Mathf.Max(0, Mathf.Max(r - y - .5f, y + .5f - (n - r))); px[y * n + x] = new Color(1, 1, 1, Mathf.Clamp01(r - Mathf.Sqrt(dx * dx + dy * dy) + .5f)); }
                t.SetPixels(px); t.Apply(); return round = Sprite.Create(t, new Rect(0, 0, n, n), new Vector2(.5f, .5f), 100, 0, SpriteMeshType.FullRect, Vector4.one * (r + 1));
            }
        }

        public static Canvas Canvas(string name, int order)
        {
            var go = new GameObject(name); var c = go.AddComponent<Canvas>(); c.renderMode = RenderMode.ScreenSpaceOverlay; c.sortingOrder = order;
            var s = go.AddComponent<CanvasScaler>(); s.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize; s.referenceResolution = new Vector2(1920, 1080); s.screenMatchMode = CanvasScaler.ScreenMatchMode.Expand; go.AddComponent<GraphicRaycaster>();
            if (EventSystem.current == null) { var es = new GameObject("EventSystem"); es.AddComponent<EventSystem>(); es.AddComponent<StandaloneInputModule>(); }
            return c;
        }

        /// <summary>anchor는 부모 안의 기준점(0~1)이자 자신의 기준점이다. pos는 거기서 떨어진 거리.</summary>
        public static RectTransform Box(Transform parent, string name, Vector2 anchor, Vector2 pos, Vector2 size)
        {
            var go = new GameObject(name, typeof(RectTransform)); var r = (RectTransform)go.transform; r.SetParent(parent, false); r.anchorMin = r.anchorMax = r.pivot = anchor; r.anchoredPosition = pos; r.sizeDelta = size; return r;
        }
        public static RectTransform Fill(Transform parent, string name) { var r = Box(parent, name, Vector2.zero, Vector2.zero, Vector2.zero); r.anchorMax = Vector2.one; r.pivot = Vector2.one * .5f; r.offsetMin = r.offsetMax = Vector2.zero; return r; }

        public static Image Image(RectTransform r, Color c, bool rounded = true, bool hit = false) { var i = r.gameObject.AddComponent<Image>(); i.color = c; i.raycastTarget = hit; if (rounded) { i.sprite = Round; i.type = UnityEngine.UI.Image.Type.Sliced; } return i; }
        public static Image Picture(RectTransform r, string path) { var i = r.gameObject.AddComponent<Image>(); i.sprite = Resources.Load<Sprite>(path); i.preserveAspect = true; i.raycastTarget = false; return i; }

        public static Text Label(Transform parent, string text, Vector2 anchor, Vector2 pos, Vector2 size, int fontSize, Color c, TextAnchor align = TextAnchor.MiddleCenter, bool bold = false, bool outline = false)
        {
            var r = Box(parent, "Text", anchor, pos, size); var t = r.gameObject.AddComponent<Text>(); t.font = Font; t.text = text; t.fontSize = fontSize; t.color = c; t.alignment = align; t.raycastTarget = false; t.horizontalOverflow = HorizontalWrapMode.Wrap; t.verticalOverflow = VerticalWrapMode.Overflow; if (bold) t.fontStyle = FontStyle.Bold;
            if (outline) { var o = r.gameObject.AddComponent<Outline>(); o.effectColor = new Color(0, 0, 0, .8f); o.effectDistance = new Vector2(1.5f, -1.5f); }
            return t;
        }

        public static Button Button(RectTransform r, Color c, string text, int fontSize, Action click)
        {
            var img = Image(r, c, true, true); var b = r.gameObject.AddComponent<Button>(); b.targetGraphic = img; var cb = b.colors; cb.highlightedColor = new Color(1.18f, 1.18f, 1.18f); cb.pressedColor = new Color(.8f, .8f, .8f); cb.disabledColor = new Color(.5f, .5f, .5f, .8f); cb.fadeDuration = .05f; b.colors = cb; b.navigation = new Navigation { mode = Navigation.Mode.None };
            b.onClick.AddListener(() => { if (UnityEngine.EventSystems.EventSystem.current != null) UnityEngine.EventSystems.EventSystem.current.SetSelectedGameObject(null); click(); }); if (text != null) { var t = Label(r, text, Vector2.one * .5f, Vector2.zero, Vector2.zero, fontSize, Text, TextAnchor.MiddleCenter, true); var tr = t.rectTransform; tr.anchorMin = Vector2.zero; tr.anchorMax = Vector2.one; tr.offsetMin = tr.offsetMax = Vector2.zero; }
            return b;
        }
        public static Text TextOf(Button b) => b.GetComponentInChildren<Text>();
    }

    /// <summary>체력 막대처럼 왼쪽부터 차는 막대.</summary>
    public class Bar
    {
        public readonly RectTransform root; readonly RectTransform fill, extra; public readonly Image image; public readonly Text text;
        public Bar(Transform parent, Vector2 anchor, Vector2 pos, Vector2 size, Color c, int fontSize = 0)
        {
            root = UiKit.Box(parent, "Bar", anchor, pos, size); UiKit.Image(root, Art.Hex("0a0c12", .85f), size.y > 12); var inner = UiKit.Fill(root, "Inner"); float pad = size.y > 12 ? 3 : 1; inner.offsetMin = Vector2.one * pad; inner.offsetMax = Vector2.one * -pad;
            fill = UiKit.Fill(inner, "Fill"); image = UiKit.Image(fill, c, false); extra = UiKit.Fill(inner, "Shield"); UiKit.Image(extra, Art.Hex("dff4ff", .75f), false); Set(1);
            if (fontSize > 0) text = UiKit.Label(root, "", Vector2.one * .5f, Vector2.zero, size, fontSize, Color.white, TextAnchor.MiddleCenter, true, true);
        }
        public void Set(float f, float shield = 0) { f = Mathf.Clamp01(f); fill.anchorMax = new Vector2(f, 1); extra.anchorMin = new Vector2(Mathf.Max(0, Mathf.Min(f, 1 - shield)), 0); extra.anchorMax = new Vector2(Mathf.Clamp01(Mathf.Min(f, 1 - shield) + shield), 1); }
    }

    /// <summary>마우스를 올렸을 때 설명을 보여 주는 칸.</summary>
    public class Hover : MonoBehaviour, IPointerEnterHandler, IPointerExitHandler
    {
        public Action<bool> changed;
        public void OnPointerEnter(PointerEventData e) => changed?.Invoke(true);
        public void OnPointerExit(PointerEventData e) => changed?.Invoke(false);
    }
}
