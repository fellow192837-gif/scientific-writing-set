# 차가운 독자

글을 쓴 쪽은 내용을 알고 있어서, 독자가 어디서 걸리는지 스스로 읽어서는 잘 찾지 못한다. 차가운 독자는 이 연구를 모르고 본문만 받은 새 에이전트다. 독자로 한 번 읽고, 걸린 곳의 위치와 그때의 독자 상태만 보고한다.

작성자가 자기 문단을 다시 읽으면 걸린 곳을 몇 곳 찾지만, 같은 가안을 처음 읽는 독자는 작성자가 못 본 곳을 꾸준히 더 찾는다. 그래서 이 읽기는 작성자가 아니라 새 에이전트가 한다.

## 읽힐 본문

- 범위: 대상 문단이 속한 절의 첫 문단부터 대상 문단까지, 그리고 뒤 문단 전체.
- 파일: 작업 폴더의 `cold-read/text.md`. 절 제목과 문단만 둔다. 정보ID, 주석, 표시, 작업 메모는 모두 뺀다.
- 앞선 절: 원고에서 이 절보다 앞에 오는 절 가운데 이미 써 둔 것이 있으면(예: Results를 읽힐 때의 Methods) 그 본문을 `cold-read/prior.md`에 같은 방식으로 둔다. 독자는 앞 절을 읽고 온 사람이다. 앞 절 본문 없이 "Methods는 읽었다고 치라"고만 하면, 독자는 앞 절이 이미 말한 뜻을 다시 쓴 문장을 알아볼 수 없다. 앞 절이 아직 없으면 이 파일을 두지 않는다.

## 보내는 지시문

새 에이전트(subagent)를 띄우고 아래를 그대로 보낸다. 대괄호만 채운다. 다른 파일이나 배경 설명은 주지 않는다.

```text
You are a reader of [학술지 분야, 예: a neuroimaging journal]. You know [분야의 일반 방법, 예: fMRI methods] in general, but you have never seen this study and you have no notes about it.

[앞선 절이 있을 때만: First read [cold-read/prior.md의 절대 경로] once. It holds the earlier sections of the same manuscript, which you have already read. Do not report catches for it.]

Read [cold-read/text.md의 절대 경로] once, from the first sentence to the last, the way a reader reads: one sentence at a time, keeping in mind what the earlier sentences gave you and what you expect next. Do not open any other file.

Every time your reading catches, stop and note it:
- location (paragraph number, sentence number),
- type: 연결 (you could not tell what a sentence starts from or what a word refers to), 호흡 (a sentence piles up separate claims, long brackets or chained modifiers), 어휘 (the meaning is clear but the word combination is not how the field says it, or a modifier leaves its scope vague, e.g. you cannot tell whether a property is shared or held by each item), 중복 (you were told something you already knew from earlier in the text, or from the earlier sections when they were given: the same meaning counts even when the words differ, and this includes a sentence that only announces an analysis or comparison the earlier section already described, even if a table or figure pointer is attached; for a catch against the earlier sections, quote the earlier sentence, say whether the whole sentence or only a phrase repeats it, and say what the sentence still tells you that the earlier section did not, such as a result, a number, or a table or figure pointer, or "nothing"), 군더더기 (a word or bracketed detail that adds nothing the reader needs here, e.g. "together", "respectively" without a list, an enumeration of a standard set; a modifier that makes scope explicit, such as "distinct", "each" or "its own", is not 군더더기),
- what you were holding and what you expected at that point, and what happened instead.

Report only where reading catches. Do not score the text and do not rewrite it.

Write your notes to [cold-read/read-<회차>.md의 절대 경로]. Do not modify or delete any other file.
```

## 받은 보고를 나누기 (draft.md C2절)

보고의 걸린 곳마다 한 행을 둔다. 대상 문단 밖의 걸린 곳도 적는다.

| 회차 | 위치 | 종류 | 독자가 들고 있던 것 → 기대한 것 → 실제 | 분류 | 처리 |
|---|---|---|---|---|---|

분류는 일곱 중 하나다.

- **앞 절과 겹침:** 독자가 앞선 절(`prior.md`)이 이미 말한 뜻을 다시 들었다고 적었다. 독자가 적은 "앞 절에 없던 것"으로 가른다. (1) 문장 전체가 겹치고 남는 것이 "nothing"이거나 표·그림 인용뿐이면 문장을 빼고, 인용은 그 표·그림의 값이 처음 나오는 문장으로 옮긴다. (2) 구 하나가 겹치면, 그 구가 범위·분모·대상을 정해 문장이 성립하는 데 필요한지 본다. 필요하면 두고 "처리"에 이유를 적는다. 필요 없으면 뺀다. (3) 같은 절 말뭉치의 모델 문단이 같은 자리에 같은 장치(표 안내 첫 문장, 범위 문두)를 쓰면 두고, 말뭉치 문단·문장ID를 적는다. 분석을 다시 소개하는 여는 문장과 지표의 정의를 다시 푸는 구절은 말뭉치에 있더라도 앞 절이 같은 말을 했으면 (1)·(2)로 본다. 뺀 문장과 구는 지우지 않고 선택 지점 절에 원문대로 남긴다.

- **인용, 설명 안 함:** 독자가 분야 표준 용어·지표·방법의 뜻을 물었다(예: "이 지표가 무엇을 재는가", "이 방법이 무엇인가"). 분야 표준이라는 근거는 같은 절 말뭉치가 그것을 이름과 인용만으로 쓰는 것이다(말뭉치 문단·문장ID). 설명을 더하지 않는다. 첫 언급에 이름과 정의 원전 인용이 붙어 있는지만 본다. 인용이 없으면 인용을 붙이고(그 문장은 C3절 정확성 검토로), 있으면 그대로 둔다. "처리"에 말뭉치 ID와 인용을 적는다. 설명을 더하는 "고침"이 아니므로 수렴을 막지 않는다. 우리 원고가 새로 정의한 지표나 분야 표준과 다르게 쓴 지표는 여기에 넣지 않고 따로 판단한다.
- **유지(지도 검토):** C1절의 세 "바꾸지 않을 것" 목록(문단·문장·단어) 중 어디에든 든 곳이 목록의 이유와 같은 이유로 걸렸다. 고치지 않고 "처리"에 수준·회차·목록 항목을 적는다. "고침"이 아니므로 수렴을 막지 않는다. 독자가 문장이 무엇을 받는지, 무엇을 가리키는지 알 수 없었다는 연결 지적은 목록에 있어도 따로 판단한다. "바꾸지 않을 것" 목록은 차가운 독자에게 주지 않는다([지도 검토](supervisor-review.md)).
- **고침:** 저자 결정과 정보표 안에서 고칠 수 있다. A절의 해당 블록을 고치고 B절을 다시 만든다. "처리"에 고친 S번호를 적는다.
- **저자 결정과 부딪힘:** 고치려면 0절의 저자 결정이나 정보 배치를 바꿔야 한다. 고치지 않고 F절의 사용자 목록에 그대로 옮긴다. "처리"에 부딪히는 결정 번호를 적는다.
- **근거 대조:** 독자가 사실 자체를 의심했다(예: 수치가 맞지 않아 보인다). 정보표와 근거로 확인하고, 결과를 "처리"에 적는다. 사실이 맞는데 오해를 부르면 "고침"으로 다시 분류한다.
- **대상 밖:** 대상 문단이 아닌 곳이다. F절의 사용자 목록에 옮긴다.

## 고친 뒤 다시 읽히기

고친 문단은 다시 읽히기 전까지 가안에 들어갈 수 없다. 회차에 상한을 두지 않고, 수렴할 때까지 돈다.

- **다음 회차:** "고침"이 하나라도 있었으면, 고친 본문으로 `cold-read/text.md`를 다시 만들고 **새 에이전트**에게 같은 지시문을 보낸다(`cold-read/read-<다음 회차>.md`). 범위는 처음과 같다. 앞 회차의 보고는 주지 않는다. 새 회차의 걸린 곳도 같은 표에 더한다.
- **정확성 검토로 넘김:** 이번 회차에서 고친 문장은 정확성 검토를 다시 거친다([정확성 검토](accuracy-review.md)의 "고친 뒤 다시 검토하기"). 반대로 정확성 검토에서 고친 문장이 있는 문단은 이 읽기로 돌아온다.
- **어디서 온 고침이든 같다:** 정확성 검토로 고친 문단, 사용자가 선택 지점에서 고른 판이 들어간 문단, 전달 뒤 사용자가 준 수정점을 적용한 문단도 모두 다시 읽힌다.
- **수렴 (멈추는 조건):** 새 회차 보고에 "고침"으로 분류할 새 걸린 곳이 없으면 멈춘다. 앞 회차와 같은 지적(같은 위치, 같은 종류, 같은 이유)이 되풀이될 뿐이고 그 지적을 이미 처리했으면(고침 뒤에도 남은 것은 유지와 이유, 또는 "저자 결정과 부딪힘"), 새 지적이 아니다. "처리"에 앞 회차의 행을 가리키고 멈춘다.
- **지도 검토로 되돌림:** 세 회차 이어 새 "고침"이 나오면, 다음 회차 전에 그 세 회차에서 가장 많이 걸린 종류에 맞는 지도 검토 수준(연결·중복 → 문단, 호흡 → 문장, 어휘·군더더기 → 단어)을 다시 돌려 남은 지적 가운데 다시 돌 가치가 있는 것과 둘 것을 가린다([지도 검토](supervisor-review.md)의 "언제 돌리나").
- **엇갈림:** 같은 곳을 두 회차 이어 고쳤는데 고칠 때마다 새로 걸리면, 더 돌지 않고 그 곳의 판들을 선택 지점 절에 올려 사용자에게 묻는다.

## 메시지 재구성 시험 (원고 전체가 있을 때)

핵심 메시지(`paper-frame.md` 0-1절)는 원고에 문장으로 쓰지 않으므로, 독자가 근거와 결과를 따라가 스스로 닿는지를 따로 시험한다. 서론부터 고찰까지(초록이 있으면 초록 포함) 쓴 판이 생기면, 그리고 그 뒤 절 단위 고침이 들어갈 때마다 한 번 돌린다.

- 파일: 원고 폴더 옆 작업 폴더의 `message-test/text.md`. 제목과 본문만 둔다. 핵심 메시지, 논문 틀, 작업 메모는 주지 않는다.
- **새 에이전트**(`scientific-writing-set:cold-reader`, 메시지 재구성 모드)에게 아래를 보낸다. 대괄호만 채운다.

```text
You are a reader of [학술지 분야]. You have never seen this study. Read [message-test/text.md의 절대 경로] once, start to finish. Do not open any other file.

Then write, without rereading: (1) in at most two sentences, what this paper leads you to conclude; (2) for each section, one line on what it contributed to that conclusion (or "nothing I could use"); (3) any sentence that told you the conclusion outright instead of letting you reach it, quoted with its location; (4) any point where you concluded more than the evidence shown supported, and why.

Write to [message-test/read-<회차>.md의 절대 경로]. Do not modify or delete any other file.
```

받은 보고를 0-1절과 맞대 `message-test/compare-<회차>.md`에 적는다.

| 고리 | 0-1절의 주장 조각 | 독자가 그 절에서 얻은 것 | 판정 (닿음 / 약함 / 없음 / 넘침) | 처리 |
|---|---|---|---|---|

- **닿음:** 독자의 (1)·(2)가 그 고리를 담았다.
- **약함·없음:** 그 절이 고리를 보여 주지 못했다. 근거가 본문에 있는지, 표·그림으로만 갔는지, 다른 내용에 묻혔는지 본다. 고치는 일은 자리(문장·표·그림)와 순서, 그 절의 절 지도 안에서 한다. 논문 틀 2절의 판정(보충·생략)은 바꾸지 않는다. 보충·생략 항목을 본문으로 올려야 고리가 선다면 저자 질문으로 올린다. 메시지 문장을 더해서 고치지 않는다.
- **넘침:** 독자가 근거보다 센 결론을 냈거나 (3)에서 선언 문장을 짚었다. 그 문장을 근거가 허락하는 세기로 고치거나 뺀다.
- 고친 문장과 문단은 정확성 검토와 차가운 독자를 다시 거친다. 시험은 고친 판으로 새 에이전트에게 다시 돌린다. 모든 고리가 "닿음"이고 넘침이 없으면 멈춘다. 같은 고리가 두 회차 이어 약함·없음·넘침이면 더 돌지 않고 저자에게 묻는다(메시지를 줄일지, 근거를 본문으로 올릴지, 세기를 낮출지). 절 단위 고침 뒤에 다시 돌릴 때도 이 회차 수를 이어서 센다.
- 얼마나 은근하게 드러나는지의 최종 판정은 저자가 한다. 이 시험은 판정의 재료다.

## 새 에이전트를 띄울 수 없는 환경

멈추고 사용자에게 알린다. 작성자가 대신 차가운 독자 역할을 하지 않는다.
