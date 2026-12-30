---
description: 해석·결론 같은 장을 정한 해석 틀(frame.md) 안에서 여러 판으로 만들고 청자 (d)와 비교자로 비교한다
argument-hint: <바꿀 장 번호들> [덱 폴더]
---

`presentation-variants` 스킬을 읽고 따른다. 인자: $ARGUMENTS

1. 덱 폴더에 `frame.md`가 없으면 `${CLAUDE_PLUGIN_ROOT}/skills/presentation-variants/references/frame-template.md` 양식으로 초안을 쓴다. 정한 해석은 사용자·지도교수의 말 그대로 적는다. 사용자 확인을 받기 전에는 판을 만들지 않는다.
2. 지정한 장만 바꾼 판을 3~5개 만든다. 판마다 "틀과 다른 점" 한 줄을 적는다. 판마다 덱(PPTX)과 원고를 출력하고, `${CLAUDE_PLUGIN_ROOT}/skills/presentation-review-loop/scripts/extract_deck.py`로 `review/variants/<판>/`을 뽑는다.
3. 판마다 `listener` (d)를 장 순서대로 돌린다(`presentation-review-loop` 1절). 바뀐 문장은 `presentation-accuracy`로 확인한다.
4. `variant-comparer`에 frame.md, 바뀐 장들, (d)의 한 문장들을 준다. 내 의견은 주지 않는다.
5. 판마다 (d)의 한 문장, 순위, 정확성 결과를 표 하나로 보이고 추천 하나를 붙인다. "정한 해석이 자료를 넘는다"는 의견은 판 선택에 쓰지 않고, 백업 예상 질문으로 넘긴다. 그 밖에 검토 결과가 틀과 어긋나 보이면 한 줄로 알리고 판단은 사용자에게 둔다.
