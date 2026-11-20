# scientific-writing-set

과학 논문 원고를 한 단위씩, 모든 문장을 근거와 대조하며 쓰는 Claude Code 플러그인이다.

## 설치

```
/plugin marketplace add fellow192837-gif/scientific-writing-set
/plugin install scientific-writing-set@fellow192837-plugins
```

비공개 저장소인 동안은 저장소 읽기 권한과 이 기기의 GitHub 인증(`gh auth login` 뒤 `gh auth setup-git`)이 필요하다.

## 구성

| 구성 | 위치 | 하는 일 |
|---|---|---|
| scientific-writing | `skills/scientific-writing/` | 작업 폴더를 만들고 논문 틀 → 절 지도 → brief → 서술 → 자동 검사 → 지도 검토 → 차가운 독자 → 정확성 검토 → 전달을 조율한다. 저자 결정 장부·읽기 기록·설명 점검(`references/author-ledger.md`) |
| structuring-scientific-prose | `skills/structuring-scientific-prose/` | 논문 틀(보고 형식 포함)을 정하고 단위의 내용을 고르고 순서를 정해 `paper-frame.md`, `section-map.md`, `brief.md`를 만든다 |
| building-introduction-arguments | `skills/building-introduction-arguments/` | 서론을 쓰기 전에 저자의 읽기 기록, 필연성 사슬, 보정 상태가 있는 근거 장부, 반대 증거를 `argument-map.md`로 설계한다 |
| writing-introduction-sections | `skills/writing-introduction-sections/` | brief와 argument-map으로 서론을 쓴다 |
| writing-methods-sections | `skills/writing-methods-sections/` | brief로 Methods를 쓴다 |
| writing-results-sections | `skills/writing-results-sections/` | brief로 Results를 쓴다 |
| chaining-evidence | `skills/chaining-evidence/` | brief로 Discussion, 연구비 당위, 심사 답변처럼 근거를 잇는 논증을 쓴다(서론은 writing-introduction-sections) |
| paragraph-supervisor | `agents/paragraph-supervisor.md` | 지도교수처럼 문단·절 단위로 말뭉치와 지도자 수정에 견주어 문단마다 유지·줄임·다시 씀을 판정한다 |
| sentence-supervisor | `agents/sentence-supervisor.md` | 말뭉치 문장 분석과 지도자 수정에 견주어 문장마다 어순·주어·문두·길이를 판정한다(유지·고침) |
| word-supervisor | `agents/word-supervisor.md` | 말뭉치·프로젝트 규칙·지도자 수정에 견주어 용어·동사 강도·완화·관용·표현 출처를 판정한다(유지·바꿈) |
| cold-reader | `agents/cold-reader.md` | 연구를 모르는 독자로 한 번 읽고 걸리는 곳만 적는다 |
| accuracy-reviewer | `agents/accuracy-reviewer.md` | 문장마다 근거와, 인용마다 원문과 대조한다. 인용한 선행 결과의 보정 통과 여부도 본다 |
| argument-reviewer | `agents/argument-reviewer.md` | 서론 논증 지도(`argument-map.md`)의 사슬·근거·반대 증거를 검토한다 |
| 스크립트 | `skills/scientific-writing/scripts/` | 말뭉치 PDF 추출(`extract_corpus.py`)과 점검, 계수 프로필, 주석 검사, 초안 자동 검사(`check_draft.py`), 말뭉치 대비 언어 검사(`check_language.py`), 수치와 값 장부 대조(`check_values.py`), 수정 추적 docx의 원문·수락 판 추출(`extract_tracked_changes.py`) |

스크립트는 `python -I -X utf8 <스크립트> ...`로 실행하고 `pymupdf`가 필요하다. `check_language.py`는 `spacy`(모델 `en_core_web_sm`)를 쓰고, 없으면 낱말 단위 대용으로 돈다(`pip install spacy`, `python -m spacy download en_core_web_sm`). 쓰는 법은 각 파일 첫머리에 있다.

## 프로젝트에 두는 것

절별 프로필·규칙(예: `references/analysis/profiles/methods-rules.md`), 원고별 결정, 원고 보호 훅은 각 논문 저장소에 둔다. 스킬은 프로젝트에 그런 문서가 있으면 읽고 따른다.

## 판 올리기

고친 뒤 `plugin.json`의 `version`을 올리고 푸시한다. 판이 바뀌지 않으면 설치한 사람에게 새 커밋이 가지 않는다. 받는 쪽은 `/plugin marketplace update fellow192837-plugins`로 갱신한다.

이전 판과 시험 기록은 `agents-claude` 저장소의 `skills/scientific-writing-set/`에 있다(2026-11-02까지의 원본). 판마다 바뀐 것은 [CHANGELOG.md](CHANGELOG.md)에 적는다.
