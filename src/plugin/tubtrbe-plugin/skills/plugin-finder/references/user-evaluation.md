# 사용자 관점 평가 도구 조사 · 2026-12-12

지난 심사의 질문은 ‘한국어 명령줄 안내를 본 사람이 올바른 복구 동작을 고르는가’다. 검색에는 공개 기능어만 사용했다. 아래는 최초 조사 기록이다. 이후 Synthetic-User-Test를 별도 환경에서 실행했다. [후속 심사 및 한계](../../../portfolio/evidence/2026-12-12-ux.md)를 우선 확인한다.

| 조사 대상 | 자료에서 확인한 범위 | 제한 |
| --- | --- | --- |
| Product Design | 플러그인 카탈로그의 사용자 흐름 검토와 프로토타입 기능. 조회 당시 미설치 | 명령줄 행동 측정, 비용, 전송 범위 미확인 |
| [Synthetic-User-Test](https://github.com/ChristoKurian/Synthetic-User-Test) | Claude Code용 웹 과제 시뮬레이션. [지침](https://github.com/ChristoKurian/Synthetic-User-Test/blob/main/SKILL.md), [MIT 고지](https://github.com/ChristoKurian/Synthetic-User-Test/blob/main/LICENSE), [Playwright 의존성](https://github.com/ChristoKurian/Synthetic-User-Test/blob/main/package.json) 확인 | 웹 전용. Codex 호환성, 한국어 처리, 실제 통신 미검증. LLM 채점 및 분석 서비스 내보내기는 별도 옵션 |
| [Synthetic User Feedback](https://github.com/travisseh/synthetic-user-feedback) | README에 페르소나별 사이트 탐색과 이탈 원인 분석 설명 | 실제 사람의 행동 자료 없음. 호스트 호환성, 실행 비용과 전송 미확인 |
| [Suwageval](https://github.com/Manomenu/suwalski-agent-eval) | 에이전트 대화와 회귀 평가 | 사용자 복구 행동의 직접 측정과 거리가 있어 후순위 |

## 다음 검증

명령줄은 앞선 여섯 오류를 익명 입력으로 준비한다. 답을 숨긴 상태에서 일반 안내와 구체 안내를 각각 보여주고 선택한 첫 복구 동작, 실제 수정 성공 여부, 오판을 비교한다. 사람이 수행한 시간과 시뮬레이션 시간을 섞지 않는다. 웹 실험이라면 별도의 공개용 모형에서만 로컬 방식의 외부 통신 여부부터 확인한다. 실제 사용자 확인 전에는 experience-first의 후보 상태를 유지한다.
