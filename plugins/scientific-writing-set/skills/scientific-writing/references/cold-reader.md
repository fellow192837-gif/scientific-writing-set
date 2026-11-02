# 차가운 독자

글을 쓴 쪽은 내용을 알고 있어서, 독자가 어디서 걸리는지 스스로 읽어서는 잘 찾지 못한다. 차가운 독자는 이 연구를 모르고 본문만 받은 새 에이전트다. 독자로 한 번 읽고, 걸린 곳의 위치와 그때의 독자 상태만 보고한다.

시험 c2(2026-10-30)에서, 문단을 직접 쓴 에이전트 셋은 자기 마지막 읽기에서 걸린 곳을 2–3곳씩 적었다. 같은 가안을 읽은 차가운 독자는 작성자가 못 본 곳을 가안마다 3곳씩 찾았고, 그중 두 곳은 세 가안에서 같았다. 사용자가 둘 다 타당하다고 판정했다.

## 읽힐 본문

- 범위: 대상 문단이 속한 절의 첫 문단부터 대상 문단까지, 그리고 뒤 문단 전체.
- 파일: 작업 폴더의 `cold-read/text.md`. 절 제목과 문단만 둔다. 정보ID, 주석, 표시, 작업 메모는 모두 뺀다.

## 보내는 지시문

새 에이전트(subagent)를 띄우고 아래를 그대로 보낸다. 대괄호만 채운다. 다른 파일이나 배경 설명은 주지 않는다.

```text
You are a reader of [학술지 분야, 예: a neuroimaging journal]. You know [분야의 일반 방법, 예: fMRI methods] in general, but you have never seen this study and you have no notes about it.

Read [cold-read/text.md의 절대 경로] once, from the first sentence to the last, the way a reader reads: one sentence at a time, keeping in mind what the earlier sentences gave you and what you expect next. Do not open any other file.

Every time your reading catches, stop and note it:
- location (paragraph number, sentence number),
- type: 연결 (you could not tell what a sentence starts from or what a word refers to), 호흡 (a sentence piles up separate claims, long brackets or chained modifiers), 어휘 (the meaning is clear but the word combination is not how the field says it), 중복 (you were told something you already knew from earlier in the text), 군더더기 (a word or bracketed detail that adds nothing the reader needs here, e.g. "together", "respectively" without a list, an enumeration of a standard set),
- what you were holding and what you expected at that point, and what happened instead.

Report only where reading catches. Do not score the text and do not rewrite it.

Write your notes to [cold-read/read-<회차>.md의 절대 경로]. Do not modify or delete any other file.
```

## 받은 보고를 나누기 (draft.md C2절)

보고의 걸린 곳마다 한 행을 둔다. 대상 문단 밖의 걸린 곳도 적는다.

| 회차 | 위치 | 종류 | 독자가 들고 있던 것 → 기대한 것 → 실제 | 분류 | 처리 |
|---|---|---|---|---|---|

분류는 넷 중 하나다.

- **고침:** 저자 결정과 정보표 안에서 고칠 수 있다. A절의 해당 블록을 고치고 B절을 다시 만든다. "처리"에 고친 S번호를 적는다.
- **저자 결정과 부딪힘:** 고치려면 0절의 저자 결정이나 정보 배치를 바꿔야 한다. 고치지 않고 F절의 사용자 목록에 그대로 옮긴다. "처리"에 부딪히는 결정 번호를 적는다.
- **근거 대조:** 독자가 사실 자체를 의심했다(예: 수치가 맞지 않아 보인다). 정보표와 근거로 확인하고, 결과를 "처리"에 적는다. 사실이 맞는데 오해를 부르면 "고침"으로 다시 분류한다.
- **대상 밖:** 대상 문단이 아닌 곳이다. F절의 사용자 목록에 옮긴다.

## 두 번째 회차

"고침"이 하나라도 있었으면, 고친 본문으로 `cold-read/text.md`를 다시 만들고 **새 에이전트**에게 같은 지시문을 보낸다(회차 2). 첫 회차의 보고는 주지 않는다. 회차 2의 걸린 곳도 같은 표에 더한다. 회차는 2에서 멈춘다. 회차 2에서 새로 나온 "고침"은 고치되, 세 번째 회차는 하지 않고 F절에 "회차 2 이후 고침, 다시 읽히지 않음"으로 적는다.

## 새 에이전트를 띄울 수 없는 환경

멈추고 사용자에게 알린다. 작성자가 대신 차가운 독자 역할을 하지 않는다.
