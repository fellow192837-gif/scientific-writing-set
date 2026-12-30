# korean-presentation-set

한국어 학술 발표(PPT 덱 + 한국어 발표 원고, HTML 덱도 가능)를 만들고 검토하는 플러그인.

| 종류 | 이름 | 하는 일 |
|---|---|---|
| 스킬 | presentation-depth | 깊이 기준: 개념은 처음 한 문장, 방법은 결과 문장 안의 근거로만, 가볍게 말해도 유의·범위·출처·주어-서술어는 정확히, "그래서"로 잇기 |
| 스킬 | presentation-variants | 정한 해석 틀(frame.md) 안에서만 판을 만들고 비교 |
| 스킬 | presentation-review-loop | 청자 네 역할 + 정확성 검토 → 고침 → 재검토(회차 한도 없음) → PDF 렌더링 확인 |
| 스킬 | backup-qa-deck | 질문 하나에 한 장, 화면 근거 + 한국어 답변, 청자 질문과 대조 |
| 에이전트 | listener | 장 하나와 앞 장 메모만 받는 청자. (a) 질문자 (b) 학부생·임상 대학원생·교수 (c) 반박자 (d) 해석 전달 |
| 에이전트 | presentation-accuracy | 화면·말 문장을 근거 파일과 대조(발표용 판정 "가볍게 말했지만 틀림", "화면-말 불일치") |
| 에이전트 | variant-comparer | 틀 안 판들의 순위, 틀 밖 판은 따로 표시 |
| 명령 | /presentation-review | 한 회차 검토 |
| 명령 | /presentation-variants | 판 만들기와 비교 |
| 명령 | /presentation-backup | 백업 덱 만들기와 대조 |

입력은 PPTX 덱(HTML도 가능)과, `## ` 머리로 장을 나눈 원고 md다. PPTX는 원고 md 대신 발표자 노트를 쓸 수 있다. `extract_deck.py`가 장마다 `NN.txt`(화면 글+말)와 `NN.png`(투사 화면)를 만든다. 청자와 정확성 검토는 둘 다 받는다. 덱 생성기는 프로젝트마다 둔다. 판정 기준이 되는 해석 틀과 유의 기준은 덱 폴더의 `frame.md`에 둔다.

검토 결과는 다섯 칸으로 나눈다: ① 덱 수정, ② 백업 질문, ③ 틀에 관한 지적(덱을 고치지 않고 백업 예상 질문으로), ④ 새 분석 필요(사용자에게 묻기), ⑤ 앞 회차 해결 추적. 고칠 때마다 새 회차(rev1, rev2 …)로 다시 검토한다. 스크립트에는 Python 3과 pymupdf가 필요하다. PPTX에는 python-pptx와 Windows용 PowerPoint가, HTML에는 Edge나 Chrome이 더 필요하다.

함께 쓰면 좋은 것: `korean-presentation-script`, `lab-meeting-slides` 스킬(문장·화면 설계), scientific-writing-set의 `accuracy-reviewer`.

설치: `/plugin install korean-presentation-set@fellow192837-plugins`
