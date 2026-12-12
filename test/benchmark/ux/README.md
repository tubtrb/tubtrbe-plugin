# 웹 사용성 시험 재현

[도구 원본](https://github.com/ChristoKurian/Synthetic-User-Test/tree/9b0be1e2fc2cdc0b6d0e60a546e97f9d2fad65b0)을 별도 경로에 준비한다. 원본 폴더에서 기존 Chromium 1217에 맞춰 npm install --ignore-scripts --no-audit --no-fund --no-save --package-lock=false playwright@1.59.1 을 사용했다. 이 버전은 upstream의 의존 범위 내이며 잠금 파일 버전과 다르다. 설치된 브라우저가 없으면 해당 Playwright용 Chromium을 준비한다.

이 폴더에서 $repo는 도구 원본 절대 경로, $out은 새 결과 경로로 지정한다.

```powershell
node run.mjs "$repo" "$out"
node recovery.mjs "$repo" "$out"
python summarize.py "$out"
python report.py "$out"
```

review.html에서 화면을 비교한다. 요약만 다시 보려면 이 폴더에서 python report.py . 을 실행한다. 원본 실행의 [행동 집계](summary.json)와 [복구 검사](recovery.json)를 보존했다. [결정 근거](../../../src/plugin/tubtrbe-plugin/portfolio/evidence/2026-12-12-ux.md)를 참조한다.


## 화면 및 한국어 비교

같은 환경에서 node compare.mjs "$repo" "$out" 이후 python screen_report.py "$out"을 실행해 comparison.html을 연다. 최초 120회 행동 시험과 분리된 진단이다. [심사 결과](../../../src/plugin/tubtrbe-plugin/portfolio/evidence/2026-12-12-screen.md)를 확인한다.
