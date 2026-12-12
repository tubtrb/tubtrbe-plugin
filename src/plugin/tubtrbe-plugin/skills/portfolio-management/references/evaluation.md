# 비교 기록

- 역할과 과제, 동일하게 유지한 입력과 제한
- 기존 방식과 후보의 이름, 실제 선택 경로 확인 여부, 버전
- 라이선스, 통신과 데이터, 비용, 원본 보호, 의존성과 권한의 근거
- 실제 동작과 실패 사례, 비교한 장단점, 측정하지 못한 항목
- 사용자 의견과 자동 검사 결과, 결정 및 재검토 조건

## 이력 작성

편입 직전 시험에 [라이선스 검토](../../license-review/SKILL.md)로 대조한 license_fingerprint를 포함한다. 변경 시 새 시험으로 기록한다.

- 시험 기록에 state(시험), date, reason, version, sha256(지침), manifest(플러그인 정보 해시), checks(license, data, cost, originals, permissions), baseline, observed, evidence를 남긴다. 미확인 항목은 빈 값으로 두고 편입을 보류한다.
- 시험 직후 결정에는 state, date, reason만 적는다. 기존 이력의 중복 필드는 그대로 보존한다. 제외나 재검토 뒤에는 새 시험을 남긴다.
- evidence는 플러그인 루트 기준 UTF-8 Markdown 상대 경로다. 개인 정보를 제거한 비교 결과를 portfolio/evidence 아래에 두고 실제 설치본에서도 읽히는지 확인한다. 자료의 적절성은 직접 검토한다.
