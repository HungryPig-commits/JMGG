# JMGG 시제품 (유니티 6.7)

싱글로 1~4스테이지를 해 보는 시제품입니다. 본인 구역에서 사냥 스테이지와 마리 수를 골라 사냥해 장비와 스킬을 사고, 포탈을 타고 신전으로 가서 웨이브를 막고, 첫 보스 진흙 거인을 잡습니다.

## 실행
1. Unity Hub에서 **Add > Add project from disk**를 누르고 이 `game` 폴더를 고릅니다.
2. 처음 열 때는 모델과 그림을 가져오느라 몇 분 걸립니다.
3. 위쪽 가운데의 재생 버튼을 누릅니다. 어느 장면에서 눌러도 시작합니다.

## 조작
오른쪽 클릭 이동과 공격, QWERT 스킬(누르고 있으면 범위 표시), A 공격하며 이동, S 멈춤, B 상점, 숫자 1~8 사냥 스테이지, 포탈은 걸어 들어가면 이동, Space 5초 뒤 시작, Esc 일시정지, 휠 확대, F1 시험 도구.

## 폴더
- `Assets/JMGG/Core`: 전투 규칙. 유니티를 쓰지 않으며, 피해와 보상은 모두 여기서 판정합니다.
- `Assets/JMGG/Game`: 화면과 입력. 규칙이 알린 일을 그리기만 합니다.
- `Assets/JMGG/Resources/JMGG/spec.json`: 능력치 표. 사냥 스테이지마다 체력, 공격력, 실버가 `hunt`에 적혀 있습니다. 원본은 프로젝트 파일의 `spec/make_spec.py`입니다.
- `Assets/JMGG/Core/Rules.cs`: 스킬 가격 할인처럼 시제품에서만 쓰는 값.
- `Assets/JMGG/Resources/JMGG/Characters/이름/이름.fbx`: 캐릭터 모델. 같은 이름으로 덮어쓰면 바뀝니다. 동작 이름은 Idle, Run, Attack, Skill, Ultimate, Death입니다.

## 규칙 시험
유니티 없이 전투 규칙을 돌려 봅니다. 저장소 맨 위에서 `dotnet run -c Release --project tools/simcheck`를 실행합니다.
