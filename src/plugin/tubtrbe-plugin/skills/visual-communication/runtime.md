# 로컬 실행 환경

이 PC에서 사용한 위치는 사용자 홈 아래 .local/share/tubtrbe다. 공급자 원본은 [고정 출처](../../provider/draw-diagram.json)의 커밋을 사용한다. providers/draw-diagram/커밋해시 아래 LICENSE, README.md와 로컬 어댑터 plugin.json을 두고 skills/draw-diagram 아래 SKILL.md와 references를 둔다. 실행 스크립트는 설치하지 않는다. 어댑터 필드는 name, version, adapter 순이며 값은 draw-diagram, 커밋해시, local-instructions다. UTF-8, 2칸 들여쓰기 및 LF를 사용한다. 다른 환경에서는 원본과 해시를 재확인한다.

로컬 미리보기는 Node, Chrome, render/1/node_modules 아래 mxgraph 4.2.2와 playwright-core 1.66.0을 사용한다. 두 패키지의 Apache-2.0 고지를 유지한다. 새 환경에 자동 설치하지 않는다. 저장소에 외부 구현을 포함하지 않는다. 이 프로그램은 사용자가 제공한 임의 XML을 실행하는 뷰어가 아니다.
