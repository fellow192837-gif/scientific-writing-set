---
name: presentation-variants
description: Use when making several versions of an interpretation, conclusion, opening or other key slide of a Korean academic presentation to compare them, or when choosing among such versions. Keeps every version inside the interpretive frame the presenter and supervisor agreed on; supplementary indices and reviewer opinions never overturn that frame.
---

# 판 비교: 정한 틀 안에서만

**여러 판은 표현을 고르려고 만든다. 해석을 다시 정하려고 만드는 것이 아니다.** 사용자와 지도교수가 정한 해석 틀이 먼저다. 내가 분석 중에 찾은 보충 지표나 검토 에이전트의 의견으로 그 틀을 낮게 평가하거나 뒤집지 않는다.

## 1. 먼저 frame.md를 쓴다

판을 만들기 전에 덱 폴더에 `frame.md`를 쓰고 사용자에게 확인받는다. 틀은 [frame 양식](references/frame-template.md)을 따른다. 같은 파일을 `presentation-review-loop`와 정확성 검토도 쓴다.

- **정한 해석:** 사용자·지도교수가 정한 해석을 그분들의 말 그대로 적고, 출처(포스터, 원고, 메일, 대화 날짜)를 붙인다.
- **해석을 받치는 결과:** 해석을 받치는 결과와, 각각에 적용하는 유의 기준을 적는다.
- **유의 기준:** 분석 계획에 정한 것을 그대로 적는다. 묶음 지표는 보정 통과만, 묶음이 없는 단일 지표는 정한 α, 보조 분석은 "보정 전"이다.
- **바꿀 수 없는 줄:** 결과의 방향, 해석의 핵심어, 결론이 답하는 처음 질문을 적는다.
- **바꿔도 되는 것:** 문장 순서, 비유 없는 쉬운 말, 강조할 결과, 함의를 어디까지 말할지를 적는다.

## 2. 판 만들기

- 판은 3~5개를 만든다. 판마다 머리에 "틀과 다른 점" 한 줄을 적는다(예: "같은 해석, 함의를 처음 질문으로 되돌림").
- 바뀌는 장만 바꾸고 나머지 장은 같게 둔다. 그래야 비교가 그 장의 차이만 본다.
- 판마다 덱(PPTX)과 원고를 따로 출력하고, `extract_deck.py`로 장 폴더(`review/variants/<판>/`)를 뽑는다. 판의 이름과 설명은 빌드 스크립트에 기록한다.
- 틀 밖의 해석을 시험해 보고 싶으면, 판으로 만들지 않는다. 사용자에게 한 줄로 묻는다.

## 3. 비교시키기

1. 판마다 `listener` (d) 역할을 장 순서대로 돌린다. 기본은 덱 전체다. 바뀐 장 앞부분이 모든 판에서 같으면, 그 부분은 한 번만 돌리고 메모 파일을 판마다 복사해서 이어 간다.
2. `variant-comparer` 에이전트에 판들의 바뀐 장, (d)의 한 문장들, `frame.md`를 준다. 내 생각이나 앞 회차 순위는 주지 않는다.
3. 바뀐 문장은 `presentation-accuracy`로 사실을 확인한다.

## 4. 고르기와 알리기

- 사용자에게는 판마다 (d)의 한 문장, 비교자 순위, 정확성 결과를 표 하나로 보인다. 추천은 하나만 붙인다.
- **검토 결과가 틀과 어긋나 보이면** 한 줄로 알리고 판단은 사용자에게 둔다(예: "비교자는 C를 해석이 약하다고 봤는데, 그 근거인 X는 분석 계획에 없는 보충 지표입니다"). 그 근거가 정한 분석 계획(원고·표)에 있는지 먼저 확인한다.
- 보충 지표를 화면 앞에 올리지 않는다. 필요하면 백업 덱으로 보낸다.
- 비교자·청자·검토자가 "정한 해석이 자료를 넘는다"고 하면, 판을 바꾸는 근거로 쓰지 않는다. 백업 질문 목록에 예상 질문으로 넣는다(`presentation-review-loop` 3절의 ③).
- 고른 판을 반영한 뒤에는 `presentation-review-loop`의 재검토 규칙을 따른다.
