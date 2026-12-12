from pathlib import Path
import html,json,sys
lab=Path(__file__).parent
out=Path(sys.argv[1])
rows=json.loads((out/'summary.json').read_text())
demo=(lab/'demo.html').read_text(encoding='utf-8-sig')
cards=''
for v,title,caption in [('A','계정 메뉴','환경 설정 → 소식 수신 → 수신 중단'),('B','바로 끄기','한 번에 끄고 저장 여부만 표시'),('C','결과 확인과 복구','바뀐 항목을 명시하고 되돌리기 제공')]:
    src=demo.replace("new URLSearchParams(location.search).get('v')||'B'",repr(v))
    cards+=f'<article><h3><b>{v}</b>{title}</h3><p>{caption}</p><iframe title="{title}" srcdoc="{html.escape(src,quote=True)}"></iframe></article>'
table=''
for r in rows:
    n=r['success']
    table+=f"""<tr><th>{'요청만' if r['mode']=='plain' else '키워드 추가'} · {r['variant']}</th><td><div style="--n:{5*n}%">{n}/20</div></td><td>{r['first']}/20</td><td>{r['clicks']:g}</td><td>{r['median_ms']/1000:.2f}초</td></tr>"""
page="""<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>모아 · 사용자 흐름 비교</title><style>
*{box-sizing:border-box}body{margin:auto;padding:36px 3vw;max-width:1320px;font:15px/1.75 'Malgun Gothic',sans-serif;color:#192e39;background:#faf9f5}
header,nav{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}header{border-bottom:1px solid #cbd5d5;padding-bottom:12px;color:#166754;font-weight:bold}h1{font-size:clamp(26px,3.5vw,44px);letter-spacing:-1.4px;line-height:1.35;margin-bottom:10px}p{color:#455967;margin:5px 0 16px}section{display:grid;grid-template-columns:repeat(3,1fr);gap:15px}
article{background:white;border:1px solid #d1ddde;border-radius:18px;padding:16px;min-width:0}article:last-child{border:2px solid #128061}
h3{margin:0}b{display:inline-block;background:#dff7ef;color:#066049;padding:1px 10px;border-radius:9px;margin-right:9px}
iframe{border:0;width:100%;height:445px;border-radius:12px}button{border:1px solid #126854;border-radius:10px;background:white;color:#126854;padding:10px 16px;font-weight:bold;cursor:pointer}
table{width:100%;background:white;border-collapse:collapse;min-width:630px}td,th{text-align:left;padding:8px 12px;border-bottom:1px solid #dee6e6}td:nth-child(2){width:31%}td div{padding:3px 10px;background:linear-gradient(90deg,#b5e9d8 var(--n),#f2f5f6 var(--n));border-radius:6px}aside{overflow:auto}footer{margin-top:25px;padding:20px;background:#eaf2ef;border-radius:14px} @media(max-width:950px){section{grid-template-columns:1fr}}
</style>
<header>모아　/　사용성 실험 01<span>2026.12.12　·　가상 세션 120회</span></header>
<h1>한 번에 끄고, 실수하면 되돌리기</h1>
<p>주간 이메일을 꺼 보세요. A는 세 단계, B와 C는 한 단계입니다. C에서는 변경한 설정을 원래대로 되돌릴 수 있습니다. 실제 메일에는 영향이 없습니다.</p>
<nav><h2>세 화면 직접 비교</h2><button onclick="resetAll()">세 화면 초기화</button></nav>
<section>CARDS</section>
<h2>가상 사용자의 행동</h2>
<aside><table><thead><tr><th>입력 · 화면</th><th>도구 판정 성공</th><th>첫 클릭 정답</th><th>클릭 중앙값</th><th>시간 중앙값</th></tr></thead><tbody>ROWS</tbody></table></aside>
<p>중앙값은 중단한 세션도 포함합니다. 첫 클릭 정답은 A의 환경 설정, B와 C의 주간 이메일 끄기입니다. 요청만 준 A에서 마지막 목표 클릭 후 성공 확인이 누락됐을 가능성이 있는 2건은 원래 결과를 유지했습니다.</p>
<footer><strong>해석 범위</strong>　한국어 문장만 주면 기본 채점기가 단어를 추출하지 못했습니다. 키워드 조건에는 B와 C의 문구가 직접 포함됩니다. 이 수치는 실제 사용자의 이해도나 선호도가 아닙니다. B와 C는 완료 전 화면이 같아 첫 클릭의 차이가 개선 효과를 뜻하지 않습니다. 별도 브라우저 검사에서 390px와 1280px 모두 C만 복구 후 재시작 상태를 유지했습니다.</footer>
<script>function resetAll(){for(const f of document.querySelectorAll('iframe')){f.contentWindow.localStorage.removeItem('demo-'+f.srcdoc.match(/const v='(.)'/)[1]);f.srcdoc=f.srcdoc}}</script></html>"""
(out/'review.html').write_text(page.replace('CARDS',cards).replace('ROWS',table),encoding='utf8')
