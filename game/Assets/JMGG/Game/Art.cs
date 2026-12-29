using System.Collections.Generic;
using JMGG.Core;
using UnityEngine;
using UnityEngine.Rendering;

namespace JMGG
{
    /// <summary>임시 도형, 재질, 바닥 표시를 만드는 도우미.</summary>
    public static class Art
    {
        static readonly Dictionary<string, Material> mats = new Dictionary<string, Material>();
        static Mesh quad;

        public static Vector3 World(V2 p, float y = 0) => new Vector3(p.x, y, p.y);
        public static V2 Flat(Vector3 p) => new V2(p.x, p.z);
        public static Color Hex(string h, float a = 1) { ColorUtility.TryParseHtmlString("#" + h, out var c); c.a = a; return c; }

        static Shader Load(string name) => Resources.Load<Shader>("JMGG/Shaders/" + name);

        public static Material Toon(Color c, float shine = 0, float glow = 0, Texture tex = null)
        {
            string key = c + "/" + shine + "/" + glow + "/" + (tex != null ? tex.name : "");
            if (mats.TryGetValue(key, out var m) && m != null) return m;
            m = new Material(Load("Toon")) { name = key }; m.SetColor("_Color", c); m.SetFloat("_Shine", shine); m.SetFloat("_Glow", glow); if (tex != null) m.mainTexture = tex;
            return mats[key] = m;
        }

        public static Transform Prim(Transform parent, PrimitiveType type, Vector3 pos, Vector3 scale, Color c, Vector3 euler = default, float shine = 0, float glow = 0)
        {
            var go = GameObject.CreatePrimitive(type); var col = go.GetComponent<Collider>(); if (col != null) Object.Destroy(col);
            var t = go.transform; t.SetParent(parent, false); t.localPosition = pos; t.localScale = scale; t.localRotation = Quaternion.Euler(euler);
            var r = go.GetComponent<MeshRenderer>(); r.sharedMaterial = Toon(c, shine, glow); r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; return t;
        }

        /// <summary>그림 한 장을 카메라 쪽으로 세워 보여 주는 판. 화살과 반짝임에 쓴다.</summary>
        public static MeshRenderer Sprite(string tex, float size)
        {
            if (quad == null)
            {
                quad = new Mesh { name = "Quad", vertices = new[] { new Vector3(-.5f, -.5f), new Vector3(.5f, -.5f), new Vector3(.5f, .5f), new Vector3(-.5f, .5f) }, uv = new[] { new Vector2(0, 0), new Vector2(1, 0), new Vector2(1, 1), new Vector2(0, 1) }, colors = new[] { Color.white, Color.white, Color.white, Color.white }, triangles = new[] { 0, 1, 2, 0, 2, 3 } };
            }
            string key = "sprite/" + tex;
            if (!mats.TryGetValue(key, out var m) || m == null) { m = new Material(Load("SkillEffect")) { name = key, mainTexture = Resources.Load<Texture2D>("JMGG/FX/" + tex) }; mats[key] = m; }
            var go = new GameObject("Sprite_" + tex); go.AddComponent<MeshFilter>().sharedMesh = quad; var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterial = m; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; go.transform.localScale = Vector3.one * size; return r;
        }

        public static MeshRenderer Shadow(Transform parent, float radius)
        {
            var g = new GroundShape("Shadow", new Color(0, 0, 0, .32f)); g.Sector(0, radius, 180, 20); g.go.transform.SetParent(parent, false); g.go.transform.localPosition = Vector3.up * .015f; return g.renderer;
        }
    }

    /// <summary>바닥에 그리는 원, 고리, 부채꼴, 직사각형.</summary>
    public class GroundShape
    {
        public readonly GameObject go; public readonly MeshRenderer renderer; readonly Mesh mesh; readonly Material mat;
        static readonly List<Vector3> pos = new List<Vector3>(); static readonly List<int> tri = new List<int>(); static readonly List<Color> col = new List<Color>();

        public GroundShape(string name, Color c)
        {
            go = new GameObject(name); mesh = new Mesh { name = name }; mesh.MarkDynamic(); go.AddComponent<MeshFilter>().sharedMesh = mesh; renderer = go.AddComponent<MeshRenderer>();
            mat = new Material(Resources.Load<Shader>("JMGG/Shaders/Mark")); mat.SetColor("_Color", c); renderer.sharedMaterial = mat; renderer.shadowCastingMode = ShadowCastingMode.Off; renderer.receiveShadows = false;
        }
        public Color Color { set => mat.SetColor("_Color", value); }
        public void Place(V2 at, V2 dir, float y) { go.transform.position = Art.World(at, y); go.transform.rotation = Quaternion.LookRotation(new Vector3(dir.x, 0, dir.y)); }

        /// <summary>z 앞쪽을 가운데로 하는 부채꼴. half가 180이면 원이나 고리다.</summary>
        public void Sector(float inner, float outer, float half, int n = 48)
        {
            pos.Clear(); tri.Clear(); col.Clear();
            for (int i = 0; i <= n; i++)
            {
                float a = Mathf.Lerp(-half, half, i / (float)n) * Mathf.Deg2Rad; var d = new Vector3(Mathf.Sin(a), 0, Mathf.Cos(a));
                pos.Add(d * inner); pos.Add(d * outer); col.Add(Color.white); col.Add(Color.white);
                if (i < n) { int b = i * 2; tri.AddRange(new[] { b, b + 1, b + 3, b, b + 3, b + 2 }); }
            }
            Apply();
        }
        public void Rect(float half, float length)
        {
            pos.Clear(); tri.Clear(); col.Clear();
            pos.Add(new Vector3(-half, 0, 0)); pos.Add(new Vector3(half, 0, 0)); pos.Add(new Vector3(half, 0, length)); pos.Add(new Vector3(-half, 0, length)); for (int i = 0; i < 4; i++) col.Add(Color.white);
            tri.AddRange(new[] { 0, 2, 1, 0, 3, 2 }); Apply();
        }
        void Apply() { mesh.Clear(); mesh.SetVertices(pos); mesh.SetColors(col); mesh.SetTriangles(tri, 0); mesh.RecalculateBounds(); }
        public void Destroy() { Object.Destroy(mesh); Object.Destroy(mat); Object.Destroy(go); }
    }
}
