---
name: scientific-writing
description: Coordinates the drafting of scientific manuscript text one unit at a time: sets up the work folder, runs section map, paragraph brief, draft, cold-reader and accuracy checks, and delivers a draft whose every sentence traces to evidence. Use when drafting, revising, or reviewing scientific manuscript text — Methods, Results, Introduction, Discussion, abstracts, figure or table text — especially when the text must match the writing of reference or lab papers.
---

# Scientific Writing

## 목표

사용자가 고쳐서 초안을 완성하거나, 수준 미달이라고 판정할 수 있는 **가안**을 만든다. 가안의 모든 문장은 두 가지로 추적된다. 하나는 근거(실행 코드·설정·저장 출력·원자료·날짜 있는 저자 결정)이고, 다른 하나는 대응 원문의 문장 관찰이다. 추적되지 않는 문장은 가안에 들어갈 수 없다. 글맛의 최종 판정은 사용자가 한다.

## 작업 폴더와 산출물

작업 단위는 사용자가 지정한 절이나 문단이다. 단위마다 작업 폴더를 하나 만든다. 사용자가 위치를 정하지 않았으면 원고 파일 옆에 `writing-work/<YYYY-MM-DD>_<절-문단>/`을 만든다.

| 파일 | 만드는 단계 | 형식 |
|---|---|---|
| `section-map.md` | 0단계 (절마다 한 번) | [절 지도 형식](../structuring-scientific-prose/references/section-map-template.md) |
| `brief.md` | 1–2단계 | [brief 형식](../structuring-scientific-prose/references/brief-template.md) |
| `draft.md` | 3단계 | [draft 형식](references/reading-while-writing.md) |
| `cold-read/` | 3단계 C2절에서, 서술을 마친 직후 읽는다 | [차가운 독자](references/cold-reader.md) |
| `check/accuracy-<회차>.md` | 3단계 C3절에서, 차가운 독자 지적을 고친 직후 읽는다 | [정확성 검토](references/accuracy-review.md) |

두 검토는 이 플러그인의 에이전트 `scientific-writing-set:cold-reader`, `scientific-writing-set:accuracy-reviewer`로 돌린다. 지시문은 위 참조 파일과 같다. 에이전트가 없는 환경에서는 참조 파일의 지시문을 그대로 하위 에이전트에 준다.

서술 스킬(writing-methods-sections, writing-results-sections, chaining-evidence)은 이 스킬의 `references/`를 함께 쓴다. 다섯 스킬은 한 세트로 설치한다.

원고 파일(Word, 볼트 정본)은 사용자가 가안을 승인한 뒤에만 고친다.

## 단계와 넘어가는 조건

| 단계 | 담당 | 끝나면 있어야 하는 것 | 다음 단계로 가는 조건 |
|---|---|---|---|
| 0 절 지도 | structuring-scientific-prose | `section-map.md` 0–6절 | 대상이 절 전체이거나 대상 문단의 절에 `section-map.md`가 없을 때 수행한다. 그 형식의 완료 조건을 모두 충족한다. 사용자가 절 지도만 요청했으면 4단계로 가서 지도를 전달한다 |
| 1 범위 | 이 스킬 | `brief.md`의 0절: 대상 문단 원문, 앞뒤 문단, 저자 결정 원문, **지정 원문 목록** | 지정 원문 목록을 사용자가 정했거나 승인했다 |
| 2 분석 | structuring-scientific-prose | `brief.md` 1–7절 | 그 스킬의 완료 조건을 모두 충족한다 |
| 3 서술 | writing-methods-sections / writing-results-sections / chaining-evidence | `draft.md` A–F절 | 그 스킬의 완료 조건을 모두 충족한다 |
| 4 전달 | 이 스킬 | 사용자에게 보낸 깨끗한 가안, 걸린 곳 목록, 미확인 목록 | — |

**지정 원문 목록:** 사용자가 이 단위의 비교 문헌과 절을 지정했으면 그대로 쓴다. 지정이 없으면 후보(논문, 절, 쪽, 고른 이유)를 0절에 적고 사용자에게 확인받는다. 사용자가 확인 없이 진행하라고 했으면, 0절에 그 사실과 날짜를 적고 진행한다.

## 단계를 줄일 수 있는 경우는 셋뿐이다

1. **사용자가 바꿀 문구를 정확히 지정한 국소 교정**(단어나 구 하나): 3단계만 수행하고, `draft.md`에는 D절(의미 대조)만 쓴다.
2. **`brief.md`가 이미 있고, 7절(근거 상태 기록)에 적힌 파일 수정 시각과 저자 결정 이후 바뀐 것이 없다:** 2단계를 재사용한다. 1단계에서 대상 문단이 바뀌었는지만 확인한다.

3. **사용자가 문단 하나를 지정하고, 그 문단의 역할과 앞뒤 문단을 정해 주었다:** 0단계(절 지도)를 건너뛴다. `brief.md` 0절에 그 지정을 원문 그대로 적는다.

이 밖의 이유로는 단계를 줄이지 않는다.

## 멈춤 신호

다음 중 하나라도 해당하면 멈추고 빠진 단계로 돌아간다.

- `brief.md` 없이 가안 문장을 쓰기 시작했다.
- 절의 `section-map.md` 없이 문단 `brief.md`를 만들기 시작했다.
- 저장본의 SHA-256이나 근거 파일 기록을 확인하지 않고 행을 옮겼다.
- 원문 대신 요약 노트나 이전 비교 노트를 근거로 연결 관찰을 적었다.
- `draft.md`의 문장에 정보ID가 없다.
- 사용자가 문구를 지정하지 않았는데 "작은 수정"이라며 단계를 줄였다.
- 완료 조건을 확인하지 않고 "끝났다"고 보고하려 한다.

| 떠오르는 생각 | 실제 |
|---|---|
| "스킬이 모든 논문을 다 읽지 말라고 했다" | 읽을 범위는 지정 원문 목록이 정한다. 목록에 있는 문단은 전부, 문장마다 분석한다. |
| "명세는 머릿속에 있다" | 파일이 없으면 명세도 없다. 서술 단계도 사용자도 확인할 수 없다. |
| "토큰을 아껴야 한다" | 아끼는 길은 위 재사용 조건 2와 structuring-scientific-prose의 저장본이다. 단계를 빼는 것이 아니다. |
| "다른 에이전트의 분석 노트가 있다" | 노트는 찾는 단서다. 원문과 대조해 `brief.md`로 옮긴다. |
| "분석과 서술을 내가 다 하니 파일이 필요 없다" | 한 에이전트가 해도 `brief.md`를 먼저 완성하고, 서술은 그 파일과 원문만 보고 한다. |
| "긴 세션이라 빨리 끝내야 한다" | 세션 길이는 단계를 줄일 이유가 아니다. |
| "그 세부는 보충자료로 보냈으니 본문 구는 대략 맞으면 된다" | 보충 배정은 생략만 허락한다. 본문에 남긴 이름·구성·범위는 실행과 같아야 한다. 정확성 검토(draft.md C3절)가 이것을 확인한다. |

## 모든 단계에 걸리는 원칙

- **앞선 글이 만든 합의는 다시 쓰지 않는다.** 각 사실은 `brief.md` 정보표의 "주된 위치" 한 곳에만 쓴다. 서론이 아직 없어도, 서론이 맡을 이유는 Methods와 Results에 쓰지 않는다.
- **근거:** 실행 코드·설정·저장 출력·원자료·날짜 있는 저자 결정만 근거로 삼는다. 기존 초안과 검토 메모는 찾는 단서일 뿐이다. 새 분석은 승인 없이 하지 않는다.
- **한 일만 쓴다:** 수행한 처리와 그 적용 범위를 쓴다. 하지 않은 처리를 부정문으로 쓰지 않는다("… was not applied", "without …", "no … was performed"). 과학 논문은 이렇게 쓰지 않는다.
- **저자의 말:** 저자의 논지·용어·결정은 그대로 쓴다. 의미를 바꾸는 제안은 노트에 따로 적는다.
- **판정:** 정확성 검토와 서술 검토를 나눈다. 선행문헌 유사성 점수나 LLM의 글맛 점수는 매기지 않는다.

## 작업 기록

작업 실패는 원고 결함과 따로, **계기 → 관찰 → 영향 → 수정 가설 → 시험/미시험**으로 남긴다. 사용자가 직접 고친 문장은 원문 → 사용자 수정 → 이유로 기록하고, 검토자의 제안과 구분한다. 원고·스킬 변경과 커밋은 사용자 권한을 따른다.
