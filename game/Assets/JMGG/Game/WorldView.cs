using System.Collections.Generic;
using JMGG.Core;
using UnityEngine;

namespace JMGG
{
    /// <summary>한 판의 화면. 유닛, 이펙트, 바닥 표시를 그리고 전투 규칙이 알린 일을 그림으로 바꾼다.</summary>
    public class WorldView
    {
        class Flyer { public MeshRenderer r; public Vector3 from, to; public float t, life, size, grow; public bool aim; }
        readonly Match match; readonly Hud hud; readonly Transform root;
        readonly Dictionary<Unit, UnitView> views = new Dictionary<Unit, UnitView>(); readonly Dictionary<Shot, MeshRenderer> shots = new Dictionary<Shot, MeshRenderer>();
        readonly Dictionary<Telegraph, GroundShape[]> marks = new Dictionary<Telegraph, GroundShape[]>(); readonly List<Flyer> flyers = new List<Flyer>();
        readonly List<GroundShape> owned = new List<GroundShape>(); readonly GroundShape select, aimRange, aimArea; Transform crystal; float crystalFlash;
        MeshRenderer openingMark; readonly GroundShape shieldRing;
        static readonly List<object> gone = new List<object>();

        public IEnumerable<UnitView> Views => views.Values;
        public UnitView Of(Unit u) => views.TryGetValue(u, out var v) ? v : null;

        public WorldView(Match m, Hud hud)
        {
            match = m; this.hud = hud; root = new GameObject("World").transform; BuildArena(); foreach (var p in m.players) BuildZone(p);
            select = Shape("Select", Art.Hex("ff6a5a", .8f)); aimRange = Shape("AimRange", Art.Hex("ffffff", .12f)); aimArea = Shape("AimArea", Art.Hex("6ad4ff", .35f)); shieldRing = Shape("Shield", Art.Hex("7ad8ff", .5f)); HideAim();
            openingMark = Art.Sprite("target", 1.1f); openingMark.transform.SetParent(root); openingMark.enabled = false;
        }
        GroundShape Shape(string n, Color c) { var g = new GroundShape(n, c); g.go.transform.SetParent(root); owned.Add(g); return g; }

        // ---------- 무대 ----------
        void Ground(V2 at, float r, Color c, Color edge)
        {
            // 원기둥은 높이가 2라서 상자는 두 배로 키워야 윗면이 같다
            Art.Prim(root, PrimitiveType.Cube, Art.World(at, -.55f), new Vector3(r * 2 + 3, 1, r * 2 + 3), edge); Art.Prim(root, PrimitiveType.Cube, Art.World(at, -.5f), new Vector3(r * 2, 1, r * 2), c);
        }
        void BuildArena()
        {
            V2 T = match.core.pos; Ground(default, Rules.ArenaRadius, Art.Hex("5d7a5a"), Art.Hex("3b4a44")); var path = Art.Hex("8c7c5e", .55f);
            for (int i = 0; i < match.Gates; i++)
            {
                var g = match.GatePos(i); var way = g - T; var road = Shape("Road", path); road.Rect(2, way.Len); road.Place(T, way.Norm, .005f);
                foreach (int k in new[] { -1, 1 }) { var at = g + way.Norm.Right * (k * 3); Art.Prim(root, PrimitiveType.Cylinder, Art.World(at, 1.5f), new Vector3(.8f, 1.5f, .8f), Art.Hex("4a4458")); Art.Prim(root, PrimitiveType.Sphere, Art.World(at, 3.3f), Vector3.one * .9f, Art.Hex("ff7a4a"), default, 0, 1); }
            }
            Rocks(default, Rules.ArenaRadius, 42, 7, Art.Hex("6e7480"), Art.Hex("4a6b48"));
            // 신전: 계단 위에 기둥 여덟 개를 세우고 가운데에 수정을 띄운다. 위에서 내려다보므로 지붕은 테두리만 둔다
            var stone = Art.Hex("c9c4b4"); var gold = Art.Hex("c9a75a"); float R = match.core.radius;
            for (int i = 0; i < 3; i++) Art.Prim(root, PrimitiveType.Cylinder, Art.World(T, .12f + i * .24f), new Vector3((R + .3f - i * .3f) * 2, .12f, (R + .3f - i * .3f) * 2), Art.Hex(i == 0 ? "8f8b80" : i == 1 ? "aaa598" : "c9c4b4"));
            float ring = R - .6f, side = 2 * ring * Mathf.Tan(Mathf.PI / 8);
            for (int i = 0; i < 8; i++)
            {
                var d = V2.FromAngle(i * 45 + 22.5f) * ring; Art.Prim(root, PrimitiveType.Cylinder, Art.World(T + d, 2.2f), new Vector3(.42f, 1.5f, .42f), stone); Art.Prim(root, PrimitiveType.Cube, Art.World(T + d, .82f), new Vector3(.62f, .2f, .62f), gold, new Vector3(0, i * 45 + 22.5f, 0), .5f); Art.Prim(root, PrimitiveType.Cube, Art.World(T + d, 3.75f), new Vector3(.62f, .2f, .62f), gold, new Vector3(0, i * 45 + 22.5f, 0), .5f);
                Art.Prim(root, PrimitiveType.Cube, Art.World(T + V2.FromAngle(i * 45) * ring * Mathf.Cos(Mathf.PI / 8), 4.02f), new Vector3(side + .3f, .34f, .5f), stone, new Vector3(0, i * 45, 0));
            }
            Art.Prim(root, PrimitiveType.Cylinder, Art.World(T, .95f), new Vector3(1.5f, .25f, 1.5f), gold, default, .5f);
            crystal = new GameObject("신전 수정").transform; crystal.SetParent(root); crystal.position = Art.World(T, 2.4f); Art.Prim(crystal, PrimitiveType.Cube, Vector3.zero, new Vector3(1.3f, 1.3f, 1.3f), Art.Hex("5ad0ff"), new Vector3(45, 0, 35), .6f, .5f);
            returnGate = BuildPortal(match.ReturnPos, Rules.ReturnRadius / 1.3f);
        }

        // ---------- 포탈 ----------
        class Portal { public Renderer glow; public Transform swirl; public bool open = true; }
        Portal returnGate;
        /// <summary>돌로 두른 세로 고리와 빛나는 막.</summary>
        Portal BuildPortal(V2 at, float size)
        {
            var frame = Art.Hex("8a84a0"); Art.Prim(root, PrimitiveType.Cylinder, Art.World(at, .08f), new Vector3(3.6f * size, .08f, 3.6f * size), Art.Hex("5a5468"));
            // 위에서 내려다봐도 고리가 보이게 조금 눕힌다
            var ring = new GameObject("포탈").transform; ring.SetParent(root); ring.localScale = Vector3.one * size; ring.position = Art.World(at, 1.7f * size); ring.rotation = Quaternion.Euler(28, 0, 0);
            for (int i = 0; i < 12; i++) { float a = i * 30 * Mathf.Deg2Rad; Art.Prim(ring, PrimitiveType.Cube, new Vector3(Mathf.Cos(a) * 1.4f, Mathf.Sin(a) * 1.7f, 0), new Vector3(.45f, .85f, .45f), i % 3 == 0 ? Art.Hex("c9a75a") : frame, new Vector3(0, 0, i * 30)); }
            var film = Art.Prim(ring, PrimitiveType.Cylinder, Vector3.zero, new Vector3(2.5f, .04f, 3.1f), PortalColor(true), new Vector3(90, 0, 0), .3f, .35f); var g = new Portal { glow = film.GetComponent<Renderer>() };
            var sw = Art.Sprite("rays", 2.2f); sw.transform.SetParent(ring); sw.transform.localPosition = Vector3.back * .3f; g.swirl = sw.transform; return g;
        }
        static Color PortalColor(bool open) => Art.Hex(open ? "7a5af0" : "4a4a55");
        void TickPortal(Portal g, bool open)
        {
            g.swirl.localRotation = Quaternion.Euler(0, 0, match.now * 60); if (g.open == open) return; g.open = open; g.swirl.gameObject.SetActive(open); g.glow.sharedMaterial = Art.Toon(PortalColor(open), open ? .3f : 0, open ? .35f : 0);
        }
        class Zone { public Player owner; public Renderer ground, edge, water; public Portal gate; public int stage; public bool ready = true; }
        readonly List<Zone> zones = new List<Zone>();
        /// <summary>사냥 스테이지마다 다른 땅 색. 끝을 넘으면 처음부터 다시 쓴다.</summary>
        static readonly string[] ZoneColors = { "7fa05a", "6b8a4a", "a08a5e", "7a6a8a", "5a7a66", "b09a52", "a9bccb", "7a4a3e" };
        void BuildZone(Player p)
        {
            V2 at = p.Home; Ground(at, Rules.ZoneRadius, Art.Hex(ZoneColors[0]), Art.Hex("4c5f3a")); int n = root.childCount; var z = new Zone { owner = p, edge = root.GetChild(n - 2).GetComponent<Renderer>(), ground = root.GetChild(n - 1).GetComponent<Renderer>() }; zones.Add(z);
            Rocks(at, Rules.ZoneRadius, 18, 5, Art.Hex("8b92a0"), Art.Hex("4f7a3e"));
            // 몬스터가 나오는 고정된 자리와 신전으로 가는 포탈
            var c = match.CampPos(p); var area = Shape("Camp", Art.Hex("2a2018", .28f)); area.Sector(0, 3, 180); area.Place(c, new V2(0, 1), .006f); var rim = Shape("CampRim", Art.Hex("ffe2a0", .45f)); rim.Sector(3, 3.15f, 180); rim.Place(c, new V2(0, 1), .008f);
            z.gate = BuildPortal(match.PortalPos(p), Rules.PortalRadius / 1.3f);
            // 회복 샘
            var s = match.SpringPos(p); float r = match.spec.springRadius; Art.Prim(root, PrimitiveType.Cylinder, Art.World(s, .1f), new Vector3(r * 2 + .7f, .1f, r * 2 + .7f), Art.Hex("a8aebb"));
            z.water = Art.Prim(root, PrimitiveType.Cylinder, Art.World(s, .14f), new Vector3(r * 2, .08f, r * 2), Water(true), default, .6f, .12f).GetComponent<Renderer>();
            for (int i = 0; i < 6; i++) Art.Prim(root, PrimitiveType.Cube, Art.World(s + V2.FromAngle(i * 60 + 30) * (r + .35f), .28f), new Vector3(.6f, .45f, .5f), Art.Hex("8b92a0"), new Vector3(0, i * 60 + 30, 0));
        }
        static Color Water(bool ready) => Art.Hex(ready ? "3fb4d8" : "4a6672");
        void TickZones()
        {
            TickPortal(returnGate, match.ReturnOpen);
            foreach (var z in zones)
            {
                TickPortal(z.gate, match.PortalOpen);
                if (z.stage != z.owner.huntStage) { z.stage = z.owner.huntStage; var c = Art.Hex(ZoneColors[(z.stage - 1) % ZoneColors.Length]); z.ground.sharedMaterial = Art.Toon(c); var d = c * .6f; d.a = 1; z.edge.sharedMaterial = Art.Toon(d); }
                bool ready = match.now >= z.owner.springReady; if (ready != z.ready) { z.ready = ready; z.water.sharedMaterial = Art.Toon(Water(ready), ready ? .6f : 0, ready ? .12f : 0); }
            }
        }
        /// <summary>가운데에서 ang 방향으로 뻗어 네모난 가장자리에 닿는 자리.</summary>
        static V2 Edge(float ang, float r) { var d = V2.FromAngle(ang); return d * (r / Mathf.Max(Mathf.Abs(d.x), Mathf.Abs(d.y))); }
        /// <summary>가장자리에 나무와 바위를 둘러 끝이 어디인지 보여 준다.</summary>
        void Rocks(V2 at, float r, int n, int seed, Color rock, Color leaf)
        {
            var rng = new System.Random(seed); float R(float a, float b) => a + (float)rng.NextDouble() * (b - a);
            for (int i = 0; i < n; i++)
            {
                var p = at + Edge(i * 360f / n + R(-4, 4), r + R(.2f, 1.2f)); bool gate = false; if (r == Rules.ArenaRadius) for (int g = 0; g < match.Gates; g++) gate |= V2.Dist(p, match.GatePos(g)) < 5; if (gate) continue;
                float s = R(.8f, 1.4f);
                if (i % 3 == 0) Art.Prim(root, PrimitiveType.Cube, Art.World(p, .5f * s), new Vector3(1.6f, 1.3f, 1.4f) * s, rock, new Vector3(R(0, 40), R(0, 360), R(0, 40)));
                else { Art.Prim(root, PrimitiveType.Cylinder, Art.World(p, .7f * s), new Vector3(.35f, .7f, .35f) * s, Art.Hex("6b4a34")); Art.Prim(root, PrimitiveType.Sphere, Art.World(p, 2.1f * s), new Vector3(2.1f, 2.2f, 2.1f) * s, leaf); }
            }
            for (int i = 0; i < n; i++) { var p = at + new V2(R(-.95f, .95f), R(-.95f, .95f)) * r; if (V2.Dist(p, r == Rules.ArenaRadius ? match.core.pos : at + Rules.Spring) < 5) continue; Art.Prim(root, PrimitiveType.Sphere, Art.World(p, .02f), new Vector3(R(.5f, 1.4f), .06f, R(.5f, 1.4f)), leaf); }
        }

        // ---------- 매 프레임 ----------
        public void Tick(float dt, float alpha, Camera cam, Player me)
        {
            foreach (var p in match.players) Ensure(p); foreach (var e in match.enemies) Ensure(e);
            foreach (var e in match.events) Show(e, cam, me); match.events.Clear();

            gone.Clear();
            foreach (var kv in views) { kv.Value.Tick(dt, alpha, match.now); if (kv.Value.Finished || !kv.Key.dead && kv.Key is Enemy en && !match.enemies.Contains(en)) gone.Add(kv.Key); }
            foreach (Unit u in gone) { views[u].Destroy(); views.Remove(u); }

            // 날아가는 공격
            foreach (var s in match.shots)
            {
                if (!shots.TryGetValue(s, out var r)) { string k = s.kind; shots[s] = r = Art.Sprite(k == "Falconer" ? "arrow" : k == "Alchemist" ? "flask_fire" : k == "Bard" ? "note" : "ball", k == "Falconer" ? 1.3f : .8f); r.transform.SetParent(root); }
                r.transform.position = Art.World(V2.Lerp(s.prev, s.pos, alpha), 1.1f); if (s.kind == "Falconer") Along(r.transform, new Vector3(s.dir.x, 0, s.dir.y), cam); else r.transform.rotation = cam.transform.rotation;
            }
            gone.Clear(); foreach (var s in shots.Keys) if (!match.shots.Contains(s)) gone.Add(s); foreach (Shot s in gone) { Object.Destroy(shots[s].gameObject); shots.Remove(s); }

            TickMarks(); TickZones(); TickFlyers(dt, cam);
            crystal.Rotate(0, dt * 25, 0, Space.World); crystalFlash = Mathf.MoveTowards(crystalFlash, 0, dt * 4); crystal.localScale = Vector3.one * (1 + crystalFlash * .18f); crystal.position = Art.World(match.core.pos, 2.3f + Mathf.Sin(match.now * 1.5f) * .12f);

            bool focus = me.focus != null && !me.focus.dead; select.go.SetActive(focus); if (focus) { select.Sector(me.focus.radius + .15f, me.focus.radius + .3f, 180); select.Place(V2.Lerp(me.focus.prev, me.focus.pos, alpha), new V2(0, 1), .03f); }
            var mark = me.marked; openingMark.enabled = mark != null && !mark.dead; if (openingMark.enabled) { openingMark.transform.position = Art.World(V2.Lerp(mark.prev, mark.pos, alpha), (Of(mark)?.height ?? 1.5f) * .6f) - cam.transform.forward * (mark.radius + 1); openingMark.transform.rotation = cam.transform.rotation * Quaternion.Euler(0, 0, match.now * 120); }
            Unit shielded = match.core.Shield(match.now) > 0 ? match.core : null; shieldRing.go.SetActive(shielded != null); if (shielded != null) { shieldRing.Sector(3.4f, 3.8f, 180); shieldRing.Place(match.core.pos, new V2(0, 1), .32f); }
        }
        void Ensure(Unit u) { if (!views.ContainsKey(u)) { var v = new UnitView(u); v.root.transform.SetParent(root); views[u] = v; } }
        static void Along(Transform t, Vector3 dir, Camera cam) { var up = Vector3.Cross(cam.transform.forward, dir).normalized; t.rotation = Quaternion.LookRotation(Vector3.Cross(dir, up), up); }

        void TickMarks()
        {
            foreach (var t in match.telegraphs)
            {
                if (!marks.TryGetValue(t, out var g)) marks[t] = g = new[] { Shape("Danger", Art.Hex("ff4a3a", .22f)), Shape("DangerFill", Art.Hex("ff4a3a", .38f)) };
                float f = Mathf.Clamp01((match.now - t.start) / Mathf.Max(.01f, t.end - t.start)); g[0].Sector(t.inner, t.radius, t.half); g[1].Sector(t.inner, Mathf.Lerp(t.inner, t.radius, f), t.half); g[0].Place(t.pos, t.dir, .02f); g[1].Place(t.pos, t.dir, .025f);
            }
            gone.Clear(); foreach (var t in marks.Keys) if (!match.telegraphs.Contains(t)) gone.Add(t);
            foreach (Telegraph t in gone) { foreach (var g in marks[t]) { owned.Remove(g); g.Destroy(); } marks.Remove(t); }
        }

        void Fly(string tex, Vector3 from, Vector3 to, float life, float size, float grow = 0, bool aim = false) { var r = Art.Sprite(tex, size); r.transform.SetParent(root); r.transform.position = from; flyers.Add(new Flyer { r = r, from = from, to = to, life = life, size = size, grow = grow, aim = aim }); }
        void TickFlyers(float dt, Camera cam)
        {
            for (int i = flyers.Count - 1; i >= 0; i--)
            {
                var f = flyers[i]; f.t += dt; float k = f.t / f.life; if (k >= 1) { Object.Destroy(f.r.gameObject); flyers.RemoveAt(i); continue; }
                f.r.transform.position = Vector3.Lerp(f.from, f.to, k); f.r.transform.localScale = Vector3.one * (f.size + f.grow * k); if (f.aim) Along(f.r.transform, f.to - f.from, cam); else f.r.transform.rotation = cam.transform.rotation;
            }
        }

        void Show(GameEvent e, Camera cam, Player me)
        {
            var v = e.unit != null ? Of(e.unit) : null; float h = v?.height ?? 3; var top = Art.World(e.pos, h + .2f);
            switch (e.type)
            {
                case Ev.Damage:
                    if (e.unit is Enemy en) { v?.Flash(Color.white); if (e.other == me) hud.Pop(top, Short(e.value), e.crit ? Art.Hex("ffd23a") : Color.white, e.crit ? 34 : 24); if (en.boss == null || e.crit) Fly("star", Art.World(e.pos, h * .5f) - cam.transform.forward * .8f, Art.World(e.pos, h * .5f) - cam.transform.forward * .8f, .14f, .5f, e.crit ? 2f : 1f); }
                    else if (e.unit == me) { v?.Flash(Art.Hex("ff3a3a")); hud.Pop(top, "-" + Short(e.value), Art.Hex("ff7a6a"), 26); }
                    else if (e.unit == match.core) { crystalFlash = 1; hud.CoreHit(); }
                    break;
                case Ev.Heal: hud.Pop(top, "+" + Short(e.value), Art.Hex("7aff9a"), 24); break;
                case Ev.Spring: hud.Pop(top, "+" + Short(e.value), Art.Hex("7aff9a"), 34); for (int i = 0; i < 8; i++) { var d = V2.FromAngle(i * 45) * 1.2f; Fly("plus", Art.World(e.pos + d, .4f), Art.World(e.pos + d, 2.6f), .7f, .5f, .3f); } break;
                case Ev.Attack: v?.Attack(e.value); break;
                case Ev.Cast:
                    {
                        var p = (Player)e.unit; var s = p.ch.def.skills[e.key]; string id = p.ch.def.id + "_" + CharDef.Keys[e.key]; var fx = EffectLibrary.Find(id); if (fx == null || v == null) break;
                        v.root.transform.SetPositionAndRotation(Art.World(p.pos), Quaternion.LookRotation(new Vector3(e.dir.x, 0, e.dir.y))); v.Cast(fx, s.speed);
                        var at = e.other == match.core ? crystal : e.other != null ? Of(e.other)?.root.transform ?? v.root.transform : v.root.transform;
                        SkillEffectPlayer.Play(id, at, s.speed, s.fxDist, e.value, s.radius, s.attach); break;
                    }
                case Ev.Dive: Fly("bird2", Art.World(e.pos, 5) + new Vector3(-2.5f, 0, -2.5f), Art.World(e.pos, .6f), .25f, 2, 0, true); break;
                case Ev.React: hud.Pop(top + Vector3.up * .5f, e.text, Art.Hex("ff9aff"), 26); Fly("star", Art.World(e.pos, h * .5f) - cam.transform.forward, Art.World(e.pos, h * .5f) - cam.transform.forward, .2f, .8f, 3); break;
                case Ev.Block: hud.Pop(top, "막음", Art.Hex("9ad0ff"), 24); break;
                case Ev.Death: if (e.unit is Enemy) Fly("smoke", Art.World(e.pos, .5f), Art.World(e.pos, 1.2f), .4f, .8f, 1.6f); break;
                case Ev.Boom: for (int i = 0; i < 14; i++) { var d = V2.FromAngle(i * 360f / 14) * (e.key == 1 ? 6 : e.value * .6f); Fly("smoke", Art.World(e.pos + d * .5f, .3f), Art.World(e.pos + d, .9f), .5f, 1.2f, 2); } break;
                case Ev.LevelUp: if (e.unit == me) { hud.Toast("전투 레벨 " + (int)e.value); Fly("rays", Art.World(e.unit.pos, 1.2f), Art.World(e.unit.pos, 1.6f), .7f, 1.5f, 4); } break;
                case Ev.Silver: if (e.unit == me) hud.Pop(Art.World(e.pos, 2.7f), "+" + (int)e.value + " 실버", Art.Hex("e8e2c0"), 20); break;
                case Ev.Bought: if (e.unit == me) { hud.Toast(e.text + " 획득"); Fly("star", Art.World(e.unit.pos, 1.2f), Art.World(e.unit.pos, 1.2f), .3f, 1, 3); } break;
                case Ev.Message: if (e.unit == null || e.unit == me) hud.Toast(e.text); break;
                case Ev.Warp: for (int i = 0; i < 10; i++) { var d = V2.FromAngle(i * 36) * .9f; Fly("spark", Art.World(e.pos + d, .2f), Art.World(e.pos + d * .4f, 3), .6f, .7f); } Fly("rays", Art.World(e.pos, 1.2f), Art.World(e.pos, 1.2f), .5f, 1, 4); break;
            }
        }
        public static string Short(float v) => v >= 1e6f ? (v / 1e6f).ToString("0.0") + "M" : v >= 1e4f ? (v / 1e3f).ToString("0.0") + "K" : Mathf.Max(1, Mathf.Round(v)).ToString("0");

        // ---------- 스킬 범위 미리 보기 ----------
        public void ShowAim(Player p, SkillDef s, V2 aim)
        {
            var d = aim - p.pos; var dir = d.Len > .1f ? d.Norm : p.dir; bool ranged = s.cast == Cast.Point || s.cast == Cast.Target; aimRange.go.SetActive(ranged); aimArea.go.SetActive(true);
            if (ranged) { aimRange.Sector(s.range - .12f, s.range, 180, 64); aimRange.Place(p.pos, new V2(0, 1), .03f); }
            switch (s.cast)
            {
                case Cast.Dir:
                    if (s.name == "방벽 세우기") { aimArea.Rect(s.radius, .5f); aimArea.Place(p.pos + dir * s.range, dir, .035f); }
                    else if (s.name == "뒤로 뛰기" || s.name == "연막 도약") { aimArea.Rect(.5f, s.range); aimArea.Place(p.pos, s.name == "뒤로 뛰기" ? dir * -1 : dir, .035f); }
                    else if (s.radius > 1.5f) { aimArea.Sector(0, s.radius, s.name == "철퇴 휘두르기" ? 95 : s.name == "받아치기" ? 80 : 60); aimArea.Place(p.pos, dir, .035f); }
                    else { aimArea.Rect(s.radius, s.range); aimArea.Place(p.pos, dir, .035f); }
                    break;
                case Cast.Point: aimArea.Sector(0, s.radius, 180); aimArea.Place(p.pos + dir * Mathf.Min(d.Len, s.range), dir, .035f); break;
                case Cast.Target: aimArea.Sector(.7f, .9f, 180); aimArea.Place(aim, dir, .035f); break;
                default: aimArea.Sector(0, Mathf.Max(1.2f, s.radius), 180); aimArea.Place(p.pos, dir, .035f); break;
            }
        }
        public void HideAim() { aimRange.go.SetActive(false); aimArea.go.SetActive(false); }

        public void Destroy() { foreach (var v in views.Values) v.Destroy(); foreach (var g in owned) g.Destroy(); Object.Destroy(root.gameObject); }
    }
}
