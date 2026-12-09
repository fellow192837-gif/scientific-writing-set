---
name: presentation-review-loop
description: Use when a Korean academic presentation (HTML deck + Korean spoken script) has a draft and needs review before delivery, after any edit to its screens or script, or before sending a deck or PDF to the user. Runs the listener roles (questioner, mixed audience, methods critic, interpretation check), the accuracy check, re-review after every fix, and the PDF rendering check.
---

# 발표 검토 흐름

**발표는 들으며 따라가는 것이다.** 그래서 검토자는 독자가 아니라 청자다. 장 순서대로 한 장씩만 듣고, 앞 장으로 돌아가거나 다음 장을 미리 보지 못한다. 장이 끝날 때마다 적은 메모만 들고 다음 장으로 간다.

## 0. 입력 계약: text.txt

덱 생성기가 무엇이든, 검토 전에 장마다 화면 글과 말을 담은 `text.txt`를 만든다.

```
=== 1장 ===
화면:
(화면에 보이는 글. 그림은 [그림: 무엇을 보여 주는지])
말: (그 장에서 하는 말 전체)
```

- 그림은 alt 글이나 한 줄 설명으로 바꿔 적는다. 청자는 그림을 그 설명으로만 본다.
- 백업 덱도 같은 형식으로 따로 만든다(`backup_text.txt`).
- 실행 폴더는 덱 옆에 `review/<회차>/`로 둔다. 회차는 `r1`, `r2`처럼 매긴다.

## 1. 청자 네 역할 (`listener` 에이전트)

| 역할 | 장마다 하는 일 | 끝에 내는 것 | 백업 대조 |
|---|---|---|---|
| (a) 질문자 | 궁금해진 곳을 메모 | 질문 목록(우선순위 순) | 백업 장으로 답이 되는지 |
| (b) 청중 셋 | 학부생·임상 대학원생·교수 각각, 따라가지 못하게 된 곳 | 사람마다 놓친 지점과 그 뒤 영향 | - |
| (c) 반박자 | 반박할 곳을 모음 | 반박 목록(강한 순) | 백업 장이 반박에 답이 되는지 |
| (d) 해석 전달 | 이 연구가 무엇을 말하는지 장마다 갱신 | "이 연구가 말한 것" 한 문장 | - |

**실행 순서 (역할마다 장 수만큼 호출):**

```bash
S=<plugin>/skills/presentation-review-loop/scripts
python $S/listener_feed.py split text.txt review/r1 --audience "학과 콜로키움, 학부생~교수, 15분"
python $S/listener_feed.py prompt review/r1 --role d --slide 1   # 출력 전체를 listener 에이전트의 프롬프트로
# 에이전트가 review/r1/d/01.md를 쓰면 다음 장
python $S/listener_feed.py prompt review/r1 --role d --slide 2
...
python $S/listener_feed.py prompt review/r1 --role d --stage end
python $S/listener_feed.py prompt review/r1 --role a --stage backup --backup backup_text.txt   # (a)·(c)만
python $S/listener_feed.py status review/r1
```

- **장마다 새 에이전트를 띄운다.** 같은 에이전트에 이어서 보내면 앞 장 원문이 맥락에 남는다. 그러면 청자 조건이 깨진다.
- 네 역할은 서로 독립이므로, 같은 장 번호의 네 호출을 한 메시지에서 병렬로 보낸다.
- 프롬프트는 스크립트 출력을 그대로 넘긴다. 내 생각, 앞 회차 결과, 해석 틀은 덧붙이지 않는다.
- `--audience`에는 행사·청중·길이만 쓴다. 연구 내용은 쓰지 않는다.
- 장이 많아 비용이 크면, 역할별로 모델을 낮출 수 있다(Agent 호출의 `model`). (d)와 (c)는 낮추지 않는다.

## 2. 정확성 검토 (`presentation-accuracy` 에이전트)

말과 화면의 문장을 모두 근거 파일과 대조한다. 근거 파일은 원고, 결과 표, 분석 보고서, 결정 기록이다. 호출할 때는 `text.txt`, 근거 파일 경로, 출력 경로를 준다. 청자 검토와 병렬로 돌려도 된다.

scientific-writing-set 플러그인의 `accuracy-reviewer`를 써도 된다. 그때는 `text.txt`를 문장 번호를 붙인 `check/text.md`로 바꿔 넘긴다.

## 3. 결과 모으기와 고치기

`review/<회차>/summary.md`에 다음을 모은다.

1. (d)의 한 문장을 정한 해석 틀(`frame.md`)과 나란히 놓는다. 어긋나면 그 장이 어디인지 메모에서 찾는다.
2. (b)에서 둘 이상이 놓친 장을 찾는다.
3. 정확성 검토에서 "틀림"이 나온 문장을 모은다.
4. (a)·(c)의 질문 가운데 백업으로 답이 안 된 것을 모은다. 이것은 `backup-qa-deck`으로 넘긴다.

**고칠 때 지키는 것:**
- 고치는 방향은 `presentation-depth`가 정한다. 청자가 "설명이 부족하다"고 해도 방법 설명을 덧붙이지 않는다. 그 설명이 다음 장을 따라가는 데 필요할 때만 넣고, 아니면 백업으로 보낸다.
- 검토 의견이 사용자·지도교수가 정한 해석 틀과 어긋나면 고치지 않는다. 한 줄로 알리고 판단은 사용자에게 둔다(`presentation-variants` 참고).
- 사용자가 직접 고친 문장은 보호한다. 바꿔야 하면 이유와 제안을 먼저 보인다.

## 4. 고친 뒤 재검토 (회차 한도 없음)

**고친 판은 매번 다시 검토한다.** "적용했으니 끝"으로 넘기지 않는다.

| 고친 것 | 다시 돌릴 것 |
|---|---|
| 수치·유의·범위·출처가 든 문장 | 정확성 검토(바뀐 장만) |
| 장 순서, 장 첫 문장, 개념이 처음 나오는 곳 | 청자 (b)·(d)(덱 전체, 새 회차) |
| 해석·결론 장 | 청자 (d)와 (c)(덱 전체) |
| 백업 장 | (a)·(c)의 backup 단계만 |

새 회차 폴더(`r2`, `r3` …)에 돌리고, `summary.md`에 앞 회차에서 해결된 것과 남은 것을 적는다. 지적이 더 줄지 않고 같은 곳을 맴돌면 멈추고 사용자에게 남은 것을 보인다.

## 5. PDF 렌더링 확인 (넘기기 전 마지막)

```bash
python $S/render_pdf.py deck.html --show-fragments
```

- 페이지 수가 HTML의 장 수와 같은지 확인한다. 다르면 넘친 장이 있거나 인쇄 CSS가 없는 것이다.
- "bottom edge" 경고가 난 장은 글이 잘렸는지 접촉 시트(`*.contact.png`)를 열어 눈으로 본다.
- 한글 글꼴이 대체 글꼴로 바뀌지 않았는지 접촉 시트에서 본다.
- PDF와 접촉 시트를 확인한 뒤에만 사용자에게 넘긴다. 확인하지 못한 것이 있으면 그렇다고 적는다.
