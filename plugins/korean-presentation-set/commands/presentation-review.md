---
description: 발표 덱을 장마다 화면 그림과 말로 뽑아, 청자 네 역할(질문자·청중 셋·반박자·해석 전달)과 정확성 검토로 한 회차 검토한다
argument-hint: <deck.pptx|deck.html> [script.md] [backup.pptx backup_script.md] [근거 파일 경로들] [--roles abcd]
---

`presentation-review-loop` 스킬을 읽고 그 흐름대로 한 회차를 돌린다. 인자: $ARGUMENTS

스크립트 폴더는 `${CLAUDE_PLUGIN_ROOT}/skills/presentation-review-loop/scripts`이다.

1. 덱 폴더에 `frame.md`가 있는지 본다. 없으면 `presentation-variants`의 양식으로 초안을 쓰고 사용자에게 확인받는다. "정한 해석"과 "유의 기준" 두 절은 반드시 채운다.
2. `review/rounds.md`를 보고 다음 회차 이름(rev1, rev2 …)을 정한다. `extract_deck.py`로 `<회차>/main`을 뽑고, 백업 덱이 있으면 `<회차>/backup`도 `--label B`로 뽑는다. 행사·청중·길이를 모르면 사용자에게 한 번 묻는다. PDF 검사 경고가 나오면 먼저 그 장 PNG를 본다.
3. 역할(기본 abcd)마다 장 순서대로 `listener` 에이전트를 새로 띄운다. 같은 장 번호의 역할들은 한 메시지에서 병렬로 보낸다. 프롬프트는 `listener_feed.py prompt <회차> --deck <회차>/main ...` 출력을 그대로 쓰고, 아무것도 덧붙이지 않는다.
4. 장 듣기와 병렬로 `presentation-accuracy`를 돌린다. 줄 것은 장 폴더, `frame.md`, 근거 파일, 출력 `<회차>/accuracy.md`, 그리고 앞 회차가 있으면 그 `accuracy.md`다. 근거 파일 경로가 인자에 없으면 사용자에게 묻는다.
5. 마지막 장 뒤에는 역할마다 `--stage end`를 돌린다. 백업이 있으면 (a)·(c)의 `--stage backup --backup <회차>/backup`도 돌린다.
6. 스킬 3절대로 `<회차>/summary.md`를 쓴다. 다섯 칸은 ① 덱 수정, ② 백업 질문, ③ 틀에 관한 지적, ④ 새 분석 필요, ⑤ 해결 추적이다. ④는 `<회차>/needs-analysis.md`에 따로 쓴다. `review/rounds.md`에 한 줄을 더한다.
7. 사용자에게 보인다. 맨 앞에 (d)의 한 문장과 정한 해석을 두고, 이어서 ① 목록, ④ 질문 목록, ②·③의 개수를 적는다. 고치기는 ① 가운데 사용자가 승인한 것만 한다. 고친 뒤에는 새 회차로 스킬 4절의 재검토를 돌린다.
