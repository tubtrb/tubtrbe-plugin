"""Create an offline gallery from unmodified Chromium captures."""
from pathlib import Path
import base64
import json
import sys

root = Path(sys.argv[1])
data = json.loads((root / "observations.json").read_text(encoding="utf8"))
assert len(data["rows"]) == 24
parts = ["""<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>모아 · 한국어와 화면 평가</title>
<style>
body{font:16px/1.7 "Malgun Gothic",sans-serif;color:#192e39;background:#f6f6f1;max-width:1120px;margin:auto;padding:3vw;word-break:keep-all}
header{color:#00634f;font-weight:bold;border-bottom:1px solid #c2d4d1;padding:8px 0}
h1{font-size:clamp(26px,4vw,42px);line-height:1.3;letter-spacing:-1.5px}h2{margin-top:38px}
a{color:#08604e}section{display:grid;gap:16px;grid-template-columns:repeat(2,minmax(0,1fr))}
figure,aside{margin:0;background:white;padding:16px;border:1px solid #d7e1dc;border-radius:16px}
figure+figure{border-color:#26846d}img{max-width:100%;display:block;margin:12px auto 0}
figcaption{font-weight:bold}details{margin-top:16px}summary{cursor:pointer;font-weight:bold}
table{width:100%;border-collapse:collapse}th,td{padding:11px 6px;text-align:left;border-bottom:1px solid #d7e1dc}
@media(max-width:720px){section{grid-template-columns:1fr}}
</style>
<header>모아　/　편입 심사 04　·　2026.12.12</header>
<h1>같은 버튼을 눌러도<br>확인할 수 있는 정보가 다릅니다.</h1>
<p>웹 화면 검토는 편입했습니다. 한국어 가상 고객 평가는 가설을 만드는 데 유용하지만, 독립적인 행동 검증이 남아 있습니다.</p>
<aside>처음 화면은 B와 C가 같습니다. 아래 저장 화면을 비교하면 C에서만 바뀐 항목과 보안 알림의 유지 여부를 확인하고 되돌릴 수 있습니다. 실제 사용자가 참여한 시험은 아닙니다.</aside>
<h2>저장 후 비교 · 390px</h2>"""]


def pair(left, right):
    parts.append("<section>")
    for title, file in (left, right):
        src = base64.b64encode((root / (file + ".png")).read_bytes()).decode()
        parts.append(f'<figure><figcaption>{title}</figcaption><img alt="{title}" src="data:image/png;base64,{src}"></figure>')
    parts.append("</section>")


pair(("B · 저장 완료", "B-saved-390"), ("C · 영향 범위 및 복구", "C-saved-390"))
parts.append("<h2>줄바꿈 비교 · C 완료 화면</h2><p>글자 단위로 갈라지는 어절을 유지하고 짧은 마지막 줄을 줄였습니다. 오른쪽은 브라우저에서만 바꾼 임시 시안입니다.</p>")
for width in (320, 390, 1280):
    parts.append(f"<details {'open' if width != 390 else ''}><summary>화면 너비 {width}px</summary>")
    pair(("원본", f"C-saved-{width}"), ("임시 시안", f"C-saved-{width}-proof"))
    parts.append("</details>")
parts.append("""<h2>한국어 선택지 순서 검사</h2><p>이전 엔진의 점수 함수만 실행했습니다. 여섯 문장 모두 추출한 키워드가 없었고 순서가 바뀌면 선택도 바뀌었습니다. 기준은 미리 지정한 과제 의도이며 가상 고객의 실제 클릭과 구분됩니다.</p>
<table><tr><th>의도</th><th>기준</th><th>기본 순서</th><th>반대 순서</th></tr>""")
for p in data["probes"]:
    parts.append("<tr>"+"".join(f"<td>{p[k]}</td>" for k in ("description","expected","first","reversed"))+"</tr>")
parts.append("</table><h2>A에서 찾기 어려운 단계</h2>")
pair(("A · 첫 화면", "A-start-320"), ("A · 환경 설정", "A-middle-320"))
parts.append("<p>위 두 화면의 어디에도 ‘주간 이메일’이라는 문구가 없습니다. 이 때문에 경로를 예상하기 어렵다는 해석은 검증할 가설입니다.</p></html>")
(root / "comparison.html").write_text("".join(parts),encoding="utf8")
