"""문단 표(paragraphs-*.md)를 검사하고 두 판의 일치도를 계산한다.

쓰는 법:
  python -I -X utf8 check_annotation.py <text.md> <paragraphs-a.md> [<paragraphs-b.md>]

1. 인용 검사: "여는 것"·"닫는 것"의 큰따옴표 인용이 8단어 이하인지, text.md의 해당 문단 첫·끝 문장에
   글자 그대로 있는지 본다. 위첨자 인용 표시(^13-15)는 비교 전에 양쪽에서 지운다.
2. 형식 검사: 문단ID가 text.md와 같은 순서·개수인지, 범주 칸 값이 허용 목록에 있는지 본다.
3. 일치도(두 판을 줄 때): 닫는 문장 종류, 여는 연결, 공백 문장(있음/없음)의 일치율과 Cohen's kappa,
   공백 문장 번호의 완전 일치율, 불일치 행 목록.
"""
import re
import sys
from collections import Counter

CLOSE = ["넘김(필요·공백)", "결과·수치", "해석", "근거 나열", "절차", "목적·가설", "함의·한계", "기타"]
OPEN = ["반복어", "지시어", "연결어", "상위어", "없음", "해당 없음"]


def load_text(path):
    paras = {}
    for pid, body in re.findall(r"\*\*([IMRD]\d+)\*\* \([^)]*\)\n\n(.*)", open(path, encoding="utf-8").read()):
        # 문장 번호는 [1] [2] … 차례로 붙어 있다. 본문 속 대괄호 인용([35])과 섞이지 않게 차례대로 찾는다.
        sents, k, pos = [], 1, 0
        while body.startswith(f"[{k}] ", pos) or f" [{k}] " in body[pos:]:
            start = pos if body.startswith(f"[{k}] ", pos) else body.index(f" [{k}] ", pos) + 1
            if sents:
                sents[-1] = body[sents[-1]:start]
            sents.append(start + len(f"[{k}] "))
            pos, k = start + 1, k + 1
        if sents:
            sents[-1] = body[sents[-1]:]
        paras[pid] = [s.strip() for s in sents]
    return paras


def load_table(path):
    rows = []
    for line in open(path, encoding="utf-8"):
        if not re.match(r"\| [A-Za-z0-9]+-[IMRD]\d+ ", line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        rows.append(cells)
    return rows


def strip_cite(s):
    return re.sub(r"\s+", " ", re.sub(r"\^[\d,–\-]+[a-z]?\s?", "", s)).strip()


def close_kind(v):
    v = v.strip()
    for c in CLOSE:
        if v.startswith(c):
            return c
    return "?" + v


def open_kind(v):
    v = v.strip()
    for c in OPEN:
        if v.startswith(c):
            return c
    return "?" + v


def gap(v):
    """공백 문장 칸. v1: 있음(2, 3) / 없음. v2: 연구(2); 현실(1) / 없음. 번호 집합을 돌려준다(v2는 연구 공백만)."""
    v = v.strip()
    if v.startswith("없음"):
        return frozenset()
    m = re.match(r"있음\s*\(([^)]*)\)", v)
    if m:
        return frozenset(int(x) for x in re.findall(r"\d+", m.group(1)))
    parts = re.findall(r"(연구|현실)\s*\(([^)]*)\)", v)
    if parts and re.fullmatch(r"\s*((연구|현실)\s*\([\d,\s]*\)\s*;?\s*)+", v):
        return frozenset(int(x) for k, nums in parts if k == "연구" for x in re.findall(r"\d+", nums))
    return None


def gap_all(v):
    return frozenset(int(x) for x in re.findall(r"\d+", v))


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return po, (po - pe) / (1 - pe) if pe < 1 else float("nan")


def check(text, rows, label):
    problems = []
    ids = [r[0].split("-", 1)[1] for r in rows]
    if ids != list(text):
        problems.append(f"문단ID 불일치: 표 {len(ids)}행, text.md {len(text)}문단; 빠짐 {sorted(set(text) - set(ids))}, "
                        f"남음 {sorted(set(ids) - set(text))}")
    nq = ok = 0
    for r in rows:
        pid = r[0].split("-", 1)[1]
        if pid not in text:
            continue
        sents = text[pid]
        if r[2] != str(len(sents)):
            problems.append(f"{r[0]} 문장 수 {r[2]} ≠ text.md {len(sents)}")
        for col, sent in ((4, sents[0]), (5, sents[-1])):
            quotes = re.findall(r"[\"“]([^\"”]+)[\"”]", r[col])
            if not quotes:
                problems.append(f"{r[0]} {'여는' if col == 4 else '닫는'} 것: 인용 없음")
                continue
            q = quotes[0]
            nq += 1
            words = len(strip_cite(q).split())
            where = strip_cite(sent)
            if strip_cite(q) not in where:
                problems.append(f"{r[0]} {'여는' if col == 4 else '닫는'} 것: 인용이 {'첫' if col == 4 else '끝'} 문장에 없음: \"{q}\"")
            elif words > 8:
                problems.append(f"{r[0]} {'여는' if col == 4 else '닫는'} 것: {words}단어(8 초과)")
            else:
                ok += 1
        if close_kind(r[6]).startswith("?"):
            problems.append(f"{r[0]} 닫는 문장 종류 값 밖: {r[6]}")
        if gap(r[7]) is None:
            problems.append(f"{r[0]} 공백 문장 형식 밖: {r[7]}")
        elif any(n > len(sents) for n in gap_all(r[7])):
            problems.append(f"{r[0]} 공백 문장 번호가 문장 수 초과: {r[7]}")
        if open_kind(r[8]).startswith("?"):
            problems.append(f"{r[0]} 여는 연결 값 밖: {r[8]}")
    print(f"## {label}: {len(rows)}행, 인용 {nq}개 중 통과 {ok}개")
    for p in problems:
        print("- " + p)
    if not problems:
        print("- 문제 없음")


def agree(ra, rb):
    da = {r[0]: r for r in ra}
    db = {r[0]: r for r in rb}
    keys = [k for k in da if k in db]
    print(f"\n## 일치도 (공통 {len(keys)}행)\n")
    print("| 칸 | 일치 | 일치율 | Cohen's kappa |")
    print("|---|---|---|---|")
    out = {}
    for name, f in (("닫는 문장 종류", lambda r: close_kind(r[6])), ("여는 연결", lambda r: open_kind(r[8])),
                    ("공백 문장 있음/없음", lambda r: bool(gap(r[7])))):
        a = [f(da[k]) for k in keys]
        b = [f(db[k]) for k in keys]
        po, k = kappa(a, b)
        out[name] = (a, b)
        print(f"| {name} | {sum(x == y for x, y in zip(a, b))}/{len(keys)} | {po:.2f} | {k:.2f} |")
    ga = [gap(da[k][7]) for k in keys]
    gb = [gap(db[k][7]) for k in keys]
    both = [(x, y) for x, y in zip(ga, gb) if x or y]
    exact = sum(x == y for x, y in both)
    print(f"| 공백 문장 번호 (어느 한쪽이 있음인 {len(both)}행) | {exact}/{len(both)} 완전 일치 | "
          f"{exact / max(len(both), 1):.2f} | — |")
    for name, (a, b) in out.items():
        print(f"\n### {name} 교차표 (행 A, 열 B)\n")
        cats = sorted(set(a) | set(b), key=str)
        print("| A \\ B | " + " | ".join(map(str, cats)) + " |")
        print("|---|" + "---|" * len(cats))
        for ca in cats:
            print(f"| {ca} | " + " | ".join(str(sum(1 for x, y in zip(a, b) if x == ca and y == cb)) for cb in cats) + " |")
    print("\n### 불일치 행\n")
    print("| 문단ID | 칸 | A | B |")
    print("|---|---|---|---|")
    for k in keys:
        for name, col, f in (("닫는 문장 종류", 6, close_kind), ("공백 문장", 7, gap), ("여는 연결", 8, open_kind)):
            if f(da[k][col]) != f(db[k][col]):
                print(f"| {k} | {name} | {da[k][col]} | {db[k][col]} |")


if __name__ == "__main__":
    text = load_text(sys.argv[1])
    tables = [load_table(p) for p in sys.argv[2:]]
    for p, t in zip(sys.argv[2:], tables):
        check(text, t, p.rsplit("/", 1)[-1])
    if len(tables) == 2:
        agree(*tables)
