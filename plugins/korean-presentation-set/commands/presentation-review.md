---
description: 발표 덱을 청자 네 역할(질문자·청중 셋·반박자·해석 전달)과 정확성 검토로 한 회차 검토한다
argument-hint: <text.txt 경로> [근거 파일 경로들] [--roles abcd] [--backup backup_text.txt]
---

`presentation-review-loop` 스킬을 읽고 그 흐름대로 한 회차를 돌린다. 인자: $ARGUMENTS

1. 덱 폴더 옆 `review/`에서 다음 회차 이름(r1, r2 …)을 정한다. 다음 명령으로 장을 나눈다.
   `python "${CLAUDE_PLUGIN_ROOT}/skills/presentation-review-loop/scripts/listener_feed.py" split <text.txt> <회차 폴더> --audience "<행사, 청중, 길이>"`
   행사·청중·길이를 모르면 사용자에게 한 번 묻는다. 연구 내용은 넣지 않는다.
2. 역할(기본 abcd)마다 장 순서대로 `listener` 에이전트를 새로 띄운다. 같은 장 번호의 역할들은 한 메시지에서 병렬로 보낸다. 프롬프트는 `listener_feed.py prompt` 출력을 그대로 쓰고, 아무것도 덧붙이지 않는다.
3. 장 듣기와 병렬로 `presentation-accuracy` 에이전트를 돌린다. text.txt, 근거 파일, 출력 `<회차>/accuracy.md`를 준다. 근거 파일 경로가 인자에 없으면 사용자에게 묻는다.
4. 마지막 장 뒤에는 역할마다 `--stage end`를 돌린다. `--backup`이 있으면 (a)·(c)의 `--stage backup`도 돌린다.
5. 스킬 3절대로 `<회차>/summary.md`를 쓰고 사용자에게 보인다. 맨 앞에 (d)의 한 문장을 두고, 이어서 여럿이 놓친 장, 정확성 "틀림", 백업으로 답이 안 된 질문을 적는다. 고치기는 사용자가 승인한 뒤에 하고, 고친 뒤에는 스킬 4절의 재검토 규칙을 따른다.
