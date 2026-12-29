using UnityEditor;
using UnityEngine;

namespace JMGG.EditorTools
{
    /// <summary>유니티 위쪽 메뉴의 "JMGG". 실행 중에 캐릭터 선택을 건너뛰거나 화면을 그림으로 남길 때 쓴다.</summary>
    static class JmggTestMenu
    {
        static void Send(string message, object value = null)
        {
            Application.runInBackground = true; var go = GameObject.Find("JMGG");
            if (Application.isPlaying && go != null) go.SendMessage(message, value); else Debug.Log("먼저 재생 버튼을 누르세요");
        }
        [MenuItem("JMGG/바로 시작")] static void Begin() => Send("StartMatch");
        [MenuItem("JMGG/다음 사냥 스테이지")] static void NextHunt() => Send("TestNextHunt");
        [MenuItem("JMGG/첫 자리 공격")] static void Attack() => Send("TestAttack");
        [MenuItem("JMGG/다음 마리 수")] static void NextCount() => Send("TestNextCount");
        [MenuItem("JMGG/포탈로 가기")] static void Portal() => Send("TestPortal");
        [MenuItem("JMGG/5초 뒤 시작")] static void Ready() => Send("TestReady");
        [MenuItem("JMGG/단계 넘기기")] static void Skip() => Send("TestSkip");
        [MenuItem("JMGG/첫 보스 앞으로")] static void Boss() => Send("TestBoss");
        [MenuItem("JMGG/체력 30%로")] static void Hurt() => Send("TestHurt");
        [MenuItem("JMGG/회복 샘으로 가기")] static void Spring() => Send("TestSpring");
        [MenuItem("JMGG/게임 화면 크게, 작게")]
        static void Big() { foreach (var w in Resources.FindObjectsOfTypeAll<EditorWindow>()) if (w.GetType().Name == "GameView") { w.maximized = !w.maximized; break; } }
        [MenuItem("JMGG/화면 저장 (Logs 폴더)")] static void Shot() { if (Application.isPlaying) ScreenCapture.CaptureScreenshot("Logs/jmgg-shot.png", 2); }
    }
}
