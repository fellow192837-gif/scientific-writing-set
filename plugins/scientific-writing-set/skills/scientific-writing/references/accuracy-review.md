# 정확성 검토

작성자와 차가운 독자는 문장이 읽히는지를 본다. 정확성 검토는 문장이 실행된 절차와 같은지를 본다. 이 연구의 근거 파일을 읽을 수 있는 새 에이전트가 문장마다 대조한다.

시험 a1(2026-10-31)에서, 오류 넷을 심은 가안을 받은 실행 셋은 모두 숫자·범위 오류 셋을 잡았다. 그러나 계산에 쓴 값의 이름이 틀린 구("correlation of their means and covariances", 실제는 평균·분산·성분 간 상관)는 셋 다 남겼다. 이유는 같았다: "그 세부는 보충자료로 보내기로 했다."

시험 a2(2026-11-02)에서, 사실은 맞고 인용만 틀린 문장 둘(다른 모형·다른 도구를 기술한 논문을 인용)을 받은 기준선 검토는 "인용을 뒷받침하는 사실 행이 없다, 참고문헌에서 확인하라"고만 하고 틀렸다고 판정하지 않았다. 인용 문헌을 근거에 넣고 인용 항목을 더한 지시문은 둘 다 원문 쪽과 인용으로 잡았다. 원고 2.4의 "stochastic variational Bayesian inference (Vidaurre et al., 2018)"도 같은 종류다(인용 논문은 다른 도구 HMM-MAR의 절차).

## 규칙: 인용은 그 문헌이 실제로 기술한 것에만 붙인다

인용한 문헌이 문장이 귀속하는 절차·모형·소프트웨어·주장을 직접 기술해야 한다. 문장의 사실이 맞아도, 인용 문헌이 다른 도구나 다른 절차를 기술하면 부정확이다. 인용 문헌의 PDF(또는 SHA가 맞는 원문 저장본)를 검토 근거에 넣는다.

## 규칙: 보충 배정은 생략만 허락한다

보충자료로 보낸 세부는 본문에서 빼도 된다. 그러나 본문에 남긴 이름·구성·대상·범위는 실행과 같아야 한다. 세부를 보충으로 보냈다면, 본문은 구성을 주장하지 않는 이름(예: "state signatures")을 쓰거나 실제 구성을 쓴다. 틀린 구성을 쓰지 않는다.

## 검토할 본문

- 범위: 이번에 쓴 문단 전체. C2절에서 고친 뒤의 판이다.
- 파일: 작업 폴더의 `check/text.md`. 문단마다 문장 번호(S1, S2 …)를 붙인다.

## 보내는 지시문

새 에이전트를 띄우고 아래를 그대로 보낸다. 대괄호만 채운다.

```text
You are an accuracy reviewer for [대상: e.g., three Methods paragraphs] of [논문 분야]. Check only whether each sentence states what was actually done and whether each citation supports what the sentence attributes to it. Do not judge style.

Read [check/text.md의 절대 경로]. Evidence (read only): the fact store [사실 저장본 경로], the briefs [brief 경로들], the code, configuration files and saved outputs they cite [근거 폴더 경로들], and the cited sources [인용 문헌 PDF 경로 또는 원문 저장본 경로].

For every sentence, check each of these against the evidence itself (the code, configuration or saved output), not only against the fact store or the briefs:
- every number, unit and threshold, including whether a bound is inclusive or exclusive;
- every noun phrase that names an input, a computed quantity or its parts (what exactly was correlated, averaged, matched, thresholded);
- the scope of each step (which participants, atlases, models or values of a parameter it applied to);
- the order of steps implied by the sentence;
- every citation: open the cited source and check that it describes what the sentence attributes to it — the same procedure, model, software or claim (at the cited page if one is given). Quote the supporting passage with its printed page, or state that it is absent. A citation to a source that describes a different tool, a different model or a different procedure is inaccurate even when the facts in the sentence are correct.

A detail assigned to the supplement may be omitted from the text, but a name or list that the text does give must match what was executed. When you suggest a fix, prefer a name that does not claim a composition (e.g. "24 head-motion terms") over enumerating the composition in the main text.

Write a table to [check/accuracy-<회차>.md의 절대 경로] with one row per checked item: sentence number | phrase or citation (verbatim) | what was executed (file:line or saved value) or what the source says (page, quote) | verdict (accurate / inaccurate / citation does not support / omits something a reader needs) | what a reader would reconstruct instead. Also list any place where the fact store or a brief itself disagrees with the evidence. Do not modify or delete any other file.
```

## 받은 보고를 나누기 (draft.md C3절)

| 회차 | S | 구 | 판정 | 근거 | 처리 |
|---|---|---|---|---|---|

- **부정확:** 고친다. 고친 S번호를 "처리"에 적고 B절을 다시 만든다.
- **인용이 뒷받침하지 않음:** 그 절차를 실제로 기술한 문헌으로 인용을 바꾸거나(원문 쪽 확인 뒤), 그런 문헌이 없으면 인용을 빼고 실행 근거(소프트웨어·설정)로 서술한다. 고친 S번호를 적는다.
- **필요한 것을 빠뜨림:** 저자 결정과 정보 배치 안에서 넣을 수 있으면 넣는다. 넣으려면 배치를 바꿔야 하면 F절에 옮긴다.
- **저장본·brief가 근거와 다름:** 근거를 따른다. 해당 행을 F절에 적고, 저장본 수정은 사용자 승인 뒤에 한다.

## 두 번째 회차

부정확이나 빠뜨림을 고쳤으면 고친 문장만 `check/text.md`로 다시 만들어 새 에이전트에게 같은 지시문을 보낸다. 회차는 2에서 멈춘다. 회차 2 뒤에 고친 문장은 F절에 "정확성 회차 2 이후 고침, 다시 검토되지 않음"으로 적는다.

## 새 에이전트를 띄울 수 없는 환경

멈추고 사용자에게 알린다. 작성자가 대신 검토하지 않는다.
