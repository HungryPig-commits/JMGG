# JMGG 기본 캐릭터 6종 (유니티용)

## 넣는 방법
1. 압축을 풀어 안의 `Assets/JMGG` 폴더를 유니티 프로젝트의 `Assets` 안에 넣습니다.
2. 위쪽 메뉴에서 **JMGG > 캐릭터 프리팹 만들기**를 누릅니다. `Assets/JMGG/Prefabs`에 프리팹 6개가 생깁니다.
3. 프리팹 하나를 바닥이 있는 장면에 놓고 재생한 뒤 Q, W, E, R, T를 누릅니다.

카메라에는 `MainCamera` 태그가 있어야 합니다. 입력 시험은 예전 입력 방식(Input Manager)을 씁니다. Player Settings의 Active Input Handling이 새 방식만 쓰도록 되어 있으면 Both로 바꿔 주세요.

## 들어 있는 것
- `Characters`: 모델(FBX), 색 텍스처. 동작은 Idle, Run, Attack, Skill, Ultimate, Death
- `Icons`: 스킬 아이콘 36개. 이름은 `캐릭터_키`이고 P는 고유 능력
- `Resources/JMGG`: 이펙트 값(`effects.json`)과 텍스처
- `Scripts`: `SkillEffectPlayer.Play("Falconer_Q", transform)`으로 이펙트 재생

이펙트는 보이는 것만 담당합니다. 피해, 대기시간, 군중제어 판정은 들어 있지 않습니다.
