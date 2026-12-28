using JMGG.Core;
using UnityEngine;

namespace JMGG
{
    /// <summary>전투 규칙의 유닛 하나를 화면에 보여 준다. 위치와 방향은 규칙에서 읽기만 한다.</summary>
    public class UnitView
    {
        public readonly Unit unit; public readonly GameObject root; public readonly float height;
        readonly Transform body; readonly ClipPlayer clips; readonly Renderer[] renderers; readonly MaterialPropertyBlock block = new MaterialPropertyBlock();
        float flash, lunge, deadFor, walk, castLeft; Color flashColor; SkillEffect jump; float jumpTime, jumpSpeed; bool wasDead;
        public bool Finished => unit.dead && deadFor > (unit is Player ? 999 : .45f);
        /// <summary>죽은 뒤에도 잠깐 쓰러지는 모습을 보여 주기 위해 규칙에서 빠져도 화면이 들고 있는다.</summary>
        public UnitView(Unit u)
        {
            unit = u; root = new GameObject(u is Player p ? p.ch.name : u is Enemy e ? e.name : "신전"); body = new GameObject("Body").transform; body.SetParent(root.transform, false);
            root.transform.position = Art.World(u.pos); root.transform.rotation = Look(u.dir); Art.Shadow(root.transform, u.radius * 1.25f);
            if (u is Player pl)
            {
                height = 2.3f; string id = pl.ch.def.id, path = "JMGG/Characters/" + id + "/" + id; var prefab = Resources.Load<GameObject>(path);
                if (prefab == null) { Debug.LogError("모델이 없습니다: Resources/" + path + ".fbx"); Art.Prim(body, PrimitiveType.Capsule, Vector3.up, Vector3.one, Color.white); }
                else
                {
                    var model = Object.Instantiate(prefab, body, false); model.name = id; var tex = Resources.Load<Texture2D>(path + "_Palette");
                    var mats = new[] { Art.Toon(Color.white, .05f, 0, tex), Art.Toon(Color.white, .7f, 0, tex), Art.Toon(Color.white, 0, .8f, tex) };
                    foreach (var r in model.GetComponentsInChildren<Renderer>())
                    {
                        var m = r.sharedMaterials; for (int i = 0; i < m.Length; i++) m[i] = mats[Mathf.Min(i, 2)]; r.sharedMaterials = m;
                        if (r is SkinnedMeshRenderer s) s.updateWhenOffscreen = true;
                    }
                    clips = new ClipPlayer(model, path);
                }
            }
            else height = MonsterModels.Build(body, u.radius, ((Enemy)u).name);
            renderers = body.GetComponentsInChildren<Renderer>();
        }
        static Quaternion Look(V2 d) => Quaternion.LookRotation(new Vector3(d.x, 0, d.y));

        public void Attack(float speed)
        {
            if (clips != null) { if (castLeft <= 0) clips.Play("Attack", 1.6f * speed, .55f / speed); } else lunge = 1;
        }
        public void Cast(SkillEffect e, float speed)
        {
            if (clips != null && e.anims.Length > 0) { clips.Play(e.anims[0].clip, e.anims[0].speed * speed); castLeft = Mathf.Min(1, e.dur / speed); }
            if (e.move != null && e.move.Length > 1) { jump = e; jumpTime = 0; jumpSpeed = speed; }
        }
        public void Flash(Color c) { flash = 1; flashColor = c; }

        public void Tick(float dt, float alpha, float now)
        {
            var pos = V2.Lerp(unit.prev, unit.pos, alpha); float moved = (Art.World(pos) - root.transform.position).magnitude; bool snap = moved > 8;
            root.transform.position = Art.World(pos); var pl = unit as Player; var en = unit as Enemy; castLeft -= dt;
            root.transform.rotation = snap ? Look(unit.dir) : Quaternion.Slerp(root.transform.rotation, Look(unit.dir), 1 - Mathf.Exp(-16 * dt));
            float speed = dt > 0 && !snap ? moved / dt : 0; bool moving = speed > .6f && (pl == null || now > pl.dashEnd);

            float y = 0;
            if (jump != null) { jumpTime += dt * jumpSpeed; y = Height(jump.move, jumpTime); if (jumpTime > jump.move[jump.move.Length - 1].t) jump = null; }
            if (clips != null)
            {
                if (unit.dead && !wasDead) { clips.Play("Death", 1.2f); jump = null; }
                if (!unit.dead && wasDead) clips.Reset();
                clips.Tick(dt, moving && !unit.dead, Mathf.Clamp(speed / 4.5f, .7f, 1.7f)); body.localPosition = Vector3.up * y;
            }
            else
            {
                // 몬스터는 뛰는 동작과 찌르는 동작을 몸 전체의 움직임으로 대신한다
                walk += moving ? dt * 9 : 0; lunge = Mathf.MoveTowards(lunge, 0, dt * 3.2f); float hop = moving ? Mathf.Abs(Mathf.Sin(walk)) * .22f : 0, big = en.boss != null ? 1.6f : 1;
                bool stunned = en.Get(Buff.Stun, now) > 0, charging = en.casting != null; float push = Mathf.Sin((1 - lunge) * Mathf.PI) * (lunge > 0 ? .55f : 0) * big;
                float swell = charging ? 1 + .08f * Mathf.Sin(now * 22) : 1; if (unit.dead) deadFor += dt; float sink = unit.dead ? Mathf.Clamp01(deadFor / .45f) : 0;
                body.localPosition = new Vector3(stunned ? Mathf.Sin(now * 50) * .05f : 0, hop, push); body.localScale = new Vector3(1 + sink * .5f, 1 - sink * .95f, 1 + sink * .5f) * swell; body.localRotation = Quaternion.Euler(moving ? Mathf.Sin(walk) * 5 : 0, 0, moving ? Mathf.Cos(walk) * 6 : 0);
            }
            wasDead = unit.dead;

            flash = Mathf.MoveTowards(flash, 0, dt * 7); var c = flashColor; c.a = flash * .75f;
            if (flash <= 0 && en != null) { if (en.Get(Buff.Slow, now) > 0) { c = Art.Hex("6ab8ff", .35f); } else if (en.Get(Buff.Weak, now) > 0) { c = Art.Hex("b060ff", .35f); } }
            block.SetColor("_Flash", c); foreach (var r in renderers) r.SetPropertyBlock(block);
        }
        static float Height(MoveKey[] m, float t)
        {
            int i = 0; while (i < m.Length - 2 && t > m[i + 1].t) i++;
            float f = Mathf.InverseLerp(m[i].t, m[i + 1].t, t); return Mathf.Lerp(m[i].y, m[i + 1].y, m[i + 1].y > m[i].y ? 1 - (1 - f) * (1 - f) : f * f);
        }
        public void Destroy() { clips?.Destroy(); Object.Destroy(root); }
    }

    /// <summary>몬스터 임시 모형. 도형만으로 종류를 알아볼 수 있게 만든다. 진짜 모델이 오면 이 자리를 바꾼다.</summary>
    public static class MonsterModels
    {
        static readonly Color mud = Art.Hex("8a5a3a"), mudDark = Art.Hex("5e3b26"), eye = Art.Hex("fff2b0"), stone = Art.Hex("8b92a0"), bone = Art.Hex("efe2c6");

        /// <summary>모형을 만들고 키를 돌려준다.</summary>
        public static float Build(Transform b, float r, string name)
        {
            switch (name)
            {
                case "진흙 졸개":
                    S(b, 0, .5f, 0, 1.0f, .95f, 1.0f, mud); S(b, 0, 1.0f, .08f, .62f, .55f, .6f, mud); Eyes(b, 1.06f, .34f, .13f, .13f); S(b, -.5f, .55f, .2f, .3f, .3f, .3f, mudDark); S(b, .5f, .55f, .2f, .3f, .3f, .3f, mudDark); return 1.6f;
                case "돌등 짐승":
                    S(b, 0, .65f, 0, 1.5f, 1.1f, 1.9f, Art.Hex("6b6257")); S(b, 0, .7f, 1.0f, .75f, .65f, .7f, Art.Hex("7d7264")); Eyes(b, .82f, 1.3f, .17f, .12f);
                    for (int i = 0; i < 5; i++) Art.Prim(b, PrimitiveType.Cube, new Vector3((i % 2 - .5f) * .6f, 1.2f, -.7f + i * .32f), new Vector3(.5f, .5f, .42f), stone, new Vector3(20 * i, 35 * i, 15)); Legs(b, .5f, .6f, .3f, mudDark); return 2;
                case "등불 사수":
                    Art.Prim(b, PrimitiveType.Capsule, new Vector3(0, .8f, 0), new Vector3(.6f, .7f, .6f), Art.Hex("4a4468")); S(b, 0, 1.6f, 0, .5f, .5f, .5f, Art.Hex("2e2a44")); Art.Prim(b, PrimitiveType.Sphere, new Vector3(.45f, 1.1f, .35f), Vector3.one * .32f, Art.Hex("ffb84a"), default, 0, 1); Eyes(b, 1.62f, .22f, .1f, .09f); return 2;
                case "뿔 돌격수":
                    S(b, 0, .75f, 0, .9f, .85f, 1.4f, Art.Hex("7a2f34")); S(b, 0, 1.0f, .7f, .6f, .6f, .6f, Art.Hex("8f3a3e")); Horn(b, -.22f, 1.25f, 1.0f); Horn(b, .22f, 1.25f, 1.0f); Eyes(b, 1.05f, .97f, .14f, .1f); Legs(b, .32f, .45f, .22f, mudDark); return 1.8f;
                case "북잡이 정예":
                    Art.Prim(b, PrimitiveType.Capsule, new Vector3(0, 1.1f, 0), new Vector3(1, 1.1f, 1), Art.Hex("5a4a7a")); Art.Prim(b, PrimitiveType.Cylinder, new Vector3(0, 1, .7f), new Vector3(.9f, .25f, .9f), Art.Hex("c0503a"), new Vector3(90, 0, 0)); S(b, 0, 2.3f, 0, .7f, .7f, .7f, Art.Hex("43365f")); Eyes(b, 2.35f, .32f, .15f, .12f); return 2.9f;
                case "풀숲 뿔토끼":
                    S(b, 0, .35f, 0, .6f, .6f, .8f, Art.Hex("8fbf5a")); S(b, 0, .65f, .35f, .45f, .42f, .42f, Art.Hex("a5d06c")); Art.Prim(b, PrimitiveType.Capsule, new Vector3(-.13f, 1.0f, .28f), new Vector3(.1f, .22f, .1f), Art.Hex("a5d06c"), new Vector3(-12, 0, 8)); Art.Prim(b, PrimitiveType.Capsule, new Vector3(.13f, 1.0f, .28f), new Vector3(.1f, .22f, .1f), Art.Hex("a5d06c"), new Vector3(-12, 0, -8)); Horn(b, 0, .88f, .52f); Dark(b, .7f, .54f, .12f); return 1.4f;
                case "이끼 멧돼지":
                    S(b, 0, .6f, 0, .95f, .9f, 1.4f, Art.Hex("7a5c40")); S(b, 0, .95f, -.1f, .75f, .4f, 1.0f, Art.Hex("5f8a45")); S(b, 0, .55f, .72f, .55f, .5f, .5f, Art.Hex("8d6c4c")); Horn(b, -.25f, .5f, .95f); Horn(b, .25f, .5f, .95f); Dark(b, .72f, .92f, .15f); Legs(b, .3f, .42f, .22f, mudDark); return 1.6f;
                case "가시 두더지":
                    S(b, 0, .5f, 0, 1.0f, .85f, 1.2f, Art.Hex("6a5344")); S(b, 0, .42f, .62f, .5f, .42f, .5f, Art.Hex("8a6d58")); S(b, 0, .42f, .9f, .16f, .14f, .14f, Art.Hex("e58a8a")); Dark(b, .55f, .8f, .13f);
                    for (int i = 0; i < 9; i++) Art.Prim(b, PrimitiveType.Capsule, new Vector3((i % 3 - 1) * .28f, .95f - Mathf.Abs(i % 3 - 1) * .12f, .2f - i / 3 * .32f), new Vector3(.1f, .26f, .1f), bone, new Vector3(-35, 0, (1 - i % 3) * 25)); foreach (int k in new[] { -1, 1 }) S(b, k * .5f, .2f, .45f, .3f, .16f, .4f, bone); return 1.4f;
                case "독버섯 병정":
                    Art.Prim(b, PrimitiveType.Capsule, new Vector3(0, .6f, 0), new Vector3(.55f, .55f, .55f), Art.Hex("e6dcc4")); S(b, 0, 1.25f, 0, 1.45f, .8f, 1.45f, Art.Hex("9a4fb0")); Dark(b, .8f, .27f, .11f);
                    for (int i = 0; i < 6; i++) { float a = i * 60 * Mathf.Deg2Rad; S(b, Mathf.Sin(a) * .5f, 1.45f, Mathf.Cos(a) * .5f, .24f, .16f, .24f, Art.Hex("e8f29a")); } Art.Prim(b, PrimitiveType.Capsule, new Vector3(.45f, .75f, .25f), new Vector3(.08f, .6f, .08f), Art.Hex("6b4a34"), new Vector3(15, 0, 0)); return 1.9f;
                case "늪 두꺼비":
                    S(b, 0, .5f, 0, 1.4f, .95f, 1.4f, Art.Hex("4f7a5a")); S(b, 0, .38f, .35f, 1.15f, .55f, .95f, Art.Hex("b9c98a")); foreach (int k in new[] { -1, 1 }) { S(b, k * .38f, .98f, .38f, .36f, .36f, .36f, Art.Hex("5f8f68")); Art.Prim(b, PrimitiveType.Sphere, new Vector3(k * .4f, 1.0f, .52f), Vector3.one * .2f, Art.Hex("ffd84a"), default, 0, .6f); S(b, k * .65f, .25f, .1f, .4f, .4f, .7f, Art.Hex("44694e")); }
                    for (int i = 0; i < 5; i++) S(b, Mathf.Sin(i * 2.1f) * .4f, .92f, -.1f - .12f * i, .2f, .14f, .2f, Art.Hex("6fa04a")); return 1.6f;
                case "서리 늑대":
                    S(b, 0, .8f, -.05f, .65f, .7f, 1.4f, Art.Hex("c5d6e6")); S(b, 0, .95f, .4f, .8f, .8f, .7f, Art.Hex("e9f2fa")); S(b, 0, 1.2f, .85f, .5f, .48f, .5f, Art.Hex("c5d6e6")); S(b, 0, 1.1f, 1.15f, .25f, .22f, .4f, Art.Hex("e9f2fa")); foreach (int k in new[] { -1, 1 }) { Art.Prim(b, PrimitiveType.Capsule, new Vector3(k * .16f, 1.52f, .8f), new Vector3(.12f, .16f, .1f), Art.Hex("8fa6bd")); Art.Prim(b, PrimitiveType.Sphere, new Vector3(k * .13f, 1.27f, 1.06f), Vector3.one * .1f, Art.Hex("5ad8ff"), default, 0, 1); }
                    Art.Prim(b, PrimitiveType.Capsule, new Vector3(0, .95f, -.95f), new Vector3(.24f, .42f, .24f), Art.Hex("e9f2fa"), new Vector3(-60, 0, 0)); foreach (int x in new[] { -1, 1 }) foreach (int z in new[] { -1, 1 }) Art.Prim(b, PrimitiveType.Capsule, new Vector3(x * .22f, .32f, z * .42f), new Vector3(.17f, .32f, .17f), Art.Hex("8fa6bd")); return 1.9f;
                case "용암 도마뱀":
                    S(b, 0, .5f, 0, 1.0f, .7f, 1.7f, Art.Hex("3a2a2c")); S(b, 0, .6f, 1.0f, .7f, .5f, .75f, Art.Hex("4a3234")); S(b, 0, .4f, -1.05f, .45f, .35f, .9f, Art.Hex("3a2a2c")); S(b, 0, .35f, -1.6f, .25f, .2f, .6f, Art.Hex("4a3234")); Legs(b, .55f, .55f, .28f, Art.Hex("4a3234"));
                    for (int i = 0; i < 5; i++) Art.Prim(b, PrimitiveType.Sphere, new Vector3((i % 2 - .5f) * .3f, .83f, .55f - i * .32f), new Vector3(.3f, .14f, .24f), Art.Hex("ff6a2a"), default, 0, 1); foreach (int k in new[] { -1, 1 }) Art.Prim(b, PrimitiveType.Sphere, new Vector3(k * .22f, .78f, 1.22f), Vector3.one * .13f, Art.Hex("ffd84a"), default, 0, 1); return 1.5f;
                case "황금 딱정벌레":
                    Art.Prim(b, PrimitiveType.Sphere, new Vector3(0, .5f, 0), new Vector3(1.2f, .85f, 1.5f), Art.Hex("ffc93a"), default, .8f, .15f); S(b, 0, .4f, .75f, .5f, .4f, .4f, Art.Hex("5b4312")); Horn(b, 0, .65f, .95f); Legs(b, .5f, .5f, .14f, Art.Hex("5b4312")); return 1.4f;
                case "진흙 거인":
                    S(b, 0, 1.9f, 0, 3.4f, 3.2f, 2.8f, mud); S(b, 0, 3.7f, .35f, 1.7f, 1.5f, 1.5f, Art.Hex("9a6844")); Eyes(b, 3.85f, 1.05f, .36f, .3f); S(b, -2.0f, 1.7f, .5f, 1.4f, 1.9f, 1.4f, mudDark); S(b, 2.0f, 1.7f, .5f, 1.4f, 1.9f, 1.4f, mudDark); S(b, -.9f, .5f, 0, 1.3f, 1.1f, 1.4f, mudDark); S(b, .9f, .5f, 0, 1.3f, 1.1f, 1.4f, mudDark);
                    for (int i = 0; i < 6; i++) S(b, Mathf.Sin(i * 2.4f) * 1.3f, 2.6f + .25f * (i % 3), -.6f - .3f * (i % 2), .55f, .5f, .55f, Art.Hex("6f8a45")); return 5;
                default: S(b, 0, r, 0, r * 2, r * 2, r * 2, mud); return r * 2.4f;
            }
        }
        static void S(Transform b, float x, float y, float z, float sx, float sy, float sz, Color c) => Art.Prim(b, PrimitiveType.Sphere, new Vector3(x, y, z), new Vector3(sx, sy, sz), c);
        static void Eyes(Transform b, float y, float z, float x, float s) { foreach (int k in new[] { -1, 1 }) Art.Prim(b, PrimitiveType.Sphere, new Vector3(k * x, y, z), Vector3.one * s, eye, default, 0, 1); }
        static void Dark(Transform b, float y, float z, float x) { foreach (int k in new[] { -1, 1 }) Art.Prim(b, PrimitiveType.Sphere, new Vector3(k * x, y, z), Vector3.one * .09f, Color.black); }
        static void Horn(Transform b, float x, float y, float z) => Art.Prim(b, PrimitiveType.Capsule, new Vector3(x, y, z), new Vector3(.12f, .24f, .12f), bone, new Vector3(50, 0, x * 60));
        static void Legs(Transform b, float x, float z, float s, Color c) { foreach (int i in new[] { -1, 1 }) foreach (int j in new[] { -1, 1 }) Art.Prim(b, PrimitiveType.Sphere, new Vector3(i * x, .18f, j * z), new Vector3(s, .4f, s), c); }
    }
}
