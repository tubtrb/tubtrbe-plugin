# 전문 검사 도구 사용

검증된 로컬 설치본만 별도 프로세스로 실행한다. 결과를 외부로 전송하거나 스킬 패키지에 검사기 코드를 복제하지 않는다.

- [agent-skill-license-check](https://github.com/Gamttae/agent-skill-license-check/tree/3bcabbb6f0b58de979df137cba7856af413faebe)에서 검토한 MIT 버전은 `python <도구경로>/scripts/license_check.py <대상폴더> --format json`으로 실행한다. 루트 라이선스 누락과 패키지 선언 충돌을 조사한다. 헤더 경고는 원문 확인 대상으로 분류한다.
- [REUSE](https://reuse.readthedocs.io/en/stable/man/reuse-lint.html)는 대상 폴더에서 `python -m reuse lint`로 실행한다. 파일별 SPDX와 저작권 정보 누락을 대조한다. 선언 없는 자산의 권리는 원본 배포처에서 확인한다. 도구 자체의 배포 조건도 따로 검토한다.
- 두 검사 모두 통과해도 프로젝트의 배포 허가를 의미하지 않는다. 무단 설치, 네트워크 조회와 자동 수정은 생략한다. 실행한 도구 버전과 결과, 생략한 항목을 구분해서 기록한다.
