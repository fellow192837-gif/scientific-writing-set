"""말뭉치 저장본(sentences.tsv, text.md, paragraph-table.md)에서 절별 계수 프로필을 만든다.

쓰는 법: python -I -X utf8 profile_counts.py <manifest.csv> <프로젝트 루트> <절 머리글자 I|M|R|D> [출력.md]

원문 PDF는 읽지 않는다(설계 문서 8절 비용 원칙 1). 값은 논문별 표와 말뭉치 범위(논문별 값의 최소–최대,
문장 합산 중앙값)로 낸다. 태·시제는 extract_corpus.py의 규칙 기반 근삿값이다.
"""
import csv
import os
import re
import statistics as st
import sys
from collections import Counter

NAMES = {"I": "Introduction", "M": "Methods", "R": "Results", "D": "Discussion"}


def q(xs, p):
    xs = sorted(xs)
    if not xs:
        return float("nan")
    k = (len(xs) - 1) * p
    f = int(k)
    return xs[f] + (xs[min(f + 1, len(xs) - 1)] - xs[f]) * (k - f)


def load_sentences(path, sec):
    with open(path, encoding="utf-8") as f:
        return [r for r in csv.DictReader(f, delimiter="\t") if r["section"] == sec]


def subheadings(path, sec):
    name = NAMES[sec]
    cur, out = None, []
    for line in open(path, encoding="utf-8"):
        if line.startswith("## "):
            cur = line[3:].strip()
        elif line.startswith("### ") and cur == name:
            out.append(line[4:].strip())
    return out


def table_rows(path, sec):
    rows = []
    if not os.path.exists(path):
        return rows
    for line in open(path, encoding="utf-8"):
        m = re.match(r"\| ([A-Za-z0-9]+)-([IMRD])(\d+) \|", line)
        if m and m.group(2) == sec:
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    return rows


def kind(v, cats):
    for c in cats:
        if v.startswith(c):
            return c
    return "기타"


CLOSE = ["넘김(필요·공백)", "결과·수치", "해석", "근거 나열", "절차", "목적·가설", "함의·한계", "기타"]
OPEN = ["연결어", "지시어", "반복어", "상위어", "없음", "해당 없음"]
WHY = ["새 입력", "새 대상", "새 질문", "기타"]


def main(manifest, root, sec, out):
    ids = [r["id"] for r in csv.DictReader(open(manifest, encoding="utf-8-sig"))]
    per, pooled = [], []
    first_words, passive_pp, we_verbs = Counter(), Counter(), Counter()
    connectives, brit, close_all, open_all, why_all = Counter(), Counter(), Counter(), Counter(), Counter()
    subs_by = {}
    for i in ids:
        base = os.path.join(root, "references", "analysis", i)
        ss = load_sentences(os.path.join(base, "sentences.tsv"), sec)
        if not ss:
            continue
        words = [int(r["words"]) for r in ss]
        paras = Counter(r["para_id"] for r in ss)
        per_para = list(paras.values())
        we = [r for r in ss if re.search(r"\b(we|our|us)\b", r["sentence"], re.I)]
        rec = {
            "id": i, "paras": len(paras), "sents": len(ss),
            "sp_med": st.median(per_para), "sp_min": min(per_para), "sp_max": max(per_para),
            "w_med": st.median(words), "w_q1": q(words, .25), "w_q3": q(words, .75),
            "w_long": sum(w > 35 for w in words) / len(words),
            "passive": sum(r["voice"] == "passive" for r in ss) / len(ss),
            "past": sum(r["tense"] == "past" for r in ss) / len(ss),
            "we": len(we) / len(ss),
            "conn": sum(bool(r["first_connective"]) for r in ss) / len(ss),
            "num": sum(r["has_number"] == "1" for r in ss) / len(ss),
            "cite": sum(int(r["citations"]) > 0 for r in ss) / len(ss),
            "these": sum(r["these"] == "1" for r in ss),
            "brit": sum(bool(r["british"]) for r in ss),
        }
        per.append(rec)
        pooled += words
        for r in ss:
            first_words[r["first_word"]] += 1
            if r["first_connective"]:
                connectives[r["first_connective"]] += 1
            for b in filter(None, r["british"].split(";")):
                brit[b.lower()] += 1
            for m in re.finditer(r"\b(?:was|were|been|being|be)\s+(?:\w+ly\s+)?(\w+ed|done|made|taken|given|shown|found|set|run|built|chosen|drawn|written|kept|held)\b", r["sentence"], re.I):
                passive_pp[m.group(1).lower()] += 1
            for m in re.finditer(r"\b[Ww]e\s+(?:\w+ly\s+)?(\w+)\b", r["sentence"]):
                we_verbs[m.group(1).lower()] += 1
        subs_by[i] = subheadings(os.path.join(base, "text.md"), sec)
        for row in table_rows(os.path.join(base, "paragraph-table.md"), sec):
            close_all[kind(row[6], CLOSE)] += 1
            open_all[kind(row[8], OPEN)] += 1
            why_all[kind(row[9], WHY)] += 1

    L = [f"# 계수 프로필: {NAMES[sec]} (랩 말뭉치 {len(per)}편)", "",
         "- 만든 방법: `scientific-writing-set/harness/profile_counts.py` (저장본 sentences.tsv·text.md·paragraph-table.md만 읽음)",
         "- 태·시제는 규칙 기반 근삿값. 수동태 = be동사 + 과거분사. 과거 = was/were/had/did 또는 -ed가 있고 is/are/has/have가 없는 문장.",
         "- 말뭉치 범위 = 논문별 값의 최소–최대. 문장 길이 중앙값은 모든 문장을 합친 값도 함께 적는다.", ""]
    L += ["## 1. 논문별", "",
          "| 논문 | 문단 | 문장 | 문단당 문장 중앙값(범위) | 문장 단어 중앙값 [IQR] | 35단어 초과 | 수동태 | 과거 시제 | we·our 문장 | 문두 연결어 | 숫자 포함 | 인용 포함 | these | 영국식 철자 |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    pct = lambda x: f"{x * 100:.0f}%"
    for r in per:
        L.append(f"| {r['id']} | {r['paras']} | {r['sents']} | {r['sp_med']:g} ({r['sp_min']}–{r['sp_max']}) | "
                 f"{r['w_med']:g} [{r['w_q1']:.0f}–{r['w_q3']:.0f}] | {pct(r['w_long'])} | {pct(r['passive'])} | {pct(r['past'])} | "
                 f"{pct(r['we'])} | {pct(r['conn'])} | {pct(r['num'])} | {pct(r['cite'])} | {r['these']} | {r['brit']} |")
    rng = lambda k, f=pct: f"{f(min(r[k] for r in per))}–{f(max(r[k] for r in per))}"
    num = lambda x: f"{x:g}"
    L += ["", "## 2. 말뭉치 범위", "",
          f"- 문단 수: {rng('paras', num)}, 문단당 문장 중앙값: {rng('sp_med', num)}",
          f"- 문장 길이: 논문별 중앙값 {rng('w_med', num)}단어, 전체 합산 중앙값 {st.median(pooled):g}단어 "
          f"[IQR {q(pooled, .25):.0f}–{q(pooled, .75):.0f}], 35단어 초과 {rng('w_long')}",
          f"- 수동태 {rng('passive')}, 과거 시제 {rng('past')}, we·our 문장 {rng('we')}",
          f"- 문두 연결어 {rng('conn')}, 숫자 포함 {rng('num')}, 인용 포함 {rng('cite')}",
          f"- these 사용: 합계 {sum(r['these'] for r in per)}회 ({', '.join(f'{r['id']} {r['these']}' for r in per if r['these'])})",
          f"- 영국식 철자 표시: {dict(brit.most_common(10)) or '없음'}", ""]
    L += ["## 3. 낱말", "",
          "문두 단어 상위 20: " + ", ".join(f"{w} {c}" for w, c in first_words.most_common(20)), "",
          "문두 연결어: " + (", ".join(f"{w} {c}" for w, c in connectives.most_common()) or "없음"), "",
          "수동태 과거분사 상위 25: " + ", ".join(f"{w} {c}" for w, c in passive_pp.most_common(25)), "",
          "we 뒤 동사 상위 20: " + (", ".join(f"{w} {c}" for w, c in we_verbs.most_common(20)) or "없음"), ""]
    L += ["## 4. 소제목 순서", ""]
    for i, s in subs_by.items():
        L.append(f"- {i}: " + (" / ".join(s) if s else "(소제목 없음)"))
    tot = sum(close_all.values())
    if tot:
        L += ["", f"## 5. 문단 표 집계 ({tot}문단)", "",
              "닫는 문장 종류: " + ", ".join(f"{k} {close_all[k]}" for k in CLOSE if close_all[k]), "",
              "여는 연결: " + ", ".join(f"{k} {open_all[k]}" for k in OPEN if open_all[k]), "",
              "나눈 까닭: " + ", ".join(f"{k} {why_all[k]}" for k in WHY if why_all[k]), ""]
    text = "\n".join(L) + "\n"
    if out:
        open(out, "w", encoding="utf-8", newline="\n").write(text)
    print(text)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
