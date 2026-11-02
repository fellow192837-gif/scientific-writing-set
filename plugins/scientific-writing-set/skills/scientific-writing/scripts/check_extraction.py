"""extract_corpus.py 결과를 PDF와 대조한다.

쓰는 법: python -I -X utf8 check_extraction.py <manifest.csv> <프로젝트 루트> [id ...]
  id를 주면 그 논문의 누락 줄과 의심 문단을 모두 출력한다.

1. 누락: PDF에서 본문 글꼴이 60% 이상인 줄(6단어 이상)이 text.md에 없으면 센다.
   초록, 그림·표 설명, 사사·저자 기여, 참고문헌은 의도적으로 빠지므로 쪽 번호와 함께 눈으로 거른다.
2. 섞임·끊김: 소문자로 시작하는 문단, 문장 부호로 끝나지 않는 문단, 25단어 미만 문단,
   그림·표 설명으로 시작하는 문단, 쪽 머리말·URL이 든 문단을 표시한다.
"""
import csv
import os
import re
import sys
from collections import Counter

import pymupdf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_corpus as e  # noqa: E402


def norm(s):
    s = s.lower().replace("ﬁ", "fi").replace("ﬂ", "fl").replace("ﬀ", "ff")
    return re.sub(r"[^a-z]", "", s)


def coverage(pdf, text):
    pages = e.read_pages(pymupdf.open(pdf))
    body = e.body_size(pages)
    fonts = Counter(sp[2] for _, _, bl in pages for b in bl for l in b["lines"] for sp in l["spans"]
                    if e.is_body(sp, body))
    bfont = fonts.most_common(1)[0][0]
    ext = norm(text)
    total, missing = 0, []
    for pno, (_, _, bl) in enumerate(pages):
        for b in bl:
            for l in b["lines"]:
                t = "".join(sp[0] for sp in l["spans"])
                bc = sum(len(sp[0]) for sp in l["spans"] if sp[2] == bfont and e.is_body(sp, body))
                if len(t.split()) < 6 or bc < 0.6 * len(t):
                    continue
                total += 1
                k = norm(re.sub(r"\^[\d,–\-\s]+", "", t))[6:-6]
                if k and k not in ext:
                    missing.append((pno + 1, t.strip()))
    return total, missing


def suspects(text):
    out = []
    for pid, meta, body in re.findall(r"\*\*([IMRD]\d+)\*\* \(([^)]*)\)\n\n(.*)", text):
        t = re.sub(r"\[\d+\] ", "", body)
        why = []
        if t[:1].islower():
            why.append("소문자 시작")
        if not re.search(r"[.?!:]['’”\")\]]*\s*(\^[\d,–\-]+)?\s*$", t):
            why.append("문장 끝 아님")
        if len(t.split()) < 25:
            why.append(f"짧음 {len(t.split())}단어")
        if re.search(r"\b(Fig\.|Figure|Table)\s*\d+[.:|]", t[:30]):
            why.append("설명 시작")
        if re.search(r"(https?://|©|Copyright|Downloaded from)", t):
            why.append("URL·머리말")
        if why:
            out.append((pid, why, t))
    return out


def main(manifest, root, only):
    with open(manifest, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        if only and row["id"] not in only:
            continue
        text = open(os.path.join(root, "references", "analysis", row["id"], "text.md"), encoding="utf-8").read()
        total, missing = coverage(os.path.join(root, row["pdf"]), text)
        sus = suspects(text)
        pages = Counter(p for p, _ in missing)
        print(f"{row['id']}: 본문 글꼴 줄 {total}, 추출에 없음 {len(missing)} ({len(missing) / max(total, 1):.1%}) "
              f"쪽별 {dict(sorted(pages.items()))} · 의심 문단 {len(sus)}")
        if only:
            for p, t in missing:
                print(f"    누락 쪽 {p}: {t[:110]}")
            for pid, why, t in sus:
                print(f"    의심 {pid} [{', '.join(why)}] {t[:70]} … {t[-50:]}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], set(sys.argv[3:]))
