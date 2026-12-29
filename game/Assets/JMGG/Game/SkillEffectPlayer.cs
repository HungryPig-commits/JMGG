using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace JMGG
{
    /// <summary>
    /// 이펙트 하나를 재생한다. 시각만으로 모든 면을 계산하고, 같은 텍스처끼리 메시 하나로 묶어 그린다.
    /// 사용: SkillEffectPlayer.Play("Falconer_Q", casterTransform);
    /// </summary>
    public class SkillEffectPlayer : MonoBehaviour
    {
        class Batch
        {
            public Mesh mesh; public GameObject go;
            public readonly List<Vector3> pos = new List<Vector3>(); public readonly List<Color> col = new List<Color>();
            public readonly List<Vector2> uv = new List<Vector2>(); public readonly List<int> tri = new List<int>();
        }

        static readonly Dictionary<string, Material> materials = new Dictionary<string, Material>();

        readonly Dictionary<string, Batch> batches = new Dictionary<string, Batch>();
        readonly List<MeshRenderer> domes = new List<MeshRenderer>();
        MaterialPropertyBlock block;
        SkillEffect effect; Transform caster; float time, speed, warpFrom, warpBy; int domeCount; bool attach;
        Vector3 camR, camU, camPos;

        /// <summary>화면 흔들림 세기(미터). 카메라 쪽에서 읽어 쓴다.</summary>
        public static float Shake { get; private set; }
        static int shakeFrame;
        static readonly List<SkillEffectPlayer> playing = new List<SkillEffectPlayer>();
        /// <summary>재생 중인 이펙트를 모두 지운다. 판을 끝낼 때 쓴다.</summary>
        public static void Clear() { foreach (var p in playing.ToArray()) if (p != null) Destroy(p.gameObject); playing.Clear(); }
        public float Elapsed => time;
        public SkillEffect Effect => effect;

        /// <summary>
        /// speed는 재생 속도. fxDist는 이펙트가 만들어진 거리이고 dist는 실제로 쓴 거리라서, 그 차이만큼 먼 쪽의 그림을 옮긴다.
        /// attach가 참이면 이펙트가 시전자를 따라다닌다.
        /// </summary>
        public static SkillEffectPlayer Play(string id, Transform caster, float speed = 1, float fxDist = 0, float dist = 0, float radius = 0, bool attach = false)
        {
            var e = EffectLibrary.Find(id);
            if (e == null || caster == null) return null;
            var go = new GameObject("FX_" + id);
            go.transform.SetPositionAndRotation(caster.position, Quaternion.Euler(0, caster.eulerAngles.y, 0));
            var p = go.AddComponent<SkillEffectPlayer>();
            p.effect = e; p.caster = caster; p.block = new MaterialPropertyBlock(); p.speed = speed; p.attach = attach; playing.Add(p);
            p.warpFrom = Mathf.Max(.7f, fxDist - radius - .3f); p.warpBy = fxDist > 0 ? dist - fxDist : 0;
            return p;
        }

        void LateUpdate()
        {
            time += Time.deltaTime * speed;
            if (attach && caster != null) transform.position = new Vector3(caster.position.x, 0, caster.position.z);
            if (effect == null || time > effect.dur + 1.5f) { Destroy(gameObject); return; }
            Draw(time);
        }

        void OnDestroy()
        {
            foreach (var b in batches.Values) Destroy(b.mesh);
            playing.Remove(this);
            Shake = 0;
        }

        void Draw(float now)
        {
            var cam = Camera.main; if (cam == null) return;
            camR = transform.InverseTransformDirection(cam.transform.right);
            camU = transform.InverseTransformDirection(cam.transform.up);
            camPos = transform.InverseTransformPoint(cam.transform.position);
            foreach (var b in batches.Values) { b.pos.Clear(); b.col.Clear(); b.uv.Clear(); b.tri.Clear(); }
            foreach (var d in domes) d.enabled = false;
            domeCount = 0; float shake = 0;
            for (int i = 0; i < effect.fx.Length; i++)
            {
                var e = effect.fx[i]; float u = now - e.t; if (u < 0) continue;
                var o = e.follow && caster != null ? transform.InverseTransformPoint(caster.position) : Vector3.zero;
                switch (e.k)
                {
                    case "q": DrawQuad(e, u, o); break;
                    case "p": DrawParticles(e, u, o, i); break;
                    case "arc": DrawArc(e, u, o); break;
                    case "dome": DrawDome(e, u, o); break;
                    case "shake": if (u < e.life) shake = Mathf.Max(shake, e.a * (1 - u / e.life)); break;
                }
            }
            if (shakeFrame != Time.frameCount) { shakeFrame = Time.frameCount; Shake = 0; }
            Shake = Mathf.Max(Shake, shake);
            foreach (var b in batches.Values)
            {
                b.mesh.Clear(); b.go.SetActive(b.pos.Count > 0); if (b.pos.Count == 0) continue;
                b.mesh.SetVertices(b.pos); b.mesh.SetColors(b.col); b.mesh.SetUVs(0, b.uv); b.mesh.SetTriangles(b.tri, 0);
                b.mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 60);
            }
        }

        // ---------- 계산 도우미 ----------
        static float Rnd(int i, float s) { double v = System.Math.Sin(i * 12.9898 + s * 78.233) * 43758.5453; return (float)(v - System.Math.Floor(v)); }
        static float Ease(float t, string e)
        {
            switch (e)
            {
                case "o": return 1 - Mathf.Pow(1 - t, 3);
                case "q": return 1 - Mathf.Pow(1 - Mathf.Min(1, t * 6), 3);
                case "b": return t < .25f ? 1 - Mathf.Pow(1 - t * 4, 3) : 1;
                case "i": return t * t;
                default: return t;
            }
        }
        static float Envelope(float t, float life, float fi, float fo)
        {
            float a = fi > 0 ? t / fi : 1, b = fo < 0 ? (1 - t / life) * 2 : fo > 0 ? (life - t) / fo : 1;
            return Mathf.Clamp01(Mathf.Min(a, b));
        }
        static Color Shade(Color c, float a) { if (QualitySettings.activeColorSpace == ColorSpace.Linear) c = c.linear; c.a = a; return c; }
        Vector3 Warp(Vector3 p) { if (warpBy != 0 && p.z > warpFrom) p.z += warpBy; return p; }
        Vector3 PathAt(FxPart e, float f, Vector3 o)
        {
            if (!e.hasTo) return Warp(e.at) + o;
            var p = Vector3.LerpUnclamped(Warp(e.at), Warp(e.to), f); p.y += e.arc * 4 * f * (1 - f); return p + o;
        }

        Batch GetBatch(string tex, bool add)
        {
            string key = tex + (add ? "+" : "");
            if (batches.TryGetValue(key, out var b)) return b;
            if (!materials.TryGetValue(key, out var m) || m == null)
            {
                m = new Material(Shader.Find("JMGG/SkillEffect")) { name = "FX_" + key };
                if (tex.Length > 0) m.mainTexture = Resources.Load<Texture2D>("JMGG/FX/" + tex);
                m.SetFloat("_Cover", add ? .6f : 1f); m.renderQueue = add ? 3010 : 3000; materials[key] = m;
            }
            b = new Batch { go = new GameObject("Batch_" + key), mesh = new Mesh { name = key } };
            b.mesh.MarkDynamic(); b.go.transform.SetParent(transform, false); b.go.AddComponent<MeshFilter>().sharedMesh = b.mesh;
            var r = b.go.AddComponent<MeshRenderer>(); r.sharedMaterial = m; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false;
            return batches[key] = b;
        }
        void AddQuad(Batch b, Vector3 p0, Vector3 p1, Vector3 p2, Vector3 p3, Color c0, Color c1, Color c2, Color c3)
        {
            int n = b.pos.Count; b.pos.Add(p0); b.pos.Add(p1); b.pos.Add(p2); b.pos.Add(p3); b.col.Add(c0); b.col.Add(c1); b.col.Add(c2); b.col.Add(c3);
            b.uv.Add(new Vector2(0, 0)); b.uv.Add(new Vector2(1, 0)); b.uv.Add(new Vector2(1, 1)); b.uv.Add(new Vector2(0, 1));
            b.tri.Add(n); b.tri.Add(n + 1); b.tri.Add(n + 2); b.tri.Add(n); b.tri.Add(n + 2); b.tri.Add(n + 3);
        }
        void Push(string tex, bool add, Vector3 c, Vector3 x, Vector3 y, Color col, float a)
        {
            if (a <= .003f) return; var k = Shade(col, a);
            AddQuad(GetBatch(tex, add), c - x - y, c + x - y, c + x + y, c - x + y, k, k, k, k);
        }

        // ---------- 면 ----------
        void DrawQuad(FxPart e, float u, Vector3 o)
        {
            if (u > e.life) return;
            float f = u / e.life, s = Mathf.LerpUnclamped(e.s.x, e.s.y, Ease(f, e.ease)) * (e.ease == "b" ? Ease(f, "b") : 1) / 2, w = s * e.asp, yaw = 0;
            var c = PathAt(e, Ease(f, e.mt), o);
            if (e.hasOrbit) { float a = (e.orbitPhase + e.orbitSpeed * u) * Mathf.Deg2Rad; c.x += Mathf.Sin(a) * e.orbitR; c.z += Mathf.Cos(a) * e.orbitR; yaw = a + Mathf.PI / 2; }
            if (e.rise > 0) c.y -= e.rise * Mathf.Pow(1 - Mathf.Min(1, u / .22f), 2);
            if (e.wob > 0) c.y += Mathf.Sin(u * 5 + c.x * 3) * e.wob;
            string tex = e.frames != null && e.frames.Length > 0 ? e.frames[(int)(u * 14) % e.frames.Length] : e.tex;
            float alpha = e.a * Envelope(u, e.life, e.fi, e.fo), r = (e.rot + e.spin * u) * Mathf.Deg2Rad, cr = Mathf.Cos(r), sr = Mathf.Sin(r);
            Vector3 X, Y;
            switch (e.f)
            {
                case "cam": c.y = Mathf.Max(c.y, s * Mathf.Abs(camU.y) * .92f); X = camR * cr + camU * sr; Y = -camR * sr + camU * cr; break;
                case "fly": Y = new Vector3(Mathf.Sin(yaw), 0, Mathf.Cos(yaw)); X = Vector3.Cross(Y, (camPos - c).normalized).normalized; var flat = new Vector3(Mathf.Cos(yaw), 0, -Mathf.Sin(yaw)); if (Vector3.Dot(X, flat) < 0) X = -X; X = Vector3.Lerp(X, flat, .45f).normalized; break;
                case "gnd": { float a = yaw - r; X = new Vector3(Mathf.Cos(a), 0, -Mathf.Sin(a)); Y = new Vector3(Mathf.Sin(a), 0, Mathf.Cos(a)); break; }
                case "fwd": X = new Vector3(cr, sr, 0); Y = new Vector3(-sr, cr, 0); break;
                case "rad": case "tan": { float a = Mathf.Atan2(e.at.x, e.at.z); X = new Vector3(Mathf.Cos(a), 0, -Mathf.Sin(a)); Y = Vector3.up; break; }
                default:
                    var d = (e.hasDir ? e.d : Warp(e.to) - Warp(e.at)).normalized;
                    if (e.f == "dive") { Y = d; X = Vector3.Cross(d, camPos - c).normalized; } else { X = d; Y = Vector3.Cross(camPos - c, d).normalized; }
                    break;
            }
            Push(tex, e.add, c, X * w, Y * s, e.c, alpha);
        }

        // ---------- 입자 ----------
        void DrawParticles(FxPart e, float u, Vector3 o, int seed)
        {
            if (u > e.dur + e.lifeRange.y) return;
            for (int i = 0; i < e.n; i++)
            {
                int id = i + 1; float H(int j) => Rnd(id, seed + j * 7.13f);
                float born = e.dur * (i + H(0) * .8f) / e.n, a = u - born, life = Mathf.Lerp(e.lifeRange.x, e.lifeRange.y, H(1));
                if (a < 0 || a > life) continue;
                float f = a / life; var c = PathAt(e, e.dur > 0 ? born / e.dur : 0, o);
                float th = e.half ? H(2) * Mathf.PI - Mathf.PI / 2 : H(2) * Mathf.PI * 2, cz = H(3) * 2 - 1, sz = Mathf.Sqrt(1 - cz * cz);
                Vector3 outward = new Vector3(Mathf.Sin(th) * sz, cz, Mathf.Cos(th) * sz), flat = new Vector3(Mathf.Sin(th), 0, Mathf.Cos(th)), q = Vector3.zero, v;
                switch (e.shape)
                {
                    case "disc": q = flat * e.r * Mathf.Sqrt(H(4)); break;
                    case "ring": q = flat * e.r; break;
                    case "sph": q = outward * e.r; break;
                    case "line": q = new Vector3((H(4) * 2 - 1) * e.r, 0, 0); break;
                }
                float speed = Mathf.Lerp(e.v.x, e.v.y, H(5));
                switch (e.dir)
                {
                    case "out": v = e.shape == "ring" || e.shape == "disc" ? new Vector3(flat.x, Mathf.Abs(cz) * .8f, flat.z) : outward; break;
                    case "flat": v = flat; break;
                    case "up": v = Vector3.up; break;
                    case "down": v = new Vector3(flat.x * .3f, -1, flat.z * .3f); break;
                    case "in": v = -outward; break;
                    case "tan": v = new Vector3(flat.z, 0, -flat.x); break;
                    default: float g = Mathf.Tan(e.sprd * Mathf.Deg2Rad); v = new Vector3(outward.x * g, outward.y * g, 1); break;
                }
                v *= speed; v.y += e.up * (.5f + H(6));
                float dist = e.drag > 0 ? (1 - Mathf.Exp(-e.drag * a)) / e.drag : a;
                if (e.dir == "in") dist = Mathf.Min(dist, e.r / Mathf.Max(speed, .01f));
                c += q + v * dist; c.y = Mathf.Max(.03f, c.y - e.g * a * a / 2);
                float s = Mathf.LerpUnclamped(e.s.x, e.s.y, f) * (.7f + .6f * H(7)) / 2, alpha = e.a * Mathf.Min(1, f * 8, (1 - f) * 2.2f);
                var col = Color.Lerp(e.c, e.c1, f * 1.6f);
                if (e.stretch) { v.y -= e.g * a; v.Normalize(); Push(e.tex, e.add, c, v * s, Vector3.Cross(camPos - c, v).normalized * s * .28f, col, alpha); }
                else
                {
                    c.y = Mathf.Max(c.y, s * Mathf.Abs(camU.y) * .85f);
                    float r = (e.spin != 0 ? H(8) * 360 + e.spin * (H(9) > .5f ? 1 : -1) * a : e.tex == "smoke" ? H(8) * 360 + a * 25 : 0) * Mathf.Deg2Rad, cr = Mathf.Cos(r) * s, sr = Mathf.Sin(r) * s;
                    Push(e.tex, e.add, c, camR * cr + camU * sr, -camR * sr + camU * cr, col, alpha);
                }
            }
        }

        // ---------- 베기 자국 ----------
        static readonly float[] bandFrom = { -1f, .25f, .62f }, bandTo = { .25f, .62f, 1f }, alphaFrom = { 0, 1, 1 }, alphaTo = { 1, 1, 0 };
        void DrawArc(FxPart e, float u, Vector3 o)
        {
            if (u > e.life) return; const int N = 26;
            float f = u / e.life, head = Ease(Mathf.Min(1, f * 1.7f), "o"), fade = Mathf.Min(1, (1 - f) * 2.5f), tilt = e.tilt * Mathf.Deg2Rad; var b = GetBatch("", true);
            Vector3 P(float g, float r) { float a = Mathf.Lerp(e.a0, e.a1, g) * Mathf.Deg2Rad, x = Mathf.Sin(a) * r, z = Mathf.Cos(a) * r; return Warp(e.at) + o + new Vector3(x * Mathf.Cos(tilt), x * Mathf.Sin(tilt), z); }
            float Al(float g) { float d = (head - g) / Mathf.Min(e.tail, 1.5f); return d < 0 ? 0 : Mathf.Max(0, 1 - d) * fade; }
            float W(float g) => e.w * (.25f + .75f * Mathf.Sin(Mathf.PI * Mathf.Min(1, g * .9f + .08f))) * .6f;
            for (int j = 0; j < N; j++)
            {
                float g0 = j / (float)N, g1 = (j + 1) / (float)N, A0 = Al(g0) * .9f, A1 = Al(g1) * .9f; if (A0 + A1 <= 0) continue;
                for (int k = 0; k < 3; k++)
                {
                    var c = k == 1 ? e.c1 : e.c;
                    AddQuad(b, P(g0, e.r + bandFrom[k] * W(g0)), P(g1, e.r + bandFrom[k] * W(g1)), P(g1, e.r + bandTo[k] * W(g1)), P(g0, e.r + bandTo[k] * W(g0)),
                        Shade(c, A0 * alphaFrom[k]), Shade(c, A1 * alphaFrom[k]), Shade(c, A1 * alphaTo[k]), Shade(c, A0 * alphaTo[k]));
                }
            }
        }

        // ---------- 보호막 ----------
        void DrawDome(FxPart e, float u, Vector3 o)
        {
            if (u > e.life) return;
            float r = Mathf.LerpUnclamped(e.r2.x, e.r2.y, Ease(u / e.life, "o")); if (e.grow > 0) r *= 1 - Mathf.Pow(1 - Mathf.Min(1, u / e.grow), 3);
            if (domeCount >= domes.Count)
            {
                var go = GameObject.CreatePrimitive(PrimitiveType.Sphere); Destroy(go.GetComponent<Collider>()); go.name = "Dome"; go.transform.SetParent(transform, false);
                var mr = go.GetComponent<MeshRenderer>(); mr.shadowCastingMode = ShadowCastingMode.Off; mr.receiveShadows = false;
                if (!materials.TryGetValue("dome", out var m) || m == null) { m = new Material(Shader.Find("JMGG/SkillDome")) { renderQueue = 3020 }; materials["dome"] = m; }
                mr.sharedMaterial = m; domes.Add(mr);
            }
            var d = domes[domeCount++]; d.enabled = true; d.transform.localPosition = Warp(e.at) + o; d.transform.localScale = Vector3.one * Mathf.Max(.02f, r * 2);
            block.SetColor("_Color", Shade(e.c, e.a * Envelope(u, e.life, e.fi, e.fo))); block.SetFloat("_Ground", transform.position.y); d.SetPropertyBlock(block);
        }
    }
}
