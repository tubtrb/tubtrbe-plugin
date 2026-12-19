# tubtrbe-plugin

개발 철학에 따라 외부 스킬을 선별하고 검증한 도구를 작업에 연결하는 개인용 Codex 플러그인입니다. **처음 온 사람이 두 문서만 읽고 작업을 시작할 수 있게 합니다.** 이 문서에서 구조와 사용법을, [AGENTS.md](AGENTS.md)에서 작업별 시작점을 확인하세요.

## 세션 시작

새 세션에서는 [AGENTS.md](AGENTS.md)의 기본 스킬이 요청 맥락에 맞는 편입 스킬을 골라 로컬 지침을 읽고 적용합니다. 사용자는 “왜 저장이 안 되지?” 또는 “같은 실수가 다시 안 생기게 해 줘”처럼 목적만 설명하면 됩니다. 편입·보류·제외 후 `python test/check.py --sync-agents`로 목록을 갱신합니다. 연결된 프로젝트도 갱신하려면 같은 명령에 `--project <프로젝트 경로>`를 추가합니다. 일반 검사는 불일치를 보고하고 파일을 변경하지 않습니다. 호스트의 명시적 호출 제한은 유지합니다.

첫 요청과 후속 요청은 모두 Karpathy Guidelines로 요구와 가정을 구분한 뒤 담당 스킬을 적용합니다. 연결된 프로젝트에서 별도 호출은 필요 없습니다. [고정한 공급자 버전](src/plugin/tubtrbe-plugin/provider/andrej-karpathy-skills.json)의 원본 저장소는 사용자 홈 아래 `.local/share/tubtrbe/providers/andrej-karpathy-skills/1.0.0`에 둡니다. 설치본 검사가 실패하면 외부 지침만 보류하며 기존 작업은 계속합니다.

모든 요청은 언어 라우터가 담당 스킬을 결정합니다. 적합한 스킬이 없거나 연결이 보류되면 플러그인 탐색으로 이어집니다. 탐색 후보는 별도 검증 후 편입합니다.

## 어디를 보면 되나요?

| 하고 싶은 일 | 열어볼 곳 |
| --- | --- |
| 대화 속 흐름·분기·의존 관계 설명 | [visual-communication](src/plugin/tubtrbe-plugin/skills/visual-communication/SKILL.md) |
| 외부 스킬 사용 전 라이선스와 변경 확인 | [license-review](src/plugin/tubtrbe-plugin/skills/license-review/SKILL.md) |
| 필요한 외부 기능 찾기 | [plugin-finder](src/plugin/tubtrbe-plugin/skills/plugin-finder/SKILL.md) |
| 대화 맥락과 개발 언어로 자동 선택 | [language-router](src/plugin/tubtrbe-plugin/skills/language-router/SKILL.md) |
| 개인 작업의 범위와 보존 대상 결정 | [skills/work-scope](src/plugin/tubtrbe-plugin/skills/work-scope/SKILL.md) |
| 저장소 구조와 문서가 이해하기 쉬운지 점검 | [skills/project-map](src/plugin/tubtrbe-plugin/skills/project-map/SKILL.md) |
| 변경 결과와 남은 판단을 확인 | [skills/review-result](src/plugin/tubtrbe-plugin/skills/review-result/SKILL.md) |
| 후보 비교와 편입·교체 결정 | [portfolio-management](src/plugin/tubtrbe-plugin/skills/portfolio-management/SKILL.md) |
| 게임 조작과 보상 피드백 | [game-ui 비교 기록](src/plugin/tubtrbe-plugin/portfolio/evidence/2026-12-13-game-ui.md) |
| 외부 스킬을 골라 결과 이어받기 | [skills/plugin-chain](src/plugin/tubtrbe-plugin/skills/plugin-chain/SKILL.md) |
| 이름과 버전 확인 | [.codex-plugin/plugin.json](src/plugin/tubtrbe-plugin/.codex-plugin/plugin.json) |
| 문서 연결과 스킬 구성 검사 | [test/check.py](test/check.py) |

## 디렉터리

- [개발 철학](spec/philosophy/README.md)과 [선별 기준](src/plugin/tubtrbe-plugin/rule/selection.md)에서 무엇을 중요하게 보는지 확인합니다.
- [provider](src/plugin/tubtrbe-plugin/provider/pstack.json)에는 외부 스킬의 출처와 확인한 버전, [portfolio](src/plugin/tubtrbe-plugin/portfolio/skills.json)에는 스킬별 결정 이력이 있습니다.
- [.agents](.agents/plugins/marketplace.json)에서 로컬 설치 대상을 지정합니다.
- `src/plugin/tubtrbe-plugin/` 안에 설치할 플러그인과 스킬을 모았습니다.
- `test/`에서 문서와 연결을 검사합니다.

## 사용 예시

아래 명령은 특정 기능을 직접 지정할 때만 필요합니다.

- `$tubtrbe-plugin:visual-communication 두 선택이 어디에서 다시 합쳐지는지 설명해 줘.` → 필요하면 대화에 PNG와 편집 원본을 표시합니다. 일반 질문에도 자동 적용됩니다.
- `$tubtrbe-plugin:license-review 이 플러그인을 게임에 포함해도 되는지 확인해 줘.` → 로컬 사용과 배포 범위를 구분합니다.
- `$tubtrbe-plugin:plugin-finder 사용자 행동을 모의 평가할 도구를 찾아 줘.` → [조사 사례](src/plugin/tubtrbe-plugin/skills/plugin-finder/references/user-evaluation.md)처럼 적용 범위와 한계를 대조합니다.
- `$tubtrbe-plugin:language-router 이번엔 C# 저장 부분에서 또 오류가 나.` → 원인 추적과 대상 프로젝트에 맞는 검증을 연결합니다.
- `$tubtrbe-plugin:work-scope 이 작업에서 지킬 원본과 바꿀 범위를 정리해 줘.` → 보호 대상과 변경 범위를 구분합니다.
- `$tubtrbe-plugin:project-map 처음 온 개발자가 실행 방법을 찾을 수 있는지 확인해 줘.` → 두 문서에서 찾은 경로와 막힌 지점을 보여줍니다.
- `$tubtrbe-plugin:review-result 이전 결과와 이번 결과를 비교해 줘.` → 검토 대상과 달라진 점을 먼저 보여주고 확인한 범위를 밝힙니다.
- `$tubtrbe-plugin:portfolio-management 반복 실패를 분석하는 후보를 기존 방식과 비교해 줘.` → 근거와 재검토 조건을 정리합니다.
- `$tubtrbe-plugin:plugin-chain 같은 문제가 두 번 반복됐어. 어떤 스킬을 쓰면 좋을까?` → 편입 상태와 설치본을 확인하고 추천 가능 여부를 알려줍니다.

## 외부 플러그인 연결

[웹 사용성 시험](test/benchmark/ux/README.md) · [실험 결과와 편입 판단](src/plugin/tubtrbe-plugin/portfolio/evidence/2026-12-12-ux.md)

[첫 심사](src/plugin/tubtrbe-plugin/portfolio/evidence/2026-12-12.md) · [두 번째 심사](src/plugin/tubtrbe-plugin/portfolio/evidence/2026-12-12-round2.md)

[상황별 pstack 연결표](src/plugin/tubtrbe-plugin/skills/plugin-chain/references/pstack.md)는 역할을 찾는 목록입니다. 기본 추천에는 검증을 거쳐 편입한 항목만 사용합니다. [비교 과제](test/benchmark/README.md)로 실제 결과를 확인합니다. AI가 필요한 스킬만 선택합니다. pstack은 선택 사항이며 별도로 준비해야 합니다. 호스트 명령 실행이나 원격 호출 없이 설치된 지침을 사용합니다.

## 로컬 설치와 검사

저장소 루트에서 플러그인 명령을 지원하는 Codex CLI로 설치한 뒤 새 세션에서 확인합니다.

```powershell
codex.exe plugin marketplace add .
codex.exe plugin add tubtrbe-plugin@tubtrbe-local
```

저장소 루트에서 Python 3.9 이상으로 `python test/check.py`를 실행하세요. 이 검사는 파일 구조와 연결을 확인합니다. 실제 사용성은 두 문서를 처음 읽고 위 요청을 어디서 시작할지 짚어 보며 확인합니다.

## 공개 범위

이 저장소에는 재사용할 절차와 가상 예시만 둡니다. 실제 작업물과 대화 기록은 각 프로젝트에 둡니다. 이 버전에는 자동 전송이나 백업 기능이 없습니다. 다른 플러그인과 호스트의 통신은 별도로 관리해야 합니다.

[MIT 라이선스](LICENSE)


## 설치본 대조

`$pstack`에 실제 설치 폴더를 지정해 실행합니다. 경로를 생략하면 상태 도구는 추천을 보류합니다.

```powershell
python test/check.py --pstack "$pstack"
python src/plugin/tubtrbe-plugin/skills/portfolio-management/scripts/status.py --installed "$pstack"
python -B -m unittest discover -s test
```

대조 범위는 manifest와 등록한 스킬의 지침 파일, 일부 연동 파일의 존재 여부입니다. 실제 실행 권한과 통신, 비용, 결과 품질은 별도로 확인합니다.


## 한국어와 실제 화면 검토

[네 번째 심사](src/plugin/tubtrbe-plugin/portfolio/evidence/2026-12-12-screen.md) · [재현 방법](test/benchmark/ux/README.md)

웹 화면의 시각 검토는 visual-review로 연결한다. 개인 설치 위치는 ~/.local/share/tubtrbe/providers/critiquing-visual-design/1.0.0 이다. [고정한 원본](https://github.com/Prasad-D-Ware/critiquing-visual-design/tree/cfe057f78d61ed1184e9cc92c8c94b87250ad892)의 .claude-plugin, skills, LICENSE를 사용한다. Windows 설치본의 바이트 해시와 다르면 재검토한다. 한국어 모의 고객은 조사 후보로 유지한다.

## 공개 전 확인

공통 절차와 가상 예시만 커밋한다. 프로젝트별 스킬, 원본, 실행 기록, 실제 대화 및 시험 수치는 해당 비공개 저장소에 둔다. 스테이징 후 `python test/public_scope.py`를 실행하고 `git diff --cached`로 문서와 예시를 직접 확인한다.

새 복제본에서 기존 Git 훅 유무를 확인한 뒤 `git config --local core.hooksPath .githooks`로 설치한다. Python 3이 필요하다. 커밋 직전에는 스테이징된 전체 파일을 검사하고 푸시 전에는 정리 기준 커밋 이후의 중간 커밋과 메시지도 확인한다. 거절된 번호는 해당 트리의 Git 파일 순서다. 문장을 일반화하고 이력에 남은 자료도 정리한 뒤 다시 시도한다. GitHub 검사는 전송 후 실행되므로 공개 전 로컬 검사를 유지한다.
