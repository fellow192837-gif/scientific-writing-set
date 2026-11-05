"""초안 문단을 절별 규칙의 기계 검사 항목으로 검사한다(문단 루프의 "자동 검사" 단계).

쓰는 법: python -I -X utf8 check_draft.py <초안.txt> <절 머리글자 I|M|D> [--flag-these]
             [--corpus <manifest.csv> ...] [--root <프로젝트 루트>] [--markers <표지.json>]
  초안.txt: 빈 줄로 문단을 나눈다. '#'로 시작하는 줄과 문장 부호 없이 끝나는 짧은 줄은 소제목으로 보고 건너뛴다.
  --flag-these: 'these'가 든 문장을 "확인"으로 표시한다(지시 대상이 하나로 정해지는지 사람이 본다).
    프로젝트 규칙에 'these' 제한이 있을 때만 켠다. 기본은 끔.
  --corpus: I·D에서 세부 표지 비율을 말뭉치의 같은 절과 나란히 낸다. manifest.csv는 extract_corpus.py와
    같은 형식(id 열)이고, 문장은 <root>/references/analysis/<id>/sentences.tsv에서 읽는다. 여러 번 줄 수 있다.
  --root: 프로젝트 루트(기본: 현재 폴더).
  --markers: 세부 표지 정규식을 바꾼다. {"종류 이름": "정규식", ...} 형식의 JSON. 분야가 다르면 이것을 쓴다.

검사 항목과 기준값은 아래 RULES에 있고, 근거는 프로젝트의 규칙 문서(예: profiles/methods-rules.md)와
말뭉치 계수다. "오류"는 고쳐야 하는 것, "확인"은 사람이 보고 판단할 것이다.

세부 표지(I·D): 선행 연구를 묘사할 때 붙이는 세부(표본 조건, 비교군, 분석 방법 이름, 통계 단서, 수치)가
든 문장의 비율을 센다. 정규식 셈이라 대략값이다. 말뭉치 비율이 10% 미만인 종류를 초안이 말뭉치의 두 배와
5%p를 넘게 쓰면 "확인"으로 표시한다. 기본값(생략)과 넣는 이유는 brief의 "선행 연구 묘사 세부" 표에 적는다.
절의 모든 문장을 세므로 우리 연구를 소개하는 문장(표본 수 등)도 들어간다. 나열된 문장을 보고 판단한다.
"""
import csv
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_corpus as e  # noqa: E402

RULES = {
    # 절: 문장 단어 상한, 문단 문장 수 범위, 문단 안 문두 연결어 상한, 메시지에 붙이는 말뭉치 설명
    # M: profiles/methods-rules.md. I·D: nssi-hmm 말뭉치(랩 12편, 영어권 HMM 8편)의 sentences.tsv 계수
    #   (2026-11-05): 35단어 초과 문장 I 20–33%, D 13–26%; 문단 문장 수 10–90백분위 I 3–8, D 3–9(랩 10);
    #   문두 연결어 I 21–31%, D 25–32%.
    "M": {"long": 35, "sents": (2, 8), "conn": 1,
          "long_note": "말뭉치 Methods 문장 2–20%만 이 길이", "conn_note": "말뭉치 Methods 문장의 1–11%"},
    "I": {"long": 40, "sents": (3, 8), "conn": 2,
          "long_note": "말뭉치 Introduction 문장의 약 10%만 이 길이", "conn_note": "말뭉치 Introduction 문장의 21–31%"},
    "D": {"long": 40, "sents": (3, 10), "conn": 2,
          "long_note": "말뭉치 Discussion 문장의 약 10%만 이 길이", "conn_note": "말뭉치 Discussion 문장의 25–32%"},
}

# 선행 연구 묘사 세부. 임상 심리·신경영상 서론 기준의 기본값이며 --markers로 바꾼다.
DETAIL = {
    "표본 조건": r"\b(female|male|girls?|boys?|women|aged|ages? \d|years? old|college|undergraduates?|freshm[ae]n|"
             r"first-year|university students|inpatients?|outpatients?|community sample|clinical sample|"
             r"\d+ countries|countries|nationally representative|n ?= ?\d)",
    "비교군": r"\b(than (in )?(healthy|typically|non-?\w+|those without|controls?|participants without|individuals without|peers)|"
           r"compared (with|to)|versus|vs\.?|healthy controls?|control group|matched controls?)\b",
    "분석 방법 이름": r"\b(graph[- ]theor\w*|coherence|sliding[- ]window\w*|window length|time[- ]resolved|hourly|"
               r"meta[- ]analy\w*|ecological momentary|(?-i:EMA|ICA|ALFF|ReHo|DCC)|independent component analysis|"
               r"seed[- ]based|dynamic causal|path length|hubs?|multilevel|mixed[- ]effects?|"
               r"latent (class|profile)|machine learning|support vector|regression)\b",
    "통계 단서": r"\b(uncorrected|corrected for|after (adjust\w*|correct\w*|controlling)|adjust(ed|ment)|"
             r"(non-?)?significant(ly)?|did not survive|FDR|Bonferroni|p ?[<=>])",
}
NUMBER_KIND = "수치"
CITE_STRIP = [
    r"\([^()]*\b(19|20)\d{2}[a-z]?[^()]*\)",      # (Author, 2020; ...)
    r"\[\d+(?:\s?[,–-]\s?\d+)*\]",                 # [1–3]
    r"\^\d+(?:\s?[,–-]\s?\d+)*",                   # ^12
    r"\b(19|20)\d{2}[a-z]?\b",                     # 연도
    r"\b(DSM|ICD|COVID|SCID|K-SADS)-?\s?\d+(-TR)?\b",  # 이름 속 숫자
]
LOW_RATE = 0.10


def detail_kinds(s, markers):
    # 대소문자를 가리지 않는다. 약어처럼 가려야 하는 표지는 정규식 안에서 (?-i:...)로 묶는다.
    kinds = [k for k, pat in markers.items() if re.search(pat, s, re.I)]
    stripped = s
    for pat in CITE_STRIP:
        stripped = re.sub(pat, " ", stripped)
    if re.search(r"\d", stripped):
        kinds.append(NUMBER_KIND)
    return kinds


def corpus_sentences(manifest, root, sec):
    ids = [r["id"] for r in csv.DictReader(open(manifest, encoding="utf-8-sig"))]
    out = []
    for i in ids:
        p = os.path.join(root, "references", "analysis", i, "sentences.tsv")
        if not os.path.exists(p):
            continue
        with open(p, encoding="utf-8") as f:
            out += [r["sentence"] for r in csv.DictReader(f, delimiter="\t") if r["section"] == sec]
    return out


def rates(sents, markers):
    kinds_all = list(markers) + [NUMBER_KIND]
    per = [detail_kinds(s, markers) for s in sents]
    n = len(sents)
    res = {k: sum(k in ks for ks in per) for k in kinds_all}
    res["둘 이상"] = sum(len(ks) >= 2 for ks in per)
    return res, n, per


def pct(m, n):
    return f"{m}/{n} ({m / n:.0%})" if n else "—"


def detail_report(all_sents, sec, markers, corpora, root):
    res, n, per = rates([s for _, _, s in all_sents], markers)
    cols = []
    for man in corpora:
        cs = corpus_sentences(man, root, sec)
        cr, cn, _ = rates(cs, markers)
        cols.append((os.path.splitext(os.path.basename(man))[0], cr, cn))
    head = "| 세부 종류 | 초안 | " + " | ".join(c[0] for c in cols) + " | 판정 |"
    print("\n세부 표지 비율 (선행 연구 묘사; 정규식 셈이라 대략값)")
    print(head)
    print("|" + "---|" * (3 + len(cols)))
    n_chk = 0
    for k in res:
        flag = ""
        low = [cr[k] / cn for _, cr, cn in cols if cn]
        if low and max(low) < LOW_RATE and n and res[k] / n > 2 * max(low) + 0.05:
            flag = "확인: 말뭉치에서 드묾, brief의 기본값(생략)과 이유 확인"
            n_chk += 1
        print(f"| {k} | {pct(res[k], n)} | " + " | ".join(pct(cr[k], cn) for _, cr, cn in cols) + f" | {flag} |")
    if not cols:
        print("(말뭉치 비율 없음: --corpus <manifest.csv>를 주면 나란히 낸다)")
    hits = [(pi, si, ks) for (pi, si, _), ks in zip(all_sents, per) if ks]
    if hits:
        print("\n세부 표지가 든 문장: " + "; ".join(f"P{pi}[{si}] {'·'.join(ks)}" for pi, si, ks in hits))
    return n_chk


def main(path, sec, flag_these=False, corpora=(), root=".", markers=None):
    r = RULES[sec]
    markers = markers or DETAIL
    text = open(path, encoding="utf-8").read()
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip() and not p.strip().startswith("#")]
    # 문장 부호로 끝나지 않는 12단어 미만 줄은 소제목으로 본다
    paras = [p for p in paras if not (len(p.split()) < 12 and not re.search(r"[.?!]$", p))]
    n_err = n_chk = 0
    all_sents = []
    for pi, p in enumerate(paras, 1):
        p = re.sub(r"\s+", " ", p)
        ss = e.sentences(p)
        all_sents += [(pi, si, s) for si, s in enumerate(ss, 1)]
        msgs = []
        if not r["sents"][0] <= len(ss) <= r["sents"][1]:
            msgs.append(("확인", f"문장 {len(ss)}개 (말뭉치 문단 범위 {r['sents'][0]}–{r['sents'][1]})"))
        conn = 0
        for si, s in enumerate(ss, 1):
            f = e.features(s)
            if flag_these and f["these"]:
                msgs.append(("확인", f"[{si}] 'these': 앞 문장의 명사 하나를 가리키는지 확인(프로젝트 규칙)"))
            if f["british"]:
                msgs.append(("오류", f"[{si}] 영국식 철자: {f['british']}"))
            if f["words"] > r["long"]:
                msgs.append(("확인", f"[{si}] {f['words']}단어 (>{r['long']}; {r['long_note']})"))
            if f["first_connective"]:
                conn += 1
        if conn > r["conn"]:
            msgs.append(("확인", f"문두 연결어 {conn}개 ({r['conn_note']})"))
        voice = sum(e.features(s)["voice"] == "passive" for s in ss)
        we = sum(bool(re.search(r"\b(we|our|us)\b", s, re.I)) for s in ss)
        print(f"P{pi}: 문장 {len(ss)}, 단어 {[e.features(s)['words'] for s in ss]}, 수동태 {voice}/{len(ss)}, we·our {we}/{len(ss)}")
        for kind, m in msgs:
            print(f"  {kind}: {m}")
            n_err += kind == "오류"
            n_chk += kind == "확인"
    if sec in ("I", "D"):
        n_chk += detail_report(all_sents, sec, markers, corpora, root)
    print(f"\n오류 {n_err}, 확인 {n_chk}")
    return n_err


def parse(argv):
    pos, corpora, root, markers, flag = [], [], ".", None, False
    it = iter(argv)
    for a in it:
        if a == "--flag-these":
            flag = True
        elif a == "--corpus":
            corpora.append(next(it))
        elif a == "--root":
            root = next(it)
        elif a == "--markers":
            markers = json.load(open(next(it), encoding="utf-8"))
        else:
            pos.append(a)
    return pos, flag, corpora, root, markers


if __name__ == "__main__":
    pos, flag, corpora, root, markers = parse(sys.argv[1:])
    sys.exit(1 if main(pos[0], pos[1], flag, corpora, root, markers) else 0)
