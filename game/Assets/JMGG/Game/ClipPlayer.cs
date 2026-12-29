using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;

namespace JMGG
{
    /// <summary>FBX에 든 동작을 이름으로 재생한다. Idle과 Run은 되풀이하고, 나머지는 한 번 재생한 뒤 돌아온다. 컨트롤러를 따로 만들지 않아도 된다.</summary>
    public class ClipPlayer
    {
        PlayableGraph graph; AnimationMixerPlayable mixer;
        readonly List<AnimationClip> clips = new List<AnimationClip>(); readonly List<AnimationClipPlayable> plays = new List<AnimationClipPlayable>();
        int current = -1, idle = -1, run = -1; float oneShotLeft; bool running, frozen;

        public ClipPlayer(GameObject model, string path)
        {
            var animator = model.GetComponent<Animator>(); if (animator == null) animator = model.AddComponent<Animator>(); animator.applyRootMotion = false; animator.cullingMode = AnimatorCullingMode.AlwaysAnimate;
            foreach (var c in Resources.LoadAll<AnimationClip>(path)) if (!c.name.StartsWith("__preview")) clips.Add(c);
            graph = PlayableGraph.Create("JMGG " + model.name); graph.SetTimeUpdateMode(DirectorUpdateMode.GameTime);
            mixer = AnimationMixerPlayable.Create(graph, clips.Count); AnimationPlayableOutput.Create(graph, "Body", animator).SetSourcePlayable(mixer);
            for (int i = 0; i < clips.Count; i++) { var p = AnimationClipPlayable.Create(graph, clips[i]); plays.Add(p); graph.Connect(p, 0, mixer, i); mixer.SetInputWeight(i, 0); }
            idle = Find("Idle"); run = Find("Run"); if (clips.Count > 0) { current = idle >= 0 ? idle : 0; mixer.SetInputWeight(current, 1); } graph.Play();
            model.AddComponent<ClipGraphCleaner>().player = this;
        }
        int Find(string n) => clips.FindIndex(c => c.name == n);

        public void Play(string clip, float speed = 1, float maxSeconds = 0)
        {
            int i = Find(clip); if (i < 0) return; frozen = clip == "Death";
            if (maxSeconds > 0) speed = Mathf.Max(speed, clips[i].length / maxSeconds);
            current = i; plays[i].SetTime(0); plays[i].SetTime(0); plays[i].SetSpeed(speed); oneShotLeft = clip == "Idle" || clip == "Run" ? 0 : clips[i].length / speed;
        }
        public void Reset() { frozen = false; oneShotLeft = 0; current = idle; }

        public void Tick(float dt, bool moving, float runSpeed)
        {
            if (clips.Count == 0) return;
            if (frozen) { int d = current; if (plays[d].GetTime() > clips[d].length - .03f) { plays[d].SetTime(clips[d].length - .03f); plays[d].SetSpeed(0); } }
            else
            {
                oneShotLeft -= dt; if (oneShotLeft <= .08f || moving && !running) { int want = moving ? run : idle; if (want >= 0 && (oneShotLeft <= .08f || moving)) { current = want; oneShotLeft = 0; } }
                if (moving && run >= 0) plays[run].SetSpeed(runSpeed);
            }
            running = moving;
            for (int i = 0; i < clips.Count; i++) mixer.SetInputWeight(i, Mathf.MoveTowards(mixer.GetInputWeight(i), i == current ? 1 : 0, dt * 10));
        }
        public void Destroy() { if (graph.IsValid()) graph.Destroy(); }
    }

    /// <summary>모델이 사라지거나 실행을 멈출 때 재생 그래프를 같이 지운다.</summary>
    public class ClipGraphCleaner : MonoBehaviour
    {
        public ClipPlayer player;
        void OnDestroy() { player?.Destroy(); }
    }
}
