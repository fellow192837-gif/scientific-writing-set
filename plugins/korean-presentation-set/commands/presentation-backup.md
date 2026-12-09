---
description: 청자 질문·반박과 본발표에서 뺀 설명을 모아 질문 하나에 한 장인 백업 덱을 만들고 대조한다
argument-hint: [검토 회차 폴더] [근거 파일 경로들]
---

`backup-qa-deck` 스킬을 읽고 따른다. 인자: $ARGUMENTS

1. 가장 최근 검토 회차의 `a/end.md`, `c/end.md`에서 질문과 반박을 모은다. 회차가 없으면 `/presentation-review`를 먼저 돌리자고 사용자에게 말한다. 여기에 본발표에서 뺀 설명과 사용자가 말한 질문을 더해 `backup/questions.md`를 쓴다.
2. 질문 목록을 사용자에게 보이고, 뺄 질문과 더할 질문을 한 번에 묻는다. 기본값은 근거 파일이 있는 질문 전부다.
3. 질문 하나에 한 장씩 만든다. 장마다 화면 근거와 한국어 답변 원고를 둔다. 백업 덱은 본발표와 다른 파일로 출력하고, `backup_text.txt`도 만든다.
4. `presentation-accuracy`로 대조한 뒤, `listener` (a)·(c)의 `--stage backup`을 돌린다. "안 됨"과 "일부"를 고치고, 바뀐 장만 다시 돌린다.
5. `python "${CLAUDE_PLUGIN_ROOT}/skills/presentation-review-loop/scripts/render_pdf.py" <backup html> --show-fragments`로 PDF와 접촉 시트를 확인한 뒤 넘긴다.
