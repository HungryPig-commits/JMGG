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

## 나중에 진짜 모델로 바꾸기
`JMGG-Placeholder-Unity.zip`의 캐릭터는 직업군 색(딜러 빨강, 탱커 파랑, 서포터 초록)만 입힌 임시 모델입니다.
1. 새 FBX를 `Characters/캐릭터/캐릭터.fbx`에 같은 이름으로 덮어씁니다. 색 텍스처는 `캐릭터_Palette.png` 자리에 넣습니다.
2. 동작 이름은 Idle, Run, Attack, Skill, Ultimate, Death로 맞춥니다.
3. 메뉴에서 **JMGG > 캐릭터 프리팹 만들기**를 다시 누릅니다.
재질이 여러 장의 텍스처를 쓰는 모델이면 만들어진 재질(`_Main.mat` 등)에 직접 연결해 주세요. 스킬 이펙트는 모델과 따로 움직이므로 그대로 쓸 수 있습니다.
