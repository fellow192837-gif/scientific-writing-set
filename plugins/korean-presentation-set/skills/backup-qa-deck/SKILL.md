---
name: backup-qa-deck
description: Use when preparing backup slides for the question period of a Korean academic presentation, kept apart from the main deck — collecting likely questions from listener reviews, writing one slide per question with on-screen evidence and a Korean spoken answer, and checking that the backup answers the questions.
---

# 질문 대비 백업 덱

**백업 덱은 본발표와 따로 만든다.** 본발표에서 뺀 방법 설명, 확인 분석, 보충 지표가 가는 곳이다. 본발표를 깊이 기준(`presentation-depth`)대로 가볍게 두려면, 빠진 것이 갈 곳이 있어야 한다.

## 1. 질문 모으기

질문은 다음 네 곳에서 모은다.
1. `listener` (a)의 끝 단계 질문 목록
2. `listener` (c)의 반박 목록에서 "답 들음"이 아닌 것
3. 본발표에서 `presentation-depth` 기준으로 뺀 방법 설명과 보충 결과
4. 사용자가 받을 것 같다고 말한 질문

`backup/questions.md`에 표로 모은다. 열은 번호 | 질문 | 출처(a/c/뺀 것/사용자) | 관련 본발표 장 | 근거 파일이다. 비슷한 질문은 하나로 합친다. 근거 파일이 없는 질문은 장을 만들지 않고, "근거 없음, 사용자에게 확인"으로 둔다.

## 2. 한 질문에 한 장

장마다 다음 세 가지를 둔다.

- **제목:** 질문 그 자체를 쓴다(예: "왜 다른 모형이 아니라 이 모형인가?"). 덱 언어가 영어면 영어로 쓴다.
- **화면 근거:** 답을 받치는 표·그림·수치 하나와 짧은 문장 2~3개를 둔다. 수치에는 기준(보정 방법, 표본, 반복 횟수)을 붙인다.
- **답변 원고(한국어):** 첫 문장에 답을 말한다. 이어서 근거를 화면 순서대로 말하고, 끝에 그 근거가 본발표의 어느 결과를 받치는지 한 문장으로 잇는다.
  - 30~60초 분량으로 쓴다.
  - 방어하려고 말을 늘리지 않는다. 한계는 "해 봤고, 이랬다"로 말한다.

규칙:
- 장 순서는 질문 주제(모형, 견고성, 교란, 해석)로 묶는다. 표지 장에는 백업 덱이라는 것과 장마다 질문 하나라는 것만 적는다.
- 본발표와 같은 생성기·스타일을 쓰되, 출력은 다른 파일로 한다(예: `backup_qa.html`, `backup_qa_script.md`, `backup_text.txt`).
- 빌드 스크립트 머리에 근거 파일 목록을 적는다.

## 3. 확인

1. **정확성:** 모든 장의 화면과 답변을 `presentation-accuracy`로 근거 파일과 대조한다.
2. **대조:** `listener` (a)·(c)의 backup 단계를 돌린다(`presentation-review-loop` 1절). "안 됨"과 "일부"인 질문은 장을 고치거나 새로 만든다. 아무 질문에도 쓰이지 않는 장은 뺄지 사용자에게 묻는다.
3. **렌더링:** `render_pdf.py`로 PDF와 접촉 시트를 만들어 확인한다.
4. 고치면 바뀐 장만 1~2를 다시 돌린다.

## 4. 넘길 때

사용자에게는 장 수, 질문 목록(답이 됨/일부), 근거가 없어 장을 만들지 않은 질문을 보인다.
