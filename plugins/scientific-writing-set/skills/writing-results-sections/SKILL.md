---
name: writing-results-sections
description: Writes Results prose from a completed brief.md, reporting measured quantities and test results at the strength each test allows and leaving interpretation to the Discussion. Use when drafting or revising Results paragraphs, descriptive profiles, abstract results, or figure and table text.
---

# Writing Results Sections

## 목표

측정한 양과 검정 결과를, 그 검정이 허용하는 강도로 쓴다. 의미와 기전은 Discussion이 맡는다.

## 산출물과 완료 조건

입력은 완료 조건을 충족한 작업 폴더의 `brief.md`다. 산출물은 같은 폴더의 `draft.md`이며, 형식과 완료 조건은 [독자로 읽으며 쓰기](../scientific-writing/references/reading-while-writing.md)를 그대로 따른다. `brief.md`가 없거나 완료 조건을 못 채웠으면 쓰지 않고 structuring-scientific-prose로 돌려보낸다. `brief.md`에 결함이 있으면(근거와 어긋남, 사실 누락) 그 항목만 돌려보내고, 영향받지 않는 문장은 계속 쓴다.

`brief.md`의 정보 선택과 배치를 다시 하지 않는다. 보충자료로 배정된 세부를 본문에 되살리지 않는다. 저자 결정을 새로 만들지 않는다. 아래 규칙은 가안이 `brief.md`를 올바르게 실현했는지 확인하는 기준이다.

## Distinguish descriptions from tests

For adjusted effects identify measure, comparator/direction, estimate/unit, interval, and correction status. Put a changed analytic denominator beside the result once. Do not repeatedly restate the study sample. Report different measures separately when combining them would imply the same estimand or effect.

Describe aggregated profiles with values and explicit comparison sets. “Lowest” requires checking every included unit; it does not imply a significance test. An aggregate estimate does not establish equality of subgroup estimates. Measures on different scales remain distinct quantities and cannot be ranked by raw magnitude or used to invent functional labels.

Use the brief's shared comparison axes to express each selected feature and contrast. Do not rebuild the working table or silently choose another result set. Shared axes do not require equal sentence counts or every cell in prose. Combine items only when each remains identifiable and exceptions are retained. Keep a pattern sentence only when all included items support it and it adds orientation rather than restating the following sentences.

## Sequence the findings

Follow the order of the Methods analysis subsections: the reader expects results in the order the Methods announced the analyses, and each Results paragraph mirrors the structure of its matching Methods paragraph (same measures, same comparison, same correction family). Depart from it only where the paper frame records a corpus reason.

Write numbers and symbols in the reporting format fixed in paper-frame.md section 0-2 from the first draft (what goes in parentheses, where descriptive values, CIs and denominators sit, statistical symbols). Register every number in the value ledger and give its value ID in the draft block. Prefer the plain comparison the test supports ("lower than", "the lowest of the four states") over a superlative or evaluative word the corpus does not use.

Lead with the tested result or the descriptive contrast needed to read the next result. Add the quantities and qualifications that establish it; report the remaining tested scope without suggesting equality. A nearby Methods definition can be referenced briefly if needed for an antecedent, not re-explained automatically.

Write “No contrast for … passed correction within its family” when that is what the results support. Do not turn non-significance into no effect, preservation, or equivalence. Keep an uncorrected result's status explicit; do not rename it a trend to elevate it.

Sensitivity results distinguish estimates from decisions. Express the specification selected for main-text comparison in the brief beside the main estimate; follow its allocation of other specifications to text or tables. If a central comparison is missing or misleading, return that item to the analysis stage rather than selecting another result yourself. An unchanged direction or a narrow leave-one-out range alone is not proof of robustness or corrected significance.

Keep interpretation and mechanisms in Discussion. Do not merge distinct measurement definitions or validation designs under a shared interpretive label.

## Figures and prose work together

Follow the author's current target and the brief's required comparisons. In compressed submission prose, integrate essential patterns and qualifications instead of enumerating the whole display or deleting necessary content to reduce length. Body text explains the important observed pattern and comparison; captions decode the plotted quantity, grouping, axes, units, and statistical marks. Avoid copying the whole display into prose or repeating its title as a result.

Check the actual panel before citing it. Descriptive displays alone do not establish an unperformed statistical comparison. Use a working placeholder rather than an invented figure number. Realize the brief's reference-derived expression choices without importing analyses, labels, or inferential strength. Return an unexamined reference dependency to structuring-scientific-prose instead of claiming to have analyzed it.

## Numbers and delivery

Match every number to its source row. Preserve stored estimate/CI digits, units, signs, and denominators. Round descriptive comparisons once with consistent precision for like quantities. Format p/q consistently; retain enough precision to avoid crossing the decision threshold. A boundary value follows the actual Methods rule, never a guessed convention. Note mixed source precision outside the manuscript rather than recalculating without authorization.

Reverse-check that all reported metric families and presented comparison units are covered, each correction has the right scope, and compressed sentences preserve the measurement. Count conjunctions or parentheses only to locate overload, not as a quality score. 

## 이 절에 더하는 완료 조건

- [ ] 모든 수치가 정보ID 근거의 원래 행과 같다. 추정치와 CI의 자릿수는 저장값 그대로다.
- [ ] 보고한 지표군과 제시한 비교 단위가 모두 다뤄졌다. 보정하지 않은 결과를 높이지 않았다.
- [ ] 비유의를 동등성으로 쓰지 않았고, 서로 다른 지표를 하나의 효과로 묶지 않았다.
- [ ] 해석과 기전 문장이 없다.
- [ ] 문단 순서와 짜임이 대응하는 Methods 분석 문단을 따른다(다르면 논문 틀의 말뭉치 근거가 있다).
- [ ] 괄호 내용과 수치의 자리가 `paper-frame.md` 0-2절과 같고, 모든 수치에 값ID가 있다.
