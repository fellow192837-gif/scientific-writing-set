# 바뀐 것

0.1.5까지는 커밋 메시지에 적었다(`git log`).

## 0.1.6 (2026-11-05)

서론·고찰에서 선행 연구를 말뭉치보다 자세히 묘사하는 것을 잡는다. 계기: NSSI 서론 가안에서 표본 조건이 든 문장이 21%(랩 NSSI 서론 1%), 비교군 26%(2%), 분석 방법 이름 21%(3%)였고, 0.1.5는 이를 잡지 못한 채 검토 회차마다 한정어를 더했다.

- **structuring-scientific-prose:** brief 2절 끝에 "선행 연구 묘사 세부" 표를 더했다(Introduction·Discussion만). 표본 조건, 비교군, 분석 방법 이름, 통계 단서, 수치마다 말뭉치 비율을 적고, 10% 미만인 종류는 기본값을 생략으로 둔다. 넣으려면 "빼면 틀려지거나 결론이 달라지는" 이유를 적는다. "필수 한정" 칸은 한정어를 늘리는 칸이 아니라고 밝혔다. 완료 조건에 한 줄을 더했다.
- **chaining-evidence:** "Keep the supplied population, method, conditions and inferential limits attached to each claim"을 "빼면 주장이 틀려지거나 결론이 달라지는 한정만 붙인다"로 좁혔다. C2절 전에 `check_draft.py`를 돌리게 하고 완료 조건에 세부 기본값 확인을 더했다.
- **정확성 검토 (accuracy-review.md, accuracy-reviewer 에이전트):** "omits something a reader needs"를 "omission makes it wrong"(빠져서 문장이 틀리거나 결론이 달라질 때만)으로 바꾸고, "accurate but unneeded here" 판정을 더했다. 받은 보고 처리와 수렴 조건도 맞췄다.
- **check_draft.py:** Introduction(I)·Discussion(D) 설정을 더했다(문장 40단어, 문단 3–8·3–10문장, 문두 연결어 2개; 기준은 nssi-hmm 말뭉치 계수). I·D에서 세부 표지 다섯 종류의 문장 비율을 세고, `--corpus <manifest.csv>`(여러 번 가능)와 `--root`를 주면 말뭉치의 같은 절 비율과 나란히 낸다. 말뭉치에서 10% 미만인 종류를 초안이 두 배+5%p 넘게 쓰면 "확인"으로 표시하고, 표지가 든 문장을 나열한다. 분야가 다르면 `--markers <json>`으로 정규식을 바꾼다. 정규식 셈이라 대략값이며, 우리 연구를 소개하는 문장의 수치도 함께 센다.
