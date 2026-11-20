"""초안의 낱말·문장 표면을 말뭉치의 같은 절과 견준다(언어 검사). check_draft.py 다음, 지도 검토 전에 돌린다.

쓰는 법: python -I -X utf8 check_language.py <초안.txt> <절 I|M|R|D> --corpus <manifest.csv> [--corpus ...]
          [--root <프로젝트 루트>] [--allow <낱말 목록.txt>] [--top 12] [--pairs] [--no-spacy] [--no-cache]
  초안.txt: check_draft.py와 같다(빈 줄로 문단, '#' 줄과 문장 부호 없는 짧은 줄은 소제목).
  --corpus: extract_corpus.py와 같은 manifest(id 열). 문장은 <root>/references/analysis/<id>/sentences.tsv.
  --allow: 원고가 정의한 이름·지표·척도처럼 말뭉치에 없어도 되는 낱말(한 줄에 하나, 소문자 표제어).

출력은 다섯 부분이다. 모두 "확인" 후보이고 점수가 아니다. 고칠지는 지도 검토(단어·문장)와 저자가 정한다.
  1. 수식어: 최상급(JJS·RBS, most/least + 형용사), 비교급, 평가·강조어. 문장마다 짚고 그 낱말의 말뭉치 횟수를 붙인다.
     말뭉치 0회인 수식어는 "말뭉치 0회"로 따로 표시한다(담백한 비교로 바꾸는 것이 기본값).
  2. 특이어(keyness): 초안에서 말뭉치 대비 많이 쓴 표제어(Dunning 로그 우도 G2), 말뭉치에 0회인 형용사·부사.
     --pairs를 주면 수식어–머리말 짝(amod·advmod) 가운데 두 낱말은 말뭉치에 3회 이상 있는데 함께 쓰인 적은 없는
     짝도 참고로 낸다(말뭉치가 작으면 우연히 없는 짝이 많아 기본은 끔).
  3. 문장 짜임 비율: 수동태, 명사화(100단어당), we 주어, 문두 부사어·종속절, 평균 문장 길이.
  4. 응집(구정보 → 신정보): 이웃 문장 명사 표제어 겹침 비율, 주어가 앞 문장의 말을 받는 비율.
     앞 문장과 명사를 하나도 나누지 않는 문장(문단 둘째 문장부터)을 나열한다.
  5. 판정 요약.
가독성 점수(Flesch 등)는 넣지 않는다. 시험에서 우리 초안이 말뭉치보다 쉽게 읽힌다는 값만 나왔고 고칠 근거가 되지 않았다.

비율과 평균은 말뭉치 논문별 값(그 절 문장이 5개 이상인 논문)의 10–90백분위와 견주고, 밖이면 "확인"이다.
말뭉치가 십여 편이면 범위가 흔들리니, 범위 밖이라는 사실만으로 고치지 않는다.
spaCy(en_core_web_sm)가 없거나 --no-spacy면 1·2의 낱말 단위 대용과 3의 평균 문장 길이·수식어 비율만 낸다.
"vs."처럼 글자가 아닌 기호가 섞인 표기는 세지 않는다(그런 표기는 보고 형식 표가 정한다).
말뭉치 분석은 <root>/.cache/check_language/에 저장해 다시 쓴다(manifest, sentences.tsv, 스크립트 판이 바뀌면 다시 만든다).
"""
import csv
import hashlib
import json
import math
import os
import re
import statistics
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_corpus as e  # noqa: E402

VERSION = "1"
# 평가·강조어. 과학 글에서 근거 없이 세기를 올리거나 판단을 얹는 말. 분야가 다르면 --allow로 뺀다.
EVALUATIVE = {
    "notably", "notable", "remarkably", "remarkable", "strikingly", "striking", "substantially", "substantial",
    "considerably", "considerable", "markedly", "marked", "dramatically", "dramatic", "clearly", "clear",
    "highly", "robust", "robustly", "uniform", "uniformly", "crucial", "crucially", "critical", "critically",
    "pivotal", "key", "intriguingly", "interestingly", "importantly", "pronounced", "unique", "uniquely",
    "novel", "comprehensive", "profound", "profoundly", "vital", "essential", "particularly", "especially",
    "extremely", "very", "greatly", "strongly", "powerful", "compelling", "unprecedented", "noteworthy",
    "intricate", "nuanced", "pervasive", "overwhelmingly", "fundamentally", "inherently", "readily",
}
NOMINAL = re.compile(r"(tion|sion|ment|ness|ity|ance|ence)s?$")
CONTENT = {"NOUN", "VERB", "ADJ", "ADV"}


def read_paras(path):
    text = open(path, encoding="utf-8").read()
    text = re.sub(r"(?m)^S\d+\.\s+", "", text)  # 검토용 본문의 문장 번호 "S12. "
    paras = [p.strip() for p in re.split(r"\n\s*\n", text)
             if p.strip() and not p.strip().startswith(("#", "|"))]
    paras = [p for p in paras if not (len(p.split()) < 12 and not re.search(r"[.?!]$", p))]
    return [e.sentences(re.sub(r"\s+", " ", p)) for p in paras]


def corpus_papers(manifests, root, sec):
    """[(논문 id, [[문단 문장, ...], ...]), ...]"""
    out = []
    for man in manifests:
        for r in csv.DictReader(open(man, encoding="utf-8-sig")):
            p = os.path.join(root, "references", "analysis", r["id"], "sentences.tsv")
            if not os.path.exists(p):
                continue
            paras = {}
            with open(p, encoding="utf-8") as f:
                for row in csv.DictReader(f, delimiter="\t"):
                    if row["section"] == sec:
                        paras.setdefault(row["para_id"], []).append(row["sentence"])
            if paras:
                out.append((r["id"], list(paras.values())))
    return out


# ---------- 문장 특징 ----------

def load_nlp(use):
    if not use:
        return None
    try:
        import spacy
        return spacy.load("en_core_web_sm", disable=["ner"])
    except Exception as ex:  # 설치 안 됨, 모델 없음
        print(f"(spaCy를 쓰지 못함: {ex.__class__.__name__}. 낱말 단위 대용으로 진행)")
        return None


def feat_spacy(doc):
    toks = [t for t in doc if not t.is_space]
    words = [t for t in toks if t.is_alpha]
    sup, comp, evalw, mods = [], [], [], []
    for i, t in enumerate(toks):
        low = t.lower_
        if t.tag_ in ("JJS", "RBS") and low not in ("most", "least"):
            sup.append(low)
        elif low in ("most", "least") and i + 1 < len(toks) and toks[i + 1].pos_ in ("ADJ", "ADV"):
            sup.append(f"{low} {toks[i + 1].lower_}")
        elif t.tag_ in ("JJR", "RBR") and low not in ("more", "less"):
            comp.append(low)
        if low in EVALUATIVE:
            evalw.append(low)
        if t.dep_ in ("amod", "advmod") and t.is_alpha and t.head.is_alpha and t.head.pos_ in CONTENT:
            mods.append(f"{t.lemma_.lower()} {t.head.lemma_.lower()}")
    subj = [t for t in toks if t.dep_ in ("nsubj", "nsubjpass")]
    subj_lem = sorted({w.lemma_.lower() for s in subj[:1] for w in s.subtree if w.pos_ in ("NOUN", "PROPN", "PRON")})
    first = toks[0] if toks else None
    return {
        "n": len(words),
        "lemmas": [t.lemma_.lower() for t in words if t.pos_ in CONTENT and not t.is_stop],
        "pos": {t.lemma_.lower(): t.pos_ for t in words if t.pos_ in CONTENT},
        "nouns": sorted({t.lemma_.lower() for t in words if t.pos_ in ("NOUN", "PROPN")}),
        "sup": sup, "comp": comp, "eval": evalw, "mods": mods,
        "passive": any(t.dep_ in ("nsubjpass", "auxpass") for t in toks),
        "nominal": sum(1 for t in words if t.pos_ == "NOUN" and NOMINAL.search(t.lower_) and len(t) > 6),
        "we_subj": any(t.lower_ == "we" for t in subj),
        "fronted": bool(first is not None and (first.pos_ in ("ADP", "ADV", "SCONJ") or first.dep_ in ("advmod", "prep", "mark"))),
        "subj": subj_lem,
    }


def feat_plain(s):
    words = re.findall(r"[A-Za-z][A-Za-z'-]*", s)
    low = [w.lower() for w in words]
    sup = [w for w in low if w.endswith("est") and len(w) > 5 and w not in
           {"interest", "suggest", "request", "manifest", "honest", "modest", "harvest", "protest", "contest",
            "digest", "invest", "arrest", "forest", "earnest", "latest"}]
    return {"n": len(words), "lemmas": low, "pos": {}, "nouns": [], "sup": sup, "comp": [],
            "eval": [w for w in low if w in EVALUATIVE], "mods": [], "passive": False, "nominal": 0,
            "we_subj": False, "fronted": False, "subj": []}


def featurize(paras, nlp):
    flat = [s for p in paras for s in p]
    if nlp is not None:
        feats = [feat_spacy(d) for d in nlp.pipe(flat, batch_size=64)]
    else:
        feats = [feat_plain(s) for s in flat]
    out, i = [], 0
    for p in paras:
        out.append(feats[i:i + len(p)])
        i += len(p)
    return out


def corpus_feats(papers, nlp, cache_dir, key):
    path = os.path.join(cache_dir, key + ".json") if cache_dir else None
    if path and os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    res = {pid: featurize(paras, nlp) for pid, paras in papers}
    if path:
        os.makedirs(cache_dir, exist_ok=True)
        json.dump(res, open(path, "w", encoding="utf-8"), ensure_ascii=False)
    return res


def cache_key(manifests, root, sec, spacy_on):
    h = hashlib.sha256(f"{VERSION}|{sec}|{spacy_on}".encode())
    for man in manifests:
        h.update(open(man, "rb").read())
        for r in csv.DictReader(open(man, encoding="utf-8-sig")):
            p = os.path.join(root, "references", "analysis", r["id"], "sentences.tsv")
            if os.path.exists(p):
                st = os.stat(p)
                h.update(f"{p}|{st.st_size}|{int(st.st_mtime)}".encode())
    return h.hexdigest()[:16]


# ---------- 계수 ----------

def g2(a, b, c, d):
    """초안 a/c, 말뭉치 b/d. Dunning 로그 우도."""
    e1 = c * (a + b) / (c + d)
    e2 = d * (a + b) / (c + d)
    return 2 * ((a * math.log(a / e1) if a else 0) + (b * math.log(b / e2) if b else 0))


def doc_rates(pfeats):
    sents = [f for p in pfeats for f in p]
    n = len(sents) or 1
    words = sum(f["n"] for f in sents) or 1
    pairs = [(p[i - 1], p[i]) for p in pfeats for i in range(1, len(p))]
    np_ = len(pairs) or 1
    r = {
        "평균 문장 길이(단어)": words / n,
        "수동태 문장 %": 100 * sum(f["passive"] for f in sents) / n,
        "명사화 /100단어": 100 * sum(f["nominal"] for f in sents) / words,
        "we 주어 문장 %": 100 * sum(f["we_subj"] for f in sents) / n,
        "문두 부사어·종속절 %": 100 * sum(f["fronted"] for f in sents) / n,
        "최상급 /문장": sum(len(f["sup"]) for f in sents) / n,
        "평가·강조어 /문장": sum(len(f["eval"]) for f in sents) / n,
        "이웃 문장 명사 겹침 %": 100 * sum(bool(set(a["nouns"]) & set(b["nouns"])) for a, b in pairs) / np_,
        "주어가 앞 문장을 받음 %": 100 * sum(bool(set(b["subj"]) & (set(a["nouns"]) | set(a["subj"]))) for a, b in pairs) / np_,
    }
    return r


def pctl(vals, q):
    vals = sorted(vals)
    if not vals:
        return float("nan")
    k = (len(vals) - 1) * q
    lo, hi = math.floor(k), math.ceil(k)
    return vals[lo] + (vals[hi] - vals[lo]) * (k - lo)


# ---------- 보고 ----------

def main(path, sec, manifests, root=".", allow=(), top=12, use_spacy=True, use_cache=True, pairs=False):
    nlp = load_nlp(use_spacy)
    spacy_on = nlp is not None
    paras = read_paras(path)
    dfe = featurize(paras, nlp)
    papers = corpus_papers(manifests, root, sec)
    if not papers:
        print(f"말뭉치에 절 {sec} 문장이 없음: --corpus와 --root를 확인")
        return 0
    cache_dir = os.path.join(root, ".cache", "check_language") if use_cache else None
    cfe = corpus_feats(papers, nlp, cache_dir, cache_key(manifests, root, sec, spacy_on))
    allow = set(allow)
    n_chk = 0
    csents = [f for pid in cfe for p in cfe[pid] for f in p]
    cn = len(csents)
    print(f"초안: 문단 {len(paras)}, 문장 {sum(map(len, paras))} | 말뭉치 절 {sec}: 논문 {len(cfe)}, 문장 {cn}"
          f" | 분석기: {'spaCy en_core_web_sm' if spacy_on else '낱말 단위 대용'}")

    # 1. 수식어
    c_tok = Counter(w for f in csents for k in ("sup", "comp", "eval") for w in f[k])
    print("\n## 1. 수식어 (최상급·비교급·평가어; 괄호는 말뭉치 같은 절 횟수)")
    any_mod = False
    for pi, p in enumerate(dfe, 1):
        for si, f in enumerate(p, 1):
            items = [(k, w) for k in ("sup", "comp", "eval") for w in f[k] if w not in allow]
            if not items:
                continue
            any_mod = True
            lab = {"sup": "최상급", "comp": "비교급", "eval": "평가어"}
            parts = []
            for k, w in items:
                zero = c_tok[w] == 0
                n_chk += zero
                parts.append(f"{lab[k]} '{w}' ({c_tok[w]}{', 말뭉치 0회' if zero else ''})")
            print(f"  P{pi}[{si}] " + "; ".join(parts))
    if not any_mod:
        print("  없음")

    # 2. 특이어
    print("\n## 2. 특이어 (말뭉치 대비)")
    d_lem = Counter(w for p in dfe for f in p for w in f["lemmas"])
    c_lem = Counter(w for f in csents for w in f["lemmas"])
    dn, cnw = sum(d_lem.values()) or 1, sum(c_lem.values()) or 1
    over = []
    for w, a in d_lem.items():
        if w in allow or a < 2 or c_lem[w] == 0 or len(w) < 3:
            continue
        if a / dn > c_lem[w] / cnw:
            over.append((g2(a, c_lem[w], dn, cnw), w, a, c_lem[w]))
    over = [o for o in sorted(over, reverse=True) if o[0] >= 6.63][:top]  # G2 6.63 = p < .01
    print("  많이 쓴 표제어 (G2 ≥ 6.63): " + ("; ".join(f"{w} 초안 {a} / 말뭉치 {b} (G2 {g:.1f})" for g, w, a, b in over) or "없음"))
    pos = {}
    for p in dfe:
        for f in p:
            pos.update(f["pos"])
    zero_style = sorted({w for w in d_lem if c_lem[w] == 0 and w not in allow
                         and (pos.get(w) in ("ADJ", "ADV") if spacy_on else w in EVALUATIVE)})
    print("  말뭉치 0회 형용사·부사: " + (", ".join(zero_style) or "없음"))
    n_chk += len(zero_style)
    if spacy_on and pairs:
        # 말뭉치가 작으면 짝이 없다는 것만으로는 근거가 약하다. 두 낱말이 각각 3회 이상 나오는데 함께 쓰인
        # 적은 없는 짝만 낸다. 요약의 확인 수에는 넣지 않는다(단어 지도 검토가 말뭉치를 검색해 판정한다).
        c_pair = Counter(m for f in csents for m in f["mods"])
        odd = []
        for pi, p in enumerate(dfe, 1):
            for si, f in enumerate(p, 1):
                for m in f["mods"]:
                    a, b = m.split()
                    if c_pair[m] == 0 and c_lem[a] >= 3 and c_lem[b] >= 3 and a not in allow:
                        odd.append(f"P{pi}[{si}] '{m}'")
        print("  (참고) 말뭉치에 없는 수식어–머리말 짝: " + ("; ".join(odd) or "없음"))

    # 3–4. 비율
    print("\n## 3–4. 문장 짜임·응집 (말뭉치 논문별 10–90백분위와 견줌)")
    per = {pid: doc_rates(cfe[pid]) for pid in cfe if sum(map(len, cfe[pid])) >= 5}
    dr = doc_rates(dfe)
    keys = [k for k in dr if spacy_on or k in ("평균 문장 길이(단어)", "최상급 /문장", "평가·강조어 /문장")]
    print(f"| 지표 | 초안 | 말뭉치 10–90백분위 (논문 {len(per)}편) | 판정 |")
    print("|---|---|---|---|")
    for k in keys:
        vals = [r[k] for r in per.values() if k in r]
        if not vals:  # 그 절 문장이 5개 이상인 말뭉치 논문이 없음
            print(f"| {k} | {dr[k]:.1f} | 범위 없음 | |")
            continue
        lo, hi = pctl(vals, .1), pctl(vals, .9)
        # 한쪽만 문제인 지표: 응집은 낮을 때만, 최상급·평가어는 높을 때만 확인한다.
        if k in ("이웃 문장 명사 겹침 %", "주어가 앞 문장을 받음 %"):
            out = dr[k] < lo
        elif k in ("최상급 /문장", "평가·강조어 /문장"):
            out = dr[k] > hi
        else:
            out = not (lo <= dr[k] <= hi)
        flag = "확인" if out else ""
        n_chk += out
        print(f"| {k} | {dr[k]:.1f} | {lo:.1f}–{hi:.1f} | {flag} |")
    if spacy_on:
        cold = []
        for pi, p in enumerate(dfe, 1):
            for si in range(1, len(p)):
                if not set(p[si - 1]["nouns"]) & set(p[si]["nouns"]):
                    cold.append(f"P{pi}[{si + 1}]")
        print("\n  앞 문장과 명사를 나누지 않는 문장 (연결 확인 후보; 지시어·같은 뜻 다른 말이면 괜찮음): "
              + (", ".join(cold) or "없음"))

    print(f"\n## 5. 요약\n확인 {n_chk} (말뭉치 0회 수식어, 말뭉치 0회 형용사·부사, 범위 밖 지표의 합. 점수가 아니다)")
    return 0


def parse(argv):
    pos, man, root, allow, top, sp, cache, pairs = [], [], ".", [], 12, True, True, False
    it = iter(argv)
    for a in it:
        if a == "--pairs":
            pairs = True
        elif a == "--corpus":
            man.append(next(it))
        elif a == "--root":
            root = next(it)
        elif a == "--allow":
            allow = [l.strip().lower() for l in open(next(it), encoding="utf-8") if l.strip() and not l.startswith("#")]
        elif a == "--top":
            top = int(next(it))
        elif a == "--no-spacy":
            sp = False
        elif a == "--no-cache":
            cache = False
        else:
            pos.append(a)
    return pos, man, root, allow, top, sp, cache, pairs


if __name__ == "__main__":
    pos, man, root, allow, top, sp, cache, pairs = parse(sys.argv[1:])
    if len(pos) != 2 or pos[1] not in ("I", "M", "R", "D") or not man:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(pos[0], pos[1], man, root, allow, top, sp, cache, pairs))
