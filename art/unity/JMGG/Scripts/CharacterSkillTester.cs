using UnityEngine;

namespace JMGG
{
    /// <summary>시험용. QWERT로 동작과 이펙트를 함께 재생한다. 실제 게임의 스킬 판정과 입력은 따로 만든다.</summary>
    [RequireComponent(typeof(Animator))]
    public class CharacterSkillTester : MonoBehaviour
    {
        public string characterId = "Falconer";
        [Tooltip("돌진과 도약처럼 이펙트에 적힌 이동을 따라 움직인다")] public bool applyMove = true;

        Animator animator; SkillEffectPlayer playing; int nextStep; Vector3 origin; Quaternion facing; Transform hidden;

        void Awake() { animator = GetComponent<Animator>(); }

        void Update()
        {
            foreach (char k in "QWERT") if (Input.GetKeyDown((KeyCode)char.ToLowerInvariant(k))) Cast(k.ToString());
            if (playing == null) { if (hidden != null) { hidden.localScale = Vector3.one; hidden = null; } return; }
            var e = playing.Effect; float t = playing.Elapsed;
            while (nextStep < e.anims.Length && t >= e.anims[nextStep].t) { var s = e.anims[nextStep++]; animator.speed = s.speed; animator.CrossFadeInFixedTime(s.clip, .1f, 0, 0); }
            if (applyMove && e.move != null && e.move.Length > 1) transform.position = origin + facing * MoveAt(e.move, t);
            if (t > e.dur) { animator.speed = 1; playing = null; }
        }

        void LateUpdate()
        {
            if (playing == null || hidden == null) return;
            var e = playing.Effect; hidden.localScale = playing.Elapsed > e.hideFrom && playing.Elapsed < e.hideTo ? Vector3.one * .001f : Vector3.one;
        }

        public void Cast(string key)
        {
            if (playing != null) Destroy(playing.gameObject);
            origin = transform.position; facing = Quaternion.Euler(0, transform.eulerAngles.y, 0); nextStep = 0;
            playing = SkillEffectPlayer.Play(characterId + "_" + key, transform);
            if (playing != null && !string.IsNullOrEmpty(playing.Effect.hideBone)) hidden = FindDeep(transform, playing.Effect.hideBone);
        }

        static Vector3 MoveAt(MoveKey[] m, float t)
        {
            int i = 0; while (i < m.Length - 2 && t > m[i + 1].t) i++;
            float f = Mathf.InverseLerp(m[i].t, m[i + 1].t, t), h = m[i + 1].y > m[i].y ? 1 - (1 - f) * (1 - f) : f * f;
            return new Vector3(0, Mathf.Lerp(m[i].y, m[i + 1].y, h), Mathf.Lerp(m[i].z, m[i + 1].z, f));
        }
        static Transform FindDeep(Transform t, string n)
        {
            if (t.name == n) return t;
            foreach (Transform c in t) { var r = FindDeep(c, n); if (r != null) return r; }
            return null;
        }
    }
}
