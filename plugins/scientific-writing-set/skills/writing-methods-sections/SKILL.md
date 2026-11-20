---
name: writing-methods-sections
description: Writes Methods prose from a completed brief.md so a reader can reconstruct what entered each analysis and in what order, and checks it against the facts and the project's section rules. Use when drafting or revising Methods, analysis or model-selection descriptions, exclusion procedures, or supplementary methods.
---

# Writing Methods Sections

## 목표

각 분석에 무엇이 들어갔는지를 독자가 재구성할 수 있는 순서로, 최종 절차와 데이터셋을 쓴다. 밀도는 단계 사이의 정확한 의존에서 나온다. 소프트웨어 나열이나 단계마다 붙인 이유에서 나오지 않는다.

## 산출물과 완료 조건

입력은 완료 조건을 충족한 작업 폴더의 `brief.md`다. 산출물은 같은 폴더의 `draft.md`이며, 형식과 완료 조건은 [독자로 읽으며 쓰기](../scientific-writing/references/reading-while-writing.md)를 그대로 따른다. `brief.md`가 없거나 완료 조건을 못 채웠으면 쓰지 않고 structuring-scientific-prose로 돌려보낸다. `brief.md`에 결함이 있으면(근거와 어긋남, 사실 누락) 그 항목만 돌려보내고, 영향받지 않는 문장은 계속 쓴다.

`brief.md`의 정보 선택과 배치를 다시 하지 않는다. 보충자료로 배정된 세부를 본문에 되살리지 않는다. 저자 결정을 새로 만들지 않는다. 아래 규칙은 가안이 `brief.md`를 올바르게 실현했는지 확인하는 기준이다.

## Build connected procedure sentences

Realize the brief's main-text operations, preserving input, output, settings, and scope/exception where required for the claim. Reproducibility detail assigned elsewhere does not become a new sentence merely because it is verified. Order the operations as executed; preserve the distinct measurement, transformation, and analysis stages actually specified in the brief. A software citation does not replace the operations material to the study.

Combine compatible operations when their subject and scope remain clear. If two data streams receive different handling before a common operation, preserve the branches and their shared scope without narrating every implementation step. A concise means or condition phrase may replace a repeated standalone statement when the relationship remains exact. If an analysis specification interrupts an unrelated measurement step, flag its placement rather than silently moving it. Follow the brief's deliberate design-scope allocation.

Follow the brief's body/supplement allocation; flag an omission that would make the body misleading instead of silently expanding it. Keep software versions tied to executed records. Avoid a long parenthetical chain by using clear syntax; do not ban citations or abbreviations merely because they use parentheses.

## Include and exclude by scientific function

Methods contain definitions, units, eligibility, missingness rules, correction families, and the procedure used to evaluate/select models. Evaluation values belong in Results. A joint author judgment remains joint; do not invent a fixed threshold, ranking order, or independent-replication claim.

State a design choice that determines what can be observed once, where introduced, with its scope. Do not repeat the Introduction's motivation or attach an explanation to every operation. Test a purpose clause by its information: preserve it if removing it changes the actual operation, scope, or essential design; otherwise shorten or move it. Do not delete by connector words alone.

A short purpose or sequence opener that orients the reader to the next step is allowed: at most one per step, mostly at the head of a paragraph or of a new major step (e.g., "To place all recordings on a common time axis, …", "Finally, …"). It names what the step does, not why it is good. Openers that anticipate a result or claim superiority ("to obtain robust estimates", "to ensure optimal performance") stay out. The accuracy review checks that each purpose opener matches what was actually executed.

Keep bugs, reruns, incidental file handling, and abandoned preliminary work out of the procedure narrative. Retain final consequential processing and material exceptions. Do not add analysis-status labels such as exploratory, post hoc, or chosen after inspection, or a selection timeline, as editorial explanation. An actual registered deviation remains a factual disclosure, not a reason to add unrelated status narrative. Unreported pilot analyses are not added simply because they exist. Questions for the author belong in notes; placeholders in prose mark indispensable missing facts.

## Sentence and paragraph defaults

The defaults below apply unless the project's section rules say otherwise.

- **Tense:** report what was done in the past tense. Stable properties of an instrument or dataset (number of items, published reliability) may take the present tense.
- **Carry the output forward:** let the product of one step become the subject of the next sentence ("The resulting images …", "Regional time series …").
- **Connectors:** at most one sentence-initial connector per paragraph, not counting the purpose or sequence opener above. Show sequence by the order of the sentences and by "then".
- **"these":** use it only when it points to a single noun in the immediately preceding sentence. If the referent is farther back or could be one of several, repeat the noun.
- **One new object per paragraph:** one step, one instrument, or one analysis.
- **Paragraph opening:** under a new subheading, open with the new object as the subject. Within the same subheading, open by picking up the previous paragraph's object or output.
- **Paragraph close:** close on a procedure. Do not close on an interpretation or a hand-off to the next section. Results inside Methods are limited to sample and exclusion counts.

Numeric thresholds such as sentence length or sentences per paragraph are not set here. Take them from the project's lab-corpus count profile (`../scientific-writing/scripts/profile_counts.py`) and record them in the project's section rules.

## 프로젝트의 절 규칙

프로젝트에 Methods 규칙 문서(예: `references/analysis/profiles/methods-rules.md`)나 자동 검사 스크립트(scientific-writing 스킬 폴더의 `scripts/check_draft.py`, `check_language.py`)가 있으면, 서술을 시작하기 전에 규칙 문서를 읽고 C1절(지도 검토)로 넘기기 전에 검사를 돌린다(순서와 처리는 [독자로 읽으며 쓰기](../scientific-writing/references/reading-while-writing.md)의 C절 자동 검사). 지도 검토에 그 출력을 넘긴다. 검사 출력과 처리(고침 / 유지와 이유)를 `draft.md` C절에 적는다. 프로젝트 규칙이 이 스킬의 기본값과 다르면 프로젝트 규칙을 따른다.

## 이 절에 더하는 완료 조건

- [ ] 한 단계의 산출물이 다음 단계의 입력으로 이어진다. 공유 수식어가 대상별 처리를 지우지 않는다.
- [ ] 모든 절차 문장의 정보ID 근거가 실행 코드·설정·저장 출력이다. 이전 초안은 근거가 아니다.
- [ ] 정당화·우월성을 주장하는 이유 문장, 분석 지위, 선택 시점, 작업 이력이 없다. 0절의 저자 결정이 요구한 설계 문장은 예외다. 독자를 다음 단계로 이끄는 짧은 목적·순서 문두(단계당 하나, 결과를 미리 말하지 않음)는 이유 문장으로 치지 않는다.
- [ ] 상호참조는 실제로 있는 절·표·보충자료만 가리키고, 저자 결정이 참조를 미루었으면 넣지 않는다.
- [ ] 기본은 수동태다. We는 (1) 동작·순서 구로 문장을 열어 주어가 필요할 때(현수 수식어 방지, 예: "After filtering the signals, we extracted …"), (2) 새 큰 단계를 여는 문장, (3) 프로젝트 규칙이나 저자가 허용한 경우(예: 저자의 선택·판단을 밝히는 문장)에 쓴다. 나머지 문장을 억지로 능동태로 바꾸지 않는다.
- [ ] 명사·지표·모형 이름은 처음 쓴 말 그대로다. 절차 동사는 뜻이 같을 때만 바꿔 썼다([단어와 구](../structuring-scientific-prose/references/prose-structure.md)).
- [ ] 한 문단에 새 대상 하나다. 문단은 절차로 닫고, 첫 문장은 새 대상이나 앞 문단의 산출물을 주어로 받는다. 'these'는 바로 앞 문장의 명사 하나만 가리킨다.
- [ ] 프로젝트에 자동 검사가 있으면 돌렸고, "오류"는 모두 고쳤다.
