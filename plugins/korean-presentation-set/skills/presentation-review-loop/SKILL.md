---
name: presentation-review-loop
description: Use when a Korean academic presentation (PPTX or HTML deck + Korean spoken script) has a draft and needs review before delivery, after any edit to its screens or script, or before sending a deck or PDF to the user. Extracts each slide as text plus projected image, runs the listener roles (questioner, mixed audience, methods critic, interpretation check) and the accuracy check, sorts findings into deck fixes, backup questions and questions needing new analysis, re-reviews after every fix with round-by-round tracking, and checks the PDF rendering.
---

# 발표 검토 흐름

**발표는 들으며 따라가는 것이다.** 그래서 검토자는 독자가 아니라 청자다. 청자는 투사된 화면과 그 장의 말을 장 순서대로 한 장씩만 받는다. 앞 장으로 돌아가거나 다음 장을 미리 보지 못하고, 장마다 적은 메모만 들고 다음 장으로 간다.

스크립트는 이 스킬 폴더의 `scripts/`에 있다. 아래 명령의 `$S`가 그 폴더다.

## 0. 시작 전: frame.md와 장 추출

**frame.md.** 덱 폴더에 `frame.md`가 있는지 본다. 없으면 `presentation-variants`의 양식으로 쓰고 사용자에게 확인받는다. 검토에 쓰는 곳은 "정한 해석" 절과 "유의 기준" 절이다.

**장 추출.** 매 회차, 검토할 판에서 다시 뽑는다.

```bash
python $S/extract_deck.py deck.pptx script.md review/rev1/main --audience "학과 콜로키움, 학부생~교수, 15분"
python $S/extract_deck.py backup.pptx backup_script.md review/rev1/backup --label B
```

- 덱은 PPTX가 기본이고 HTML도 받는다.
- 원고 md는 `## `로 시작하는 줄 하나가 한 장이다(덱 순서대로). PPTX는 원고 md를 빼면 발표자 노트를 그 장의 말로 쓴다. 덱 장 수와 원고의 `## ` 수가 다르다는 경고가 나오면 말이 다른 장에 붙은 것이므로, 원고를 맞추거나 노트로 다시 뽑는다.
- PPTX의 숨긴 장은 뺀다. 장 번호는 숨긴 장을 빼고 센다.
- 장마다 `NN.txt`(화면 글+말)와 `NN.png`(투사 화면)가 생긴다. 화면 글은 PPTX의 도형이나 HTML 파서에서 뽑는다. HTML을 정규식으로 뽑으면 `<`나 `&nbsp;`가 깨져, 정확성 검토가 없는 오류를 보고한다.
- **그림은 필수다.** 그림과 말이 어긋나는 곳(색, 개수, 범례)은 그림을 본 청자만 잡는다. 글만 있는 `text.txt`(`listener_feed.py split`)는 그림을 만들 수 없을 때만 쓰고, 그 사실을 요약에 적는다.
- 추출 끝의 PDF 검사에서 쪽 수가 안 맞거나 "bottom edge" 경고가 나오면, 검토 전에 먼저 본다.
- `--audience`에는 행사·청중·길이만 쓴다. 연구 내용은 쓰지 않는다.

## 1. 청자 네 역할 (`listener` 에이전트)

| 역할 | 장마다 | 끝에 | 백업 대조 |
|---|---|---|---|
| (a) 질문자 | 궁금해진 곳 | 질문 목록 + "답하려면" | 질문 대조 표 + 백업 장 직답 판정 |
| (b) 청중 셋 | 학부생·임상 대학원생·교수 각각 놓친 곳 | 사람마다 놓친 지점과 그 뒤 영향 | - |
| (c) 반박자 | 반박할 곳 | 반박 목록 + "답하려면" | 질문 대조 표 + 백업 장 직답 판정 |
| (d) 해석 전달 | "이 연구가 말한 것" 갱신 | 한 문장 | - |

```bash
R=review/rev1
python $S/listener_feed.py prompt $R --deck $R/main --role d --slide 1    # 출력 전체를 listener 프롬프트로
python $S/listener_feed.py prompt $R --deck $R/main --role d --stage end
python $S/listener_feed.py prompt $R --deck $R/main --role a --stage backup --backup $R/backup   # a·c만
python $S/listener_feed.py status $R --deck $R/main
```

- **장마다 새 에이전트를 띄운다.** 같은 에이전트에 이어서 보내면 앞 장 원문이 맥락에 남아 청자 조건이 깨진다. 같은 장 번호의 네 역할은 한 메시지에서 병렬로 보낸다.
- 프롬프트는 스크립트 출력을 그대로 넘긴다. 내 생각, 앞 회차 결과, 해석 틀은 덧붙이지 않는다.
- 비용이 크면 (a)·(b)만 모델을 낮출 수 있다(Agent 호출의 `model`). (c)·(d)는 낮추지 않는다.

## 2. 정확성 검토 (`presentation-accuracy` 에이전트)

청자 검토와 병렬로 돌린다. 줄 것은 다음과 같다: 장 폴더(`main`, `backup`), `frame.md`, 근거 파일 경로, 출력 `$R/accuracy.md`. 2회차부터는 앞 회차 `accuracy.md`도 준다. 그러면 검토자가 앞 회차 지적이 해결됐는지 추적한다.

## 3. 결과 나누기: summary.md

`$R/summary.md`를 쓴다. 맨 앞에는 (d)의 한 문장과 `frame.md`의 정한 해석을 나란히 놓는다. 지적은 다음 다섯 칸으로 나눈다. **한 지적은 한 칸에만 넣는다.**

| 칸 | 들어가는 것 | 다음 행동 |
|---|---|---|
| ① 덱 수정 | 정확성 "틀림"류, 그림-말 어긋남, (b)에서 둘 이상이 놓친 장, (d)가 정한 해석과 다르게 들은 장 | 사용자 승인 뒤 고침 |
| ② 백업 질문 | (a)·(c)의 질문·반박 가운데 발표 안 설명으로 답할 수 있는 것, 백업 대조에서 불만족·부분인 것 | `backup-qa-deck`으로 |
| ③ 틀에 관한 지적 | "정한 해석이 자료를 넘는다", "다른 해석이 낫다" 같은 의견. 청자·검토자 누구에게서 나왔든 | **덱을 고치지 않는다.** ②의 백업 질문 목록에 "예상 질문"으로만 넣는다 |
| ④ 새 분석 필요 | 답하려면 지금 근거 파일에 없는 분석이 있어야 하는 질문 | `$R/needs-analysis.md`에 모아 사용자에게 묻는다. 덱 수정과 섞지 않는다 |
| ⑤ 해결 추적 | 앞 회차 지적의 해결/미해결 | 미해결은 ①로 다시 |

**③의 규칙.** 정한 해석 틀은 사용자와 지도교수가 정한 것이다. 검토 의견, 보충 지표, 내가 분석 중에 찾은 것으로 틀을 낮게 평가하거나 바꾸지 않는다. 틀과 어긋나 보이는 근거가 정한 분석 계획(원고·표)에 있는 것이면, 한 줄로 알리고 판단은 사용자에게 둔다.

**①을 고칠 때.**
- 방향은 `presentation-depth`가 정한다. "설명이 부족하다"는 지적에 방법 설명을 덧붙이지 않는다. 다음 장을 따라가는 데 필요할 때만 넣고, 아니면 ②로 보낸다.
- 사용자가 직접 고친 문장은 보호한다. 바꿔야 하면 이유와 제안을 먼저 보인다.

## 4. 고친 뒤 재검토 (회차 한도 없음)

**고친 판은 매번 새 회차로 다시 검토한다.** "적용했으니 끝"으로 넘기지 않는다. 고친 곳에서 새 문제가 생기는 일이 흔하다.

- 새 회차 폴더(`rev2`, `rev3` …)에서 장을 다시 뽑는다(0절).
- 다시 돌릴 것은 고친 내용에 따라 정한다.

| 고친 것 | 다시 돌릴 것 |
|---|---|
| 수치·유의·범위·출처가 든 문장, 그림 | 정확성 검토(앞 회차 결과를 줌) |
| 장 순서, 장 첫 문장, 개념이 처음 나오는 곳 | 청자 (b)·(d), 덱 전체 |
| 해석·결론 장 | 청자 (c)·(d), 덱 전체 |
| 백업 장 | 정확성 검토 + (a)·(c)의 backup 단계 |

- `review/rounds.md`에 회차마다 한 줄을 남긴다: 회차, 날짜, 무엇을 고쳤는지, 돌린 검토, ①~④의 개수, 해결된 앞 회차 지적 수.
- ①이 0이 되거나, 같은 곳을 맴돌며 줄지 않으면 멈춘다. 남은 것을 사용자에게 보인다.

## 5. PDF 렌더링 확인 (넘기기 전 마지막)

```bash
python $S/render_pdf.py deck.pptx
```

- 페이지 수가 덱의 장 수(숨긴 장 제외)와 같은지 본다.
- "bottom edge" 경고가 난 장은 접촉 시트(`*.contact.png`)나 그 장 PNG를 열어, 글이 잘리거나 꼬리말과 겹치는지 눈으로 본다.
- 한글 글꼴이 대체 글꼴로 바뀌지 않았는지 본다.
- 확인한 뒤에만 넘긴다. 확인하지 못한 것이 있으면 그렇다고 적는다.
