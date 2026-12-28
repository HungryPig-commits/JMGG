using System;
using UnityEngine;

namespace JMGG
{
    /// <summary>스킬 이펙트 값. Resources/JMGG/effects.json 에서 읽는다. 좌표는 시전자 발밑 기준, x 오른쪽, y 위, z 앞.</summary>
    [Serializable] public class EffectLibrary
    {
        public SkillEffect[] effects;
        static EffectLibrary cached;

        public static SkillEffect Find(string id)
        {
            if (cached == null)
            {
                var json = Resources.Load<TextAsset>("JMGG/effects");
                if (json == null) { Debug.LogError("Resources/JMGG/effects.json 을 찾을 수 없습니다."); return null; }
                cached = JsonUtility.FromJson<EffectLibrary>(json.text);
            }
            foreach (var e in cached.effects) if (e.id == id) return e;
            Debug.LogWarning("없는 이펙트입니다: " + id);
            return null;
        }
    }

    [Serializable] public class SkillEffect
    {
        public string id, ko, hideBone;
        public float dur, hideFrom, hideTo;
        public AnimStep[] anims;
        public MoveKey[] move;
        public FxPart[] fx;
    }

    [Serializable] public class AnimStep { public float t; public string clip; public float speed; }
    [Serializable] public class MoveKey { public float t, z, y; }

    [Serializable] public class FxPart
    {
        public string k, tex, f, ease, mt, shape, dir;
        public string[] frames;
        public float t, life, a, fi, fo, asp, rot, spin, rise, wob, arc, grow;
        public Vector3 at, to, d;
        public bool add, follow, half, stretch, hasTo, hasDir, hasOrbit;
        public Vector2 s, v, lifeRange, r2;
        public Color c, c1;
        public float orbitR, orbitSpeed, orbitPhase;
        public int n;
        public float dur, r, g, drag, up, sprd, w, a0, a1, tilt, tail;
    }
}
