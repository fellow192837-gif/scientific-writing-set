---
name: chaining-evidence
description: Writes argument prose from a completed brief.md that links verified evidence step by step, so the reader reaches the research question or interpretation before it is stated. Use when drafting or revising a Discussion, literature review, grant rationale, or reviewer response whose argument depends on connected evidence. An Introduction is drafted with writing-introduction-sections, which applies the same chain rules.
---

# Chaining Evidence

## 목표

`brief.md`가 설계한 근거의 사슬을, 독자가 결론을 듣기 전에 스스로 도달하도록 문장으로 잇는다. 서론이라면 Methods의 첫 설계 선택이 당연한 다음 단계로 읽히는 곳에서 멈춘다.

## 산출물과 완료 조건

입력은 완료 조건을 충족한 작업 폴더의 `brief.md`다. 산출물은 같은 폴더의 `draft.md`이며, 형식과 완료 조건은 [독자로 읽으며 쓰기](../scientific-writing/references/reading-while-writing.md)를 그대로 따른다. `brief.md`가 없거나 완료 조건을 못 채웠으면 쓰지 않고 structuring-scientific-prose로 돌려보낸다. `brief.md`에 결함이 있으면(근거와 어긋남, 사실 누락) 그 항목만 돌려보내고, 영향받지 않는 문장은 계속 쓴다.

C1절(지도 검토)로 넘기기 전에 `python -I -X utf8 <scientific-writing 스킬 폴더>/scripts/check_draft.py <초안.txt> D --corpus <manifest.csv> --root <프로젝트>`와 같은 폴더의 `check_language.py <초안.txt> D --corpus <manifest.csv> --root <프로젝트>`를(고찰이 아닌 논증 글은 가장 가까운 절 머리글자로) 돌리고, 출력(문장 길이, 문단 문장 수, 세부 표지 비율, 수식어, 특이어, 응집)과 처리(고침 / 유지와 brief의 이유)를 `draft.md` C절에 적는다. 지도 검토에 그 출력을 넘긴다.

Discussion이 우리 결과를 선행 연구와 견줄 때, 견주는 선행 결과도 brief의 "인용한 선행 결과" 표를 거친다. 보정 뒤 남지 않은 선행 결과를 "일치한다"의 근거로 쓰지 않는다. 우리 결과도 같다. 보정 뒤 남지 않은 우리 결과를 해석의 근거로 올리지 않는다.

`brief.md`의 정보 선택과 배치를 다시 하지 않는다. 보충자료로 배정된 세부를 본문에 되살리지 않는다. 저자 결정을 새로 만들지 않는다. 아래 규칙은 가안이 `brief.md`를 올바르게 실현했는지 확인하는 기준이다.

## Build the chain

Start from the brief's reader knowledge and unresolved question. Attach a population, comparator, method, condition or inferential limit to a claim only when dropping it would make the claim false or change the conclusion the chain draws from it; describe a prior study at the level of detail the brief's "선행 연구 묘사 세부" table allows, and leave out detail types whose default there is omission unless the brief gives a reason. Accurate detail is not by itself a reason to include it. If a bridge or source is missing, return that item to structuring-scientific-prose; do not fill it with a fluent unverified connection.

Realize the supplied dependencies in prose: what one finding establishes, what remains open, and what the next finding adds. Reorder within that meaning only; return a proposed change of argument or ownership to the brief. Similar findings in different populations may motivate a question without proving that the effect generalizes. If the bridge needs evidence that is missing, mark it unresolved rather than writing a smooth transition.

Put known information before new information and make antecedents specific. A useful connection can be a shared object, a condition, a comparison, or a narrowing of scope. Rhetorical questions and overt “however/therefore” joints are optional; do not require them or fabricate a disagreement to manufacture a gap. Deleting connectives is a diagnostic for a list disguised as an argument, not a requirement to make the remaining prose unintelligible.

## Implicit necessity without hidden assumptions

When the author wants an implicit rationale, let the verified scope of prior studies lead to the current question. Do not repeatedly assert that the present method is needed or superior. Evidence limited to particular settings leaves other settings open; it does not establish that an alternative method is inferior or that the present method uniquely resolves the question.

End an Introduction at the agreed research question/objective and design scope. A mismatch is useful only if the sources support it; not every paragraph must end on one. Omit a redundant sales conclusion when the chain already supplies it, but retain an explicit objective or hypothesis when the author or journal requires it. Do not reverse-engineer a hypothesis from the observed results.

Check the Introduction–Methods handoff: the intended inputs and comparisons should be understandable. Even if the Introduction is unwritten, treat its intended argument as shared ground for avoiding repeated rationale; never invent supporting evidence. Methods report the procedure; a design choice that defines its scope may be stated there once without repeating the motivation.

## Calibrate and anchor

Match every empirical verb to the actual design/test, population, and comparison. Observational association does not establish causation or mechanism. Prediction needs appropriate predictive validation; a non-significant result is not equivalence. A Discussion cannot upgrade a Results claim by using stronger verbs or an added hedge.

Trace numbers to stored sources and citations to original passages. Check author names, year, and citation metadata against the original source or a verified bibliographic record; use a placeholder when unverified. Read the original when attribution is uncertain. Recompute only when authorized; otherwise verify saved values and document the gap. Keep effects, estimates, and interpretation distinct.

## Cut without breaking the argument

Compare propositions, not repeated words. Remove a sentence if it repeats a known claim without restoring an antecedent, qualifying scope, enabling a comparison, or explaining a display. Keep enough explanation for the reader to check a necessary inferential step. Do not enforce a minimum sentence count or treat every source as a separate paragraph.

For Discussion, separate finding, supported interpretation, alternative explanation, and design limit. Put each limit where it constrains the inference; a limitation need not manufacture the next question. For figures/tables, retain the explanation the audience needs instead of applying an automatic deletion rule.

## Reverse audit

Read sentence by sentence: what does this add, what earlier proposition licenses it, and does the next sentence use it? Check source scope, author meaning, unresolved bridges, duplicated reasons, and verb strength across sections. A first-sentence skim can reveal navigation problems but does not replace full semantic review. Log recurring workflow failures separately from manuscript defects using scientific-writing's process record.

## 이 절에 더하는 완료 조건

- [ ] 모든 인용의 저자·연도가 원문이나 확인된 서지 기록과 맞다. 확인하지 못한 것은 자리표시로 남겼다.
- [ ] 근거로 쓴 선행 결과마다 brief의 "인용한 선행 결과" 표에 보정 상태가 있고, 보정 뒤 남지 않은 결과는 근거 문장에 없다(저자 결정으로 쓴 곳은 문장이 미보정임을 밝힌다).
- [ ] 연구 사이의 관계(확장, 극복, 일반화)에 근거가 있다. 근거가 없으면 사실끼리의 대조로 바꿨다.
- [ ] 동사의 강도가 설계와 검정을 넘지 않는다. Discussion이 Results보다 강한 동사를 쓰지 않는다.
- [ ] 사슬에 필요한데 근거가 없는 다리는 미확인으로 F절에 남겼다.
- [ ] 선행 연구를 묘사한 문장의 세부(표본 조건, 비교군, 분석 방법 이름, 통계 단서, 수치)가 brief의 "선행 연구 묘사 세부" 기본값을 따른다. 기본값이 생략인 세부는 brief에 이유가 있는 곳에만 있다. `check_draft.py`의 세부 표지 비율을 C절에 적었다.
