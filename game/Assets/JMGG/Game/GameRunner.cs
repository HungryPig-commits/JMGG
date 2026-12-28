using JMGG.Core;
using UnityEngine;
using UnityEngine.EventSystems;

namespace JMGG
{
    /// <summary>게임을 시작하고, 마우스와 키보드를 명령으로 바꾸고, 전투 규칙을 일정한 간격으로 돌린다. 어느 장면에서 재생해도 스스로 시작한다.</summary>
    public class GameRunner : MonoBehaviour
    {
        static readonly KeyCode[] SkillKeys = { KeyCode.Q, KeyCode.W, KeyCode.E, KeyCode.R, KeyCode.T };
        Spec spec; Match match; Player me; Hud hud; WorldView view; Menu menu; Camera cam;
        float pending, zoom = 30, fight, moveRepeat; int aiming = -1; Vector3 look; bool paused, ended; float beforePause = 1;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot() { new GameObject("JMGG").AddComponent<GameRunner>(); }

        void Awake()
        {
            Application.runInBackground = true; Time.timeScale = 1; foreach (var c in Camera.allCameras) c.gameObject.SetActive(false); foreach (var a in Resources.FindObjectsOfTypeAll<AudioListener>()) if (a.gameObject.scene.IsValid()) a.enabled = false;
            var go = new GameObject("Camera") { tag = "MainCamera" }; cam = go.AddComponent<Camera>(); go.AddComponent<AudioListener>(); cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = Art.Hex("1a2130"); cam.fieldOfView = 42; cam.nearClipPlane = 1; cam.farClipPlane = 200;
            var table = Resources.Load<TextAsset>("JMGG/spec"); if (table == null) { Debug.LogError("능력치 표가 없습니다: Resources/JMGG/spec.json"); enabled = false; return; }
            spec = new Spec(table.text); ToSelect();
        }

        void Close() { menu?.Destroy(); menu = null; hud?.Destroy(); hud = null; view?.Destroy(); view = null; match = null; me = null; aiming = -1; paused = ended = false; Time.timeScale = 1; SkillEffectPlayer.Clear(); }
        void ToSelect() { Close(); menu = Menu.Select(spec, StartMatch); }
        void StartMatch()
        {
            Close(); match = new Match(spec, Menu.Difficulty, new[] { Menu.Character }, System.Environment.TickCount); me = match.players[0]; hud = new Hud(match, me, cam); view = new WorldView(match, hud); look = Art.World(me.pos); pending = 0; hud.Toast("오른쪽 클릭으로 움직이고, 왼쪽에서 사냥 스테이지를 골라 보세요");
        }
        // 유니티 위쪽 메뉴 "JMGG"에서 부르는 시험용 동작
        void TestNextHunt() { if (match != null) match.ChooseHunt(me, me.huntStage % match.spec.hunt.Count + 1); }
        void TestHurt() { if (match != null) me.hp = me.maxHp * .3f; }
        void TestAttack() { if (match != null) match.Move(me, match.CampPos(me), true); }
        void TestNextCount() { if (match != null) match.ChooseHuntCount(me, me.huntCount % match.spec.huntMax + 1); }
        void TestPortal() { if (match != null) match.Move(me, me.away ? match.ReturnPos : match.PortalPos(me)); }
        void TestSkip() { if (match != null) match.CheatSkipPhase(); }
        void TestReady() { if (match != null) match.Ready(me); }
        void TestBoss() { if (match != null) match.CheatStage(Rules.LastStage); }
        void TestSpring() { if (match != null) match.Move(me, match.SpringPos(me)); }
        void Pause(bool on)
        {
            if (paused == on) return; paused = on; menu?.Destroy(); menu = null; if (on) { beforePause = Time.timeScale; Time.timeScale = 0; menu = Menu.Pause(() => Pause(false), ToSelect); } else Time.timeScale = beforePause;
        }

        void Update()
        {
            if (match == null) return;
            if (Input.GetKeyDown(KeyCode.Escape) && !ended) Pause(!paused);
            if (!paused && !ended) Commands();
            if (match == null) return;

            // 화면이 끊겨도 한 번에 너무 많이 돌리지 않는다
            pending += Mathf.Min(Time.deltaTime, .1f); while (pending >= Match.Step) { match.Tick(); pending -= Match.Step; }
            float alpha = pending / Match.Step; view.Tick(Time.deltaTime, alpha, cam, me); MoveCamera(alpha); hud.Tick(Time.deltaTime, alpha, view);
            if (!ended && (match.phase == Phase.Victory || match.phase == Phase.Defeat)) { ended = true; view.HideAim(); menu = Menu.Result(match, me, StartMatch, ToSelect); }
        }

        void MoveCamera(float alpha)
        {
            var at = Art.World(V2.Lerp(me.prev, me.pos, alpha)); look = (look - at).magnitude > 12 ? at : Vector3.Lerp(look, at, 1 - Mathf.Exp(-10 * Time.deltaTime));
            if (!paused) zoom = Mathf.Clamp(zoom - Input.mouseScrollDelta.y * 2f, 14, 44); var rot = Quaternion.Euler(56, 0, 0); var shake = SkillEffectPlayer.Shake * Time.timeScale;
            // 전투 때는 뒤로 물러나 위에서 내려오는 적과 보스가 안내판에 가리지 않게 한다
            fight = Mathf.MoveTowards(fight, me.away ? 1 : 0, Time.deltaTime * 1.5f);
            cam.transform.SetPositionAndRotation(look + Vector3.up + Vector3.forward * (4 * fight) - rot * Vector3.forward * (zoom + 6 * fight) + new Vector3(Random.Range(-shake, shake), Random.Range(-shake, shake), 0), rot);
        }

        bool MouseGround(out V2 at)
        {
            var ray = cam.ScreenPointToRay(Input.mousePosition); at = default; if (ray.direction.y > -.01f) return false; at = Art.Flat(ray.origin + ray.direction * (-ray.origin.y / ray.direction.y)); return true;
        }
        /// <summary>마우스 아래의 적. 몸의 가운데 높이로 화면에서 비교해, 키 큰 적도 몸을 눌러 고를 수 있다.</summary>
        Enemy UnderMouse()
        {
            Enemy best = null; float d = 1; foreach (var e in match.enemies)
            {
                if (e.dead) continue; var v = view.Of(e); float h = v?.height ?? 1.5f; var mid = cam.WorldToScreenPoint(Art.World(e.pos, h * .5f)); float r = Mathf.Abs(cam.WorldToScreenPoint(Art.World(e.pos, h)).y - mid.y) + 10, k = ((Vector2)mid - (Vector2)Input.mousePosition).magnitude / r; if (k < d) { d = k; best = e; }
            }
            return best;
        }

        void Commands()
        {
            if (Input.GetKeyDown(KeyCode.S)) match.Stop(me); if (Input.GetKeyDown(KeyCode.B)) { if (!me.away) hud.ShopOpen = !hud.ShopOpen; else hud.Toast("상점은 본인 구역에서만 열립니다"); }
            if (Input.GetKeyDown(KeyCode.Space)) match.Ready(me); if (Input.GetKeyDown(KeyCode.F1)) hud.ToggleCheat();
            for (int i = 0; i < match.spec.hunt.Count && i < 9; i++) if (Input.GetKeyDown(KeyCode.Alpha1 + i)) { if (!me.away) match.ChooseHunt(me, i + 1); else hud.Toast("사냥 스테이지는 본인 구역에서 고릅니다"); }
            if (!MouseGround(out var at)) return; bool overUi = EventSystem.current != null && EventSystem.current.IsPointerOverGameObject();
            if (Input.GetMouseButtonDown(1) && !overUi) { aiming = -1; view.HideAim(); var e = UnderMouse(); if (e != null) match.Attack(me, e); else match.Move(me, at); moveRepeat = .15f; }
            else if (Input.GetMouseButton(1) && !overUi && me.focus == null && (moveRepeat -= Time.deltaTime) <= 0) { match.Move(me, at); moveRepeat = .1f; }
            if (Input.GetKeyDown(KeyCode.A)) match.Move(me, at, true);

            for (int i = 0; i < 5; i++)
                if (Input.GetKeyDown(SkillKeys[i])) { if (me.unlocked[i]) aiming = i; else hud.Toast(!me.away ? "아래 스킬 칸을 눌러 배우세요. 실버 " + match.SkillPrice(i) : "아직 배우지 않은 스킬입니다"); }
            if (aiming < 0) return; view.ShowAim(me, me.ch.def.skills[aiming], at);
            if (Input.GetKey(SkillKeys[aiming])) return;
            if (me.cd[aiming] > 0) hud.Toast("아직 쓸 수 없습니다. " + me.cd[aiming].ToString("0.0") + "초"); else match.UseSkill(me, aiming, at);
            aiming = -1; view.HideAim();
        }
    }
}
