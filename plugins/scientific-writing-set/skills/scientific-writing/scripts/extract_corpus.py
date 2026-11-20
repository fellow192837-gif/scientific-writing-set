"""말뭉치 PDF를 절·문단·문장으로 나누고 문장 표를 만든다.

쓰는 법: python -I -X utf8 extract_corpus.py <manifest.csv> <프로젝트 루트> [id ...]
manifest 열: id, pdf(프로젝트 루트 기준 경로), sha256
출력: <루트>/references/analysis/<id>/text.md, sentences.tsv

판정 방식 (2026-11-01 개정, 개정 이유는 harness/CHANGELOG.md):
- 글자 단위(span)로 읽는다. 본문 글꼴은 문서에서 글자 수가 가장 많은, 굵지 않은 글자 크기다.
- 절 머리글은 "Discussion" 머리글과 같은 글꼴·크기인 줄만 인정한다. 구조화 초록의
  RESULTS·Background 같은 머리글은 글꼴·크기가 달라서 절로 잡히지 않는다.
- Introduction 머리글이 없는 논문은 첫 절 머리글 앞의 본문 글꼴 문단을 Introduction으로 본다.
- Limitations, Conclusion(s)는 Discussion 안의 소제목으로 둔다(별도 절로 빼지 않는다).
- 본문 글꼴이 아닌 짧은 줄은 소제목으로 기록하고, 긴 덩어리(초록, 소속, 표, Key Points)는 뺀다.
- 문단은 블록 안에서도 첫 줄 들여쓰기로 나누고, 블록·단·쪽이 바뀌는 곳에서 문장이 끝나지
  않았으면 이어 붙이고 "경계 불확실"로 표시한다.
- 줄 끝 하이픈은 이은 단어가 문서 안에 하이픈 없이 나오면 지우고, 아니면 남긴다.
태·시제·인용 수는 규칙 기반 근삿값이다.
"""
import csv
import hashlib
import os
import re
import sys
from collections import Counter

import pymupdf

SECTIONS = [
    ("I", r"(introduction|background)"),
    ("M", r"(methods?|materials? and methods?|methods? and materials?|patients and methods|subjects and methods|participants and methods)"),
    ("R", r"results?"),
    ("D", r"(discussion|general discussion)"),
    ("Dsub", r"(conclusions?|limitations?|limitations and future directions|strengths and limitations"
             r"|limitations and strengths)"),
    ("X", r"(references|acknowledg\w*|funding.*|author contributions?|conflicts? of interest|credit author.*"
          r"|declaration of (generative|ai).*|role of the funding.*|ethic(s|al) (statement|approval).*|data statement"
          r"|declaration of competing interest|data availability( statement)?|supplementary (material|information)"
          r"|abbreviations|ethics approval.*|article information|competing interests?|declarations"
          r"|consent for publication|appendix|footnotes|additional information)"),
]
NUMPREFIX = r"(?:[0-9]+(?:\.[0-9]+)*\.?\s*(?:\|\s*)?|[IVX]+\.\s*)?"  # "2.1.", "II.", "1 | " (Wiley)
# 그림·표 설명: "Figure 2." "Fig. 2 |" "Table 1:"처럼 번호 뒤에 구두점이 온다. "Table 2 summarizes"는 본문이다.
CAPTION = re.compile(r"^((fig(ure)?\.?|table|supplementary (fig|table)|multimedia appendix)\s*S?\d+[A-Za-z]?\s*[.:|]"
                     r"|key\s?words\b|abbreviations\b)", re.I)
ABBREV = re.compile(r"\b(et al|e\.g|i\.e|Fig|Figs|vs|approx|No|Eq|cf|Dr|Inc|Ltd|ca|Ref|Refs|Suppl|Vol|pp|resp|min|max"
                    r"|St|Jr|Co|Corp)\.")
# 이니셜: 다음이 또 다른 이니셜("J. W.", "J.-W.")이거나 쉼표·이니셜이 붙는 성("J. Smith,")일 때만.
# "for each K. The retained model"처럼 변수 한 글자로 끝나는 문장을 나누지 못하던 문제(2026-11-02)
INITIAL = re.compile(r"(?<![\w.])([A-Z])\.(?=\s?(?:[A-Z]\.|-[A-Z]|[A-Z][a-z]+(?:,|\s(?:and|&)\s|\s[A-Z]\.)))")
CONNECTIVES = ["However", "Therefore", "Thus", "Moreover", "Furthermore", "In addition", "Additionally",
               "Notably", "Importantly", "Specifically", "In contrast", "Consequently", "Taken together",
               "Together", "Finally", "First", "Second", "Third", "Indeed", "Given", "Although", "While",
               "Whereas", "Despite", "Accordingly", "Similarly", "Likewise", "Nevertheless", "Nonetheless",
               "As such", "Hence", "Then", "Next", "Lastly", "Overall"]
IRREGULAR_PP = ("done|made|taken|given|shown|seen|known|found|held|set|run|built|chosen|drawn|written|"
                "kept|left|told|thought|brought|sought|caught|read|led|met|paid|put|split|spent|sent")
PASSIVE = re.compile(r"\b(am|is|are|was|were|be|been|being)\s+((\w+ly|then|also|further|first|not|subsequently|additionally|thus)\s+)?"
                     r"([\w-]*\w+ed|" + IRREGULAR_PP + r")\b", re.I)
BRITISH = re.compile(r"\b(modell(ed|ing)|behaviour\w*|analys(e|ed|ing)\b|colour\w*|centre\w*|\w+is(ed|ing|ation)\b"
                     r"|programme|labelled|labelling|travelled|favour\w*|neighbour\w*|tumour\w*)", re.I)
BRITISH_FALSE = re.compile(r"^(raised|praised|poised|promised|surprised|revised|advised|devised|noised|exercised"
                           r"|supervised|compromised|comprised|premised|televised|disguised|analysis\w*|basis"
                           r"|diagnosis\w*|hypothesis\w*|synthesis\w*|emphasis\w*|crisis\w*|thesis\w*|axis\w*|praising"
                           r"|raising|rising|arising|comprising|supervising|exercising|promising|surprising|advising"
                           r"|precised|advertis\w*|paralysis\w*|dialysis\w*|prognosis\w*|organis\w*_|noise\w*|nois\w*|wise\w*)$", re.I)
END = re.compile(r"[.?!:]['’”\")\]]*\s*(?:\^?\d{1,3}(?:\s?[,–-]\s?\d{1,3})*)?\s*$")
HYPHEN_PREFIX = {"self", "non", "cross", "well", "long", "short", "high", "low", "semi", "mid", "age", "sex"}
# 문단 병합 판정용 문장 끝: 쌍점으로 끝난 줄은 목록·수치가 이어지므로 끝으로 보지 않는다
END_MERGE = re.compile(r"[.?!]['’”\")\]]*\s*(?:\^?\d{1,3}(?:\s?[,–-]\s?\d{1,3})*)?\s*$")
NUMERIC = re.compile(r"^[\d\s.,()%±–\-]+$")
NAMES = {"I": "Introduction", "M": "Methods", "R": "Results", "D": "Discussion"}


def section_of(text):
    t = re.sub(r"\s+", " ", text).strip().rstrip(":.").strip()
    if not t or len(t) > 60:
        return None
    for key, pat in SECTIONS:
        if re.fullmatch(NUMPREFIX + pat, t, re.I):
            return key
    return None


def is_bold(span):
    return bool(span["flags"] & 16) or bool(re.search(r"bold|semibold|black|heavy|\.B$", span["font"], re.I))


def span_text(span):
    """글자 사이 간격으로 빠진 띄어쓰기를 되살린다(양쪽 맞춤 줄에서 공백이 사라진 PDF)."""
    txt = "".join(c["c"] for c in span["chars"])
    if not re.search(r"[A-Za-z]{18,}", txt):
        return txt
    out, prev = [], None
    for c in span["chars"]:
        if prev is not None and c["c"] != " " and prev["c"] != " " \
                and c["bbox"][0] - prev["bbox"][2] > span["size"] * 0.12:
            out.append(" ")
        out.append(c["c"])
        prev = c
    return "".join(out)


def is_italic(span):
    return bool(span["flags"] & 2) or bool(re.search(r"ital|oblique|-it$|\.I$", span["font"], re.I))


def read_pages(doc):
    """쪽마다 (너비, 높이, 블록). 블록 = {bbox, lines:[{bbox, spans:[(text, size, font, bold, italic)]}]}.

    PDF의 한 "줄"에 여러 시각적 줄이 들어 있는 경우(MDPI 등)가 있어, span이 왼쪽으로 되돌아가면
    새 줄로 나눈다. 공백만 있는 span은 버리지 않고 앞 글자 뒤의 공백으로 붙인다.
    """
    pages = []
    for page in doc:
        d = page.get_text("rawdict")
        blocks = []
        for b in d["blocks"]:
            if b["type"] != 0:
                continue
            lines = []
            for l in b["lines"]:
                cur, prev_size, prev_x1, cur_x0 = [], None, None, None
                vis = []
                for s in l["spans"]:
                    t = span_text(s)
                    x0, y0, x1, y1 = s["bbox"]
                    if not t.strip():
                        if cur and t:
                            cur[-1] = (cur[-1][0] + " ",) + cur[-1][1:]
                        continue
                    if prev_x1 is not None and x0 < prev_x1 - 2 and cur:
                        vis.append((cur_x0, cur))
                        cur, prev_size = [], None
                    if not cur:
                        cur_x0 = x0
                    prev_x1 = x1
                    sup = (s["flags"] & 1) or (prev_size is not None and s["size"] < prev_size * 0.8)
                    if sup and re.fullmatch(r"[\d,–\-\s]+[a-z]?", t.strip()):
                        # 위첨자 인용 번호: ^번호로 적고 앞 글자의 크기·글꼴을 물려받는다
                        ref = cur[-1] if cur else (t, s["size"] / 0.7, s["font"], False, False)
                        cur.append(("^" + t.strip() + " ",) + ref[1:])
                        continue
                    if cur and prev_size is not None and s["size"] > prev_size * 1.25 and not cur[-1][0].endswith(" "):
                        cur[-1] = (cur[-1][0] + " ",) + cur[-1][1:]
                    prev_size = s["size"]
                    cur.append((t, s["size"], s["font"], is_bold(s), is_italic(s)))
                if cur:
                    vis.append((cur_x0, cur))
                for vx0, spans in vis:
                    lines.append({"bbox": (vx0,) + tuple(l["bbox"][1:]), "spans": spans})
            if lines:
                blocks.append({"bbox": b["bbox"], "lines": lines})
        pages.append((page.rect.width, page.rect.height, blocks))
    return pages


def body_size(pages):
    """본문 글자 크기. 마지막 값을 body_size.value에 둔다(머리글 판정에서 씀)."""
    cnt = Counter()
    exact = {}
    for _, _, blocks in pages:
        for b in blocks:
            for l in b["lines"]:
                for t, size, font, bold, *_ in l["spans"]:
                    if not bold:
                        k = round(size * 2) / 2
                        cnt[k] += len(t)
                        exact.setdefault(k, Counter())[round(size, 2)] += len(t)
    # 0.5pt 단위로 묶어 고른 뒤, 그 묶음에서 가장 많은 실제 크기를 돌려준다. 묶음 값(예: 7.8pt → 8.0)을
    # 그대로 쓰면 is_body의 0.2pt 허용 범위를 벗어나 본문이 하나도 잡히지 않는다(Cereb Cortex 7.8pt,
    # Psychol Med 9.75pt, 2026-11-07).
    def real(k):
        return exact[k].most_common(1)[0][0]
    top = cnt.most_common(1)[0][0]
    body_size.value = real(top)
    # 둘째 본문 크기: Methods를 본문보다 작게 조판하는 학술지(Mol Psychiatry 등). 비굵은 글자의 15% 이상이고
    # 본문보다 1.5pt 이내로 작은 크기만 인정한다(참고문헌·표의 더 작은 글자는 제외).
    tot = sum(cnt.values())
    body_size.candidates = {real(k) for k, v in cnt.items()
                            if k != top and v >= 0.15 * tot and 0 < top - k <= 1.5}
    body_size.extra = set()  # 기본은 한 크기. paragraphs()가 M·R이 비었을 때만 candidates를 켠다
    return body_size.value


def is_body(span, body):
    if span[3]:
        return False
    if abs(span[1] - body) < 0.2:
        return True
    return any(abs(span[1] - x) < 0.2 for x in getattr(body_size, "extra", ()))


def leading_segments(spans, body):
    """줄 앞쪽의 본문 아닌 글자를 글꼴이 바뀌는 곳에서 나눠 (text, size, font, n_spans)로 돌려준다."""
    segs = []
    for sp in spans:
        t, size, font, bold = sp[:4]
        if is_body(sp, body) and t.strip():
            break
        if segs and segs[-1][2] == font and abs(segs[-1][1] - size) < 0.3:
            segs[-1] = (segs[-1][0] + t, size, font, segs[-1][3] + 1)
        else:
            segs.append((t, size, font, 1))
    return [(re.sub(r"\s+", " ", s[0]).strip(), s[1], s[2], s[3]) for s in segs if s[0].strip()]


def heading_style(pages, body):
    """Discussion 머리글의 (크기, 글꼴). 여럿이면 가장 큰 것."""
    cands = []
    for _, _, blocks in pages:
        for b in blocks:
            for l in b["lines"]:
                for seg in leading_segments(l["spans"], body):
                    if section_of(seg[0]) == "D":
                        cands.append((seg[1], seg[2]))
    return max(cands, key=lambda c: c[0]) if cands else None


def is_section_heading(seg, hstyle, key):
    if key == "X":
        return seg[1] >= body_size.value - 0.35  # 본문보다 작은 ARTICLE INFORMATION·REFERENCES 쪽글은 무시
    if key == "Dsub" or hstyle is None:
        return True  # Discussion 안의 소제목은 크기가 더 작을 수 있다
    return seg[2] == hstyle[1] and abs(seg[1] - hstyle[0]) < 0.3


def ordered_blocks(pages):
    norm = lambda s: re.sub(r"\d+", "#", re.sub(r"\s+", " ", s).strip().lower())[:80]
    btext = lambda b: " ".join(s[0] for l in b["lines"] for s in l["spans"])
    rep = Counter(norm(btext(b)) for _, _, blocks in pages for b in blocks)
    repeated = {k for k, c in rep.items() if c >= 3}
    out = []
    for pno, (w, h, blocks) in enumerate(pages):
        kept = []
        for b in blocks:
            x0, y0, x1, y1 = b["bbox"]
            txt = btext(b)
            if norm(txt) in repeated:
                continue
            if (y1 < h * 0.06 or y0 > h * 0.94) and len(txt) < 200:
                continue
            kept.append(b)
        # 전폭 블록(제목·표·뒷부분 정보)을 띠의 경계로 삼아, 띠마다 왼쪽 단 → 오른쪽 단 순서로 읽는다.
        # 2단 쪽 아래의 전폭 Acknowledgments가 오른쪽 단 본문보다 먼저 읽히던 문제(JMIR) 때문.
        wide_y = sorted(b["bbox"][1] for b in kept if b["bbox"][2] - b["bbox"][0] > w * 0.6)
        for b in kept:
            x0, y0, x1, y1 = b["bbox"]
            if x1 - x0 > w * 0.6:
                key = (wide_y.index(y0), 1, 0, y0, x0)
                col = 0
            else:
                col = 0 if x0 < w * 0.45 else 1
                above = [i for i, wy in enumerate(wide_y) if 0 <= wy - y1 < 25]
                is_head = not any(is_body(sp, body_size.value) for l in b["lines"] for sp in l["spans"])
                if above and y1 - y0 < 30 and is_head:
                    # 전폭 블록 바로 위의 짧은 머리글(예: Acknowledgments)은 그 전폭 블록과 함께 읽는다
                    key = (above[0], 1, 0, y0 - 0.1, x0)
                else:
                    key = (sum(1 for wy in wide_y if wy < y0), 0, col, y0, x0)
            out.append(((pno,) + key, (pno, col, y0, x0, b)))
    out.sort(key=lambda r: r[0])
    return [r[1] for r in out]


def doc_vocab(pages):
    words = Counter()
    for _, _, blocks in pages:
        for b in blocks:
            for l in b["lines"]:
                line = "".join(s[0] for s in l["spans"]).strip()
                if line.endswith("-"):
                    line = line.rsplit(" ", 1)[0] if " " in line else ""
                for w in re.findall(r"(?<![-\w])[A-Za-z]{2,}(?![-\w])", line):
                    words[w.lower()] += 1
                for w in re.findall(r"[A-Za-z]+-[A-Za-z]+", line):
                    words[w.lower()] += 1
    return words


def join_lines(parts, vocab):
    text = ""
    glue = False
    for p in parts:
        soft = p.rstrip().endswith("­")
        p = p.replace("­", "").replace("ﬁ", "fi").replace("ﬂ", "fl").replace("​", "")
        p = re.sub(r"\s+", " ", p).strip()
        if not p:
            continue
        m = re.search(r"([A-Za-z]+)-$", text)
        if m and re.match(r"[a-z]", p):
            w1, w2 = m.group(1).lower(), re.match(r"[A-Za-z]+", p).group(0).lower()
            joined = w1 + w2
            if joined in vocab or any(v.startswith(joined) for v in vocab if len(joined) >= 6):
                keep = False
            elif f"{w1}-{w2}" in vocab or w1 in HYPHEN_PREFIX:
                keep = True
            else:
                keep = w1 in vocab and w2 in vocab and len(w1) > 2
            text = (text + p) if keep else (text[:-1] + p)
            glue = soft  # 이 줄도 소프트 하이픈으로 끝날 수 있다(Moon 2026 "early-/onset … How­/ever")
            continue
        text = (text + p) if glue else ((text + " " + p) if text else p)
        glue = soft  # 줄 끝 소프트 하이픈: 다음 줄과 띄어 쓰지 않고 붙인다
    return text.strip()


def line_pitch(pages, body):
    """본문 줄 간격(같은 블록 안 연속 줄 y 차이의 중앙값)."""
    diffs = []
    for _, _, blocks in pages:
        for b in blocks:
            ys = [l["bbox"][1] for l in b["lines"] if any(is_body(sp, body) for sp in l["spans"])]
            diffs += [y2 - y1 for y1, y2 in zip(ys, ys[1:]) if 0.8 * body < y2 - y1 < 2.5 * body]
    diffs.sort()
    return diffs[len(diffs) // 2] if diffs else body * 1.4


def raw_paragraphs(pages, body, hstyle):
    vocab = doc_vocab(pages)
    pitch = line_pitch(pages, body)
    blocks_all = ordered_blocks(pages)
    margin, n_ind, n_multi = {}, 0, 0
    for pno, col, _, _, b in blocks_all:
        xs = [l["bbox"][0] for l in b["lines"] if any(is_body(sp, body) for sp in l["spans"])]
        if len(xs) >= 3:
            margin[(pno, col)] = min(margin.get((pno, col), 1e9), min(xs))
            n_multi += 1
            n_ind += xs[0] > min(xs[1:]) + 4
    indent_style = n_multi > 0 and n_ind / n_multi >= 0.3  # 문단 첫 줄을 들여쓰는 조판인가
    paras = []
    st = {"section": None, "sub": None, "seen": False}
    cur = None

    def close():
        nonlocal cur
        if cur and cur["parts"]:
            cur["text"] = join_lines(cur["parts"], vocab)
            cur["font"] = cur["fonts"].most_common(1)[0][0] if cur["fonts"] else ""
            paras.append(cur)
        cur = None

    def heading(key, text):
        close()
        text = re.sub(r"\s+", " ", text).strip().rstrip(":.")
        if key == "Dsub":
            if st["section"] in NAMES:
                st["section"], st["sub"] = "D", text
        else:
            st["section"], st["sub"], st["base"] = key, None, None
            if key in NAMES:
                st["seen"] = True

    def subheading(text):
        close()
        st["sub"] = re.sub(r"\s+", " ", text).strip().rstrip(":.")
        st["base"] = st["sub"]

    def can_sub(text, size):
        # 그림 속 글자(예: "X Y Z", 축 이름)를 소제목으로 잡지 않도록 네 글자 이상 단어를 요구한다
        return st["seen"] and st["section"] in NAMES and len(text) <= 90 and size >= body - 0.6 \
            and not NUMERIC.match(text) and not CAPTION.match(text) and bool(re.search(r"[A-Za-z]{4,}", text))

    dropcap = ""
    sub_line = False  # 앞 줄 전체가 소제목이었는가 (블록을 넘어 이어질 수 있다)
    last = None  # 앞 본문 블록 (쪽, 단, 아래 y, 왼쪽 x)
    for pno, col, y, x, b in blocks_all:
        bx0 = b["bbox"][0]
        if len(b["lines"]) == 1 and len(b["lines"][0]["spans"]) == 1:
            sp = b["lines"][0]["spans"][0]
            if re.fullmatch(r"[A-Z]", sp[0].strip()) and sp[1] > 2 * body:
                dropcap = sp[0].strip()  # 첫 글자 장식(드롭캡)
                continue
        spans_all = [s for l in b["lines"] for s in l["spans"]]
        all_text = re.sub(r"\s+", " ", " ".join(s[0] for s in spans_all)).strip()
        body_chars = sum(len(s[0]) for s in spans_all if is_body(s, body))
        total = sum(len(s[0]) for s in spans_all)
        if CAPTION.match(all_text):
            continue
        line_texts = [re.sub(r"\s+", " ", "".join(sp[0] for sp in l["spans"])).strip() for l in b["lines"]]
        numbered = bool(re.match(r"^\d+(\.\d+)*\.?\s*[A-Z]", all_text))
        styled = all(sp[3] or sp[4] for sp in spans_all)
        heading_block = len(all_text) <= 160 and all(len(t) <= 90 for t in line_texts) \
            and not END.search(all_text) and (numbered or styled) and not looks_like_table(all_text)
        if body_chars < 0.5 * total or heading_block:
            # 본문 글꼴이 아닌 덩어리나 소제목 블록: 줄마다 머리글·소제목을 판정하고,
            # 긴 덩어리(초록·표·소속·Key Points)는 버린다.
            if len(all_text) <= 160 and not looks_like_table(all_text):
                subs = []
                for l, t in zip(b["lines"], line_texts):
                    if not t:
                        continue
                    segs = leading_segments(l["spans"], body) or [(t, l["spans"][0][1], l["spans"][0][2], 1)]
                    key = section_of(t)
                    if key and (is_section_heading(segs[0], hstyle, key) or (heading_block and re.match(r"^\d+\.?\s", t))):
                        if subs:
                            subheading(" > ".join(subs))
                            subs = []
                        heading(key, t)
                    elif not END.search(t) and can_sub(t, segs[0][1]):
                        if subs and not re.match(r"^\d", t):
                            subs[-1] += " " + t  # 두 줄로 넘어간 소제목
                        else:
                            subs.append(t)
                if subs:
                    subheading(" > ".join(subs))
            continue
        prev_line = None
        # 같은 단에서 바로 다음 줄 간격으로 이어지고 들여쓰지 않은 블록은 앞 문단의 계속이다
        # (JAMA처럼 줄마다 블록이 나뉘는 PDF). 문단 경계는 들여쓰기나 넓은 줄 간격으로만 인정한다.
        first_x = b["lines"][0]["bbox"][0]
        cont_block = last is not None and last[0] == pno and last[1] == col \
            and 0 < b["lines"][0]["bbox"][1] - last[2] < pitch * 1.3 and first_x <= last[3] + 2
        last = (pno, col, b["lines"][-1]["bbox"][1], min(l["bbox"][0] for l in b["lines"]))
        for li, l in enumerate(b["lines"]):
            spans = l["spans"]
            consumed_spans = 0
            consumed = False
            if sub_line:
                segs = leading_segments(spans, body)
                if not segs:
                    its = []
                    for sp in spans:
                        if not sp[4] or sp[0].startswith("^"):
                            break
                        its.append(sp)
                    if its:
                        segs = [(re.sub(r"\s+", " ", "".join(x[0] for x in its)).strip(), its[0][1], its[0][2], len(its))]
                if segs and can_sub(segs[0][0], segs[0][1]) and not section_of(segs[0][0]):
                    # 앞 줄이 절 머리글이면 새 소제목, 소제목이면 두 줄에 걸친 소제목
                    seg_t = segs[0][0].rstrip(".:")
                    st["sub"] = seg_t if st["sub"] is None else st["sub"] + " " + seg_t
                    consumed_spans, consumed = segs[0][3], True
                    sub_line = consumed_spans >= len([x for x in spans if x[0].strip()])  # 줄 전체면 다음 줄도 볼 수 있다
                else:
                    sub_line = False
            elif li == 0 or (prev_line is not None and END.search(prev_line)):
                for seg in leading_segments(spans, body):
                    key = section_of(seg[0])
                    if key and is_section_heading(seg, hstyle, key):
                        heading(key, seg[0])
                    elif can_sub(seg[0], seg[1]) and (len(spans) > consumed_spans + seg[3]
                                                      or (li < len(b["lines"]) - 1 and not END.search(seg[0]))):
                        subheading(seg[0])  # 첫머리 굵은 소제목(run-in)
                    else:
                        break
                    consumed_spans += seg[3]
                    consumed = True
            # leading_segments가 빈 span을 건너뛰지 않으므로 span 개수로 걷어낸다
            rest = [s for s in spans if s[0].strip()][consumed_spans:]
            text = "".join(s[0] for s in rest)
            if not text.strip():
                sub_line = consumed
                prev_line = None
                continue
            if dropcap:
                text, dropcap = dropcap + text.lstrip(), ""
            # 들여쓰기: 새 행(앞 줄보다 아래)에서 블록 왼쪽보다 오른쪽에서 시작. 같은 행이 두 줄로 저장된 PDF(Kim)가 있다
            new_row = li > 0 and l["bbox"][1] > b["lines"][li - 1]["bbox"][1] + 0.5 * body
            indented = new_row and l["bbox"][0] > bx0 + 4
            starts_para = cur is None or consumed \
                or (li == 0 and not cont_block and bool(END_MERGE.search(join_lines(cur["parts"], vocab)))
                    and not re.match(r"[a-z]", text.strip())) \
                or (indented and prev_line is not None and END_MERGE.search(prev_line))
            at_sentence = starts_para or (cur is not None and bool(END_MERGE.search(join_lines(cur["parts"], vocab))))
            if at_sentence and st["seen"] and st["section"] in NAMES:
                it = []
                numpre = bool(rest) and bool(re.fullmatch(r"\s*\d+(\.\d+)*\.?\s*", rest[0][0])) and len(rest) > 1 and rest[1][4]
                for k, sp in enumerate(rest):
                    if (not sp[4] and not (numpre and k == 0)) or sp[0].startswith("^"):
                        break
                    it.append(sp[0])
                it_text = re.sub(r"\s+", " ", "".join(it)).strip()
                it_core = re.sub(r"^\d+(\.\d+)*\.?\s*", "", it_text)
                numpre = numpre or (it_core != it_text and bool(it_core))
                after = "".join(sp[0] for sp in rest[len(it):]).strip()
                whole_line = bool(it) and len(it) == len(rest)
                colon_after = after.startswith(":")
                if not starts_para and not (colon_after or it_text.endswith(":")):
                    it = []  # 문단 중간 줄 첫머리라면 쌍점이 붙은 run-in 소제목만 인정
                if it and (len(it) < len(rest) or whole_line) and (it_core[:1].isupper() or it_text.endswith(":") or colon_after) \
                        and (whole_line or colon_after or after[:1].isupper() or after[:1] == "(") \
                        and len(it_text) <= 90 and (numpre or not re.search(r"[.?!]$", it_text.rstrip(":"))) \
                        and (2 <= len(it_text.split()) or it_text.endswith(":") or whole_line):
                    # 첫머리 기울임꼴 소제목(run-in, 본문과 같은 크기)
                    base = st.get("base") or st["sub"]
                    if numpre and base:
                        # 번호 소제목: 같은 깊이 이상의 번호가 붙은 상위 소제목은 이어 붙이지 않는다
                        depth = lambda t: len(re.match(r"^(\d+(?:\.\d+)*)", t).group(1).split(".")) if re.match(r"^\d", t) else 0
                        if depth(base) >= depth(it_text):
                            base = None
                    close()
                    st["base"] = base
                    st["sub"] = (base + " > " if base else "") + it_text.rstrip(".:")
                    rest = rest[len(it):]
                    if colon_after:
                        rest = [(rest[0][0].lstrip()[1:],) + tuple(rest[0][1:])] + rest[1:]
                    text = "".join(sp[0] for sp in rest)
                    consumed = True
                    if whole_line:
                        sub_line = True  # 다음 줄 첫머리 기울임꼴은 이 소제목의 계속
                        prev_line = None
                        continue
            if cur is None and not consumed and li == 0 and re.match(r"[a-z]", text.strip()) and paras \
                    and paras[-1]["sec"] == st["section"] and not END_MERGE.search(paras[-1]["text"]):
                # 문장 중간에 그림·표 글자가 끼어 앞 문단이 닫혔다: 앞 문단을 다시 열어 잇는다
                cur = paras.pop()
                st["sub"] = cur["sub"]
                cur["flags"].append("그림·표 건너 병합")
            if cur is not None and not consumed and li == 0:
                prev_text = join_lines(cur["parts"], vocab)
                moved = cur["page"] != pno or cur["col"] != col
                flush = first_x <= margin.get((pno, col), first_x) + 2
                lower_start = bool(re.match(r"[a-z]", text.strip()))
                if cur["sec"] == st["section"] and (not END_MERGE.search(prev_text) or cont_block or lower_start
                                                    or (moved and indent_style and flush)):
                    if moved:
                        cur["flags"].append("단·쪽 넘김 병합")
                    cur["page"], cur["col"] = pno, col
                    cur["parts"].append(text)
                    for sp in rest:
                        cur["fonts"][sp[2]] += len(sp[0])
                    prev_line = text
                    continue
            if cur is None or consumed or li == 0 or (indented and prev_line is not None and END_MERGE.search(prev_line)):
                moved_new = li == 0 and not consumed and cur is not None and cur["sec"] == st["section"] \
                    and (cur["page"] != pno or cur["col"] != col) and not indent_style
                close()
                cur = {"sec": st["section"], "sub": st["sub"], "parts": [], "page": pno, "col": col,
                       "first_page": pno + 1, "flags": ["단·쪽 첫 문단(앞 문단과 이어질 수 있음)"] if moved_new else [],
                       "fonts": Counter(),
                       "pre": not st["seen"]}
            cur["parts"].append(text)
            for sp in rest:
                cur["fonts"][sp[2]] += len(sp[0])
            prev_line = text
    close()
    return paras


def looks_like_table(t):
    t = re.sub(r"\s+", " ", t).strip()
    # 숫자가 많아도 소문자 단어가 넷 이상 이어지면 문장(통계 보고 문단)으로 본다
    return len(t) > 0 and sum(ch.isalpha() for ch in t) / len(t) < 0.5 and not re.search(r"(\b[a-z]{2,}\b[ ,]+){4}", t)


def paragraphs(doc):
    pages = read_pages(doc)
    body = body_size(pages)
    hstyle = heading_style(pages, body)
    paras = raw_paragraphs(pages, body, hstyle)
    secs = {p["sec"] for p in paras}
    if ("M" not in secs or "R" not in secs) and body_size.candidates:
        # 예비 규칙: Methods를 본문보다 작게 조판하는 학술지(Mol Psychiatry 등). 기본 추출에서 M이나 R이
        # 비었을 때만 둘째 본문 크기를 켜고 다시 읽는다. 랩 12편에는 적용되지 않는다(2026-11-02 확인).
        body_size.extra = body_size.candidates
        paras = raw_paragraphs(pages, body, hstyle)
        body_size.extra = set()
    has_intro = any(p["sec"] == "I" for p in paras)
    fonts = Counter()
    for p in paras:
        fonts[p["font"]] += len(p["text"])
    body_font = fonts.most_common(1)[0][0]
    out = []
    for p in paras:
        # 머리글 없는 Introduction: 첫 절 머리글 앞에서 본문 글꼴로 쓴 문단만 (초록·요약 상자는 글꼴이 다르다)
        if p["pre"] and p["sec"] is None and not has_intro and p["font"] == body_font:
            p["sec"] = "I"
            p["flags"].append("머리글 없는 Introduction")
        if p["sec"] not in NAMES or looks_like_table(p["text"]) or len(p["text"]) < 25:
            continue
        out.append(p)
    return out, body, hstyle


def sentences(text):
    protected = ABBREV.sub(lambda m: m.group(0).replace(".", "․"), text)
    protected = INITIAL.sub(lambda m: m.group(1) + "․", protected)
    protected = re.sub(r"\b([vV]|ver|ed|eds)\.(?=\s?\d)", lambda m: m.group(1) + "․", protected)  # "CONN toolbox v. 22"
    protected = re.sub(r"(?<=\d)\.(?=\d)", "․", protected)  # 25.2.5 같은 버전 번호도 한 번에
    protected = re.sub(r"(?<=\s)\.(\d)", lambda m: "․" + m.group(1), protected)  # APA식 소수 ".005"
    parts = re.split(r"(?<=[.?!])['’”\")\]]?(?:\s?\^?\d{1,3}(?:\s?[,–-]\s?\d{1,3})*)?\s+(?=[A-Z(“\"]|\[(?![\d,–\-\s]+\]))", protected)
    return [p.replace("․", ".").strip() for p in parts if p.strip()]


def features(s):
    words = s.split()
    low = s.lower()
    first_conn = next((c for c in CONNECTIVES if s.startswith(c + " ") or s.startswith(c + ",")), "")
    if re.search(r"\b(was|were|had|did)\b", low) or re.search(r"\b\w+ed\b", low) and not re.search(r"\b(is|are|has|have)\b", low):
        tense = "past"
    elif re.search(r"\b(is|are|has|have|does|do)\b", low):
        tense = "present"
    else:
        tense = "?"
    cites = len(re.findall(r"\([^()]*\b(19|20)\d{2}[a-z]?\)", s)) + len(re.findall(r"\[\d+(?:[,–-]\s?\d+)*\]", s)) \
        + len(re.findall(r"\^\d", s))
    brit = [m.group(0) for m in BRITISH.finditer(s) if not BRITISH_FALSE.match(m.group(0))]
    return {
        "words": len(words),
        "voice": "passive" if PASSIVE.search(s) else "active",
        "first_word": re.sub(r"\W", "", words[0]) if words else "",
        "first_connective": first_conn,
        "tense": tense,
        "citations": cites,
        "has_number": int(bool(re.search(r"\d", s))),
        "british": ";".join(brit),
        "these": int(bool(re.search(r"\bthese\b", low))),
    }


def run(manifest, root, only):
    with open(manifest, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        if only and row["id"] not in only:
            continue
        pdf = os.path.join(root, row["pdf"])
        sha = hashlib.sha256(open(pdf, "rb").read()).hexdigest()
        if sha != row["sha256"]:
            print(f"{row['id']}: SHA 불일치, 건너뜀")
            continue
        doc = pymupdf.open(pdf)
        paras, body, hstyle = paragraphs(doc)
        outdir = os.path.join(root, "references", "analysis", row["id"])
        os.makedirs(outdir, exist_ok=True)
        counter = Counter()
        md = [f"# 본문 추출: {row['id']}", "", f"- PDF: `{row['pdf']}`", f"- SHA-256: `{sha}`",
              "- 만든 방법: `scientific-writing-set/harness/extract_corpus.py` (글자 단위 글꼴로 절·소제목 판정, "
              "들여쓰기·블록으로 문단, 규칙 기반 문장 나눔)",
              f"- 본문 글자 크기 {body}pt, 절 머리글 {hstyle[1] + ' ' + str(hstyle[0]) + 'pt' if hstyle else '판정 못함'}", ""]
        tsv = []
        cur, cur_sub = None, None
        for p in paras:
            counter[p["sec"]] += 1
            pid = f"{p['sec']}{counter[p['sec']]:02d}"
            if p["sec"] != cur:
                md += [f"## {NAMES[p['sec']]}", ""]
                cur, cur_sub = p["sec"], None
            if p["sub"] and p["sub"] != cur_sub:
                md += [f"### {p['sub']}", ""]
                cur_sub = p["sub"]
            sents = sentences(p["text"])
            flag = f" · 경계 불확실: {', '.join(p['flags'])}" if p["flags"] else ""
            md.append(f"**{pid}** (쪽 {p['first_page']}, 문장 {len(sents)}{flag})")
            md.append("")
            md.append(" ".join(f"[{i}] {s}" for i, s in enumerate(sents, 1)))
            md.append("")
            for i, s in enumerate(sents, 1):
                ft = features(s)
                tsv.append([f"{pid}-{i:02d}", pid, p["sec"], str(i), s.replace("\t", " ")] + [str(ft[k]) for k in ft])
        with open(os.path.join(outdir, "text.md"), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(md) + "\n")
        header = ["sent_id", "para_id", "section", "n_in_para", "sentence", "words", "voice", "first_word",
                  "first_connective", "tense", "citations", "has_number", "british", "these"]
        with open(os.path.join(outdir, "sentences.tsv"), "w", encoding="utf-8", newline="\n") as f:
            f.write("\t".join(header) + "\n")
            for r in tsv:
                f.write("\t".join(r) + "\n")
        summary = " ".join(f"{k}{counter[k]}" for k in "IMRD")
        nflag = sum(1 for p in paras if any(fl != "머리글 없는 Introduction" for fl in p["flags"]))
        print(f"{row['id']}: 문단 {summary} · 문장 {len(tsv)} · 경계 불확실 {nflag} · 본문 {body}pt · 머리글 {hstyle}")


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], set(sys.argv[3:]))
