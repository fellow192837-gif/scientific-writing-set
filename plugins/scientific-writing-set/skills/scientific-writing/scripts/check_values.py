"""본문의 수치를 값 장부와 대조한다. 재분석 뒤 바뀐 값과, 장부에 없는 수치를 찾는다.

쓰는 법: python -I -X utf8 check_values.py <values.csv> [--root <프로젝트 루트>]
             [--draft <draft.md> ...] [--text <본문.txt> ...]

값 장부(values.csv, 원고 폴더에 하나; 열 이름 고정):
  id      값ID (V01, V02 …). draft.md A절 블록의 "값ID:" 줄이 이것을 가리킨다.
  value   본문에 쓴 그대로의 문자열 (예: −1.877, .005, 12.5, 141, 30–525)
  source  값을 담은 저장 출력의 경로(프로젝트 루트 기준). CSV·TSV·JSON·텍스트 하나 값.
  row     CSV·TSV: "열=값;열=값" (모두 맞는 첫 행). JSON: 점 경로(a.b.0.c). 텍스트 하나 값이면 비움.
  col     CSV·TSV에서 읽을 열 이름. 다른 형식이면 비움.
  fmt     저장값을 본문 꼴로 바꾸는 규칙. 파이썬 형식(".3f", ".1f", "d", ".0%")에 표지를 '|'로 붙인다:
          nolead(앞 0 빼기: p·q·ρ·r), minus(음수 부호를 −로), p(0.001 미만이면 "<.001"). 예: ".3f|nolead|p"
          비우면 저장값 문자열을 그대로 쓴다. 계산이 필요한 값(범위, 합)은 저장 출력에 그 값을 먼저 만든다.
  note    무엇의 값인지 (예: "State 2 수명 집단차 β")

검사
  1. 장부 대조(항상): 행마다 source에서 다시 읽어 fmt로 바꾼 값이 value와 같은지 본다.
     "바뀜"은 저장 출력이 바뀌었다는 뜻이다(재분석 뒤 본문을 고칠 값). "못 읽음"은 경로·행·열을 고친다.
  2. 문장 대조(--draft): draft.md A절 "### S<n>" 블록의 "- 문장:"과 "- 값ID:" 줄을 읽어, 그 문장에 각 값ID의
     value가 그대로 들어 있는지 본다. 장부에 없는 값ID도 낸다.
  3. 장부 밖 수치(--text): 본문(깨끗한 가안)의 수치 가운데 장부 value 어디에도 없는 것을 "등록 안 됨"으로 낸다.
     인용 연도, 괄호 인용 번호, 절·그림·표·상태 번호, 척도 이름 속 숫자, "95% CI"의 95는 뺀다.
     문장 대조는 공백을 무시하고("p < .001" = "<.001"), 숫자 경계를 지킨다("1"이 "12"에 맞지 않음).
오류(바뀜·못 읽음·문장에 없음·장부에 없는 값ID)가 하나라도 있으면 종료 코드 1이다.
"""
import csv
import json
import os
import re
import sys

MINUS = "−"


def read_ledger(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    need = {"id", "value", "source", "row", "col", "fmt"}
    if rows and not need <= set(rows[0]):
        raise SystemExit(f"값 장부 열이 모자람: {sorted(need - set(rows[0]))}")
    return rows


def lookup(root, r):
    p = os.path.join(root, r["source"])
    ext = os.path.splitext(p)[1].lower()
    if ext in (".csv", ".tsv"):
        with open(p, encoding="utf-8-sig") as f:
            reader = csv.DictReader(f, delimiter="\t" if ext == ".tsv" else ",")
            conds = [c.split("=", 1) for c in r["row"].split(";") if c.strip()]
            for row in reader:
                if all(row.get(k.strip(), "").strip() == v.strip() for k, v in conds):
                    return row[r["col"]]
        raise KeyError(f"행 없음: {r['row']}")
    if ext == ".json":
        obj = json.load(open(p, encoding="utf-8"))
        for k in [k for k in r["row"].split(".") if k]:
            obj = obj[int(k)] if isinstance(obj, list) else obj[k]
        return obj
    return open(p, encoding="utf-8").read().strip()


def render(raw, fmt):
    if not fmt:
        return str(raw)
    spec, *flags = fmt.split("|")
    x = float(raw)
    if "p" in flags and abs(x) < 0.001:
        return "<.001"
    s = format(int(round(x)) if spec.endswith("d") else x, spec)
    if "nolead" in flags:
        s = re.sub(r"^(-?)0\.", r"\1.", s)
    if "minus" in flags:
        s = s.replace("-", MINUS)
    return s


def norm(s):
    return s.replace("-", MINUS).replace(" ", "") if re.match(r"^-\d|^-\.", s) else s.replace(" ", "")


def ledger_check(rows, root):
    n_err = 0
    print("## 1. 장부 대조")
    for r in rows:
        try:
            got = render(lookup(root, r), r["fmt"].strip())
        except Exception as ex:
            print(f"  못 읽음 {r['id']}: {ex.__class__.__name__} {ex} ({r['source']})")
            n_err += 1
            continue
        if norm(got) != norm(r["value"]):
            print(f"  바뀜 {r['id']}: 장부 {r['value']} → 저장 출력 {got}  [{r.get('note', '')}]")
            n_err += 1
    print(f"  {len(rows)}행 중 오류 {n_err}")
    return n_err


def draft_check(rows, path):
    vals = {r["id"]: r["value"] for r in rows}
    text = open(path, encoding="utf-8").read()
    n_err = 0
    print(f"\n## 2. 문장 대조: {path}")
    for blk in re.split(r"(?m)^### ", text)[1:]:
        label = blk.split("\n", 1)[0].strip()
        sent = re.search(r"(?m)^- 문장:\s*(.+)$", blk)
        ids = re.search(r"(?m)^- 값ID:\s*(.+)$", blk)
        if not sent or not ids or ids.group(1).strip() in ("없음", "-", ""):
            continue
        s = sent.group(1).replace(" ", "")  # "p < .001"과 장부의 "<.001"을 같게 본다
        for vid in re.findall(r"V\d+", ids.group(1)):
            if vid not in vals:
                print(f"  {label}: 장부에 없는 값ID {vid}")
                n_err += 1
            elif not any(re.search(r"(?<![\d.])" + re.escape(v) + r"(?!\d)", s)
                         for v in {vals[vid].replace(" ", ""), norm(vals[vid])}):
                print(f"  {label}: {vid} 값 '{vals[vid]}'이 문장에 없음")
                n_err += 1
    print(f"  오류 {n_err}")
    return n_err


NUM = re.compile(r"(?<![\w.])[−-]?(?:\d+(?:\.\d+)?|\.\d+)%?")
SKIP = [
    r"\([^()]*[A-Z][A-Za-z'-]+(?: et al\.)?,? (19|20)\d{2}[a-z]?[^()]*\)",  # (Author, 2020); (TR = 2000 ms)는 남김
    r"\b95%\s?(?=CI|confidence)",                              # 95% CI의 95%
    r"\[\d+(?:\s?[,–-]\s?\d+)*\]",                            # [1–3]
    r"\b(?:State|Fig(?:ure)?\.?|Table|Supplementary Table|S|Section|Model|Wave|Cohort|K\s?=)\s?\d+[a-z]?\b",
    r"\b\d+(?:\.\d+)+\b(?=\s+[A-Z])",                          # 절 번호 2.3
    r"\b[A-Z]{2,}-?\d+\b",                                     # DERS-18, PHQ-9
]


def text_check(rows, path):
    known = {norm(r["value"]) for r in rows}
    for r in rows:  # 범위 값(30–525)은 끝값도, "<.001"은 ".001"도 등록된 것으로 본다
        for part in re.split(r"[–~]", r["value"]):
            known.add(norm(part.strip()))
            known.add(norm(part.strip().lstrip("<>≤≥ ")))
    t = open(path, encoding="utf-8").read()
    t = re.sub(r"(?m)^S\d+\.\s+", "", t)
    for pat in SKIP:
        t = re.sub(pat, " ", t)
    miss = []
    for m in NUM.finditer(t):
        s = m.group(0)
        if norm(s) not in known and norm(s.rstrip("%")) not in known:
            miss.append(s)
    print(f"\n## 3. 장부 밖 수치: {path}")
    print("  등록 안 됨: " + (", ".join(miss) if miss else "없음"))
    return 0


def main(argv):
    pos, root, drafts, texts = [], ".", [], []
    it = iter(argv)
    for a in it:
        if a == "--root":
            root = next(it)
        elif a == "--draft":
            drafts.append(next(it))
        elif a == "--text":
            texts.append(next(it))
        else:
            pos.append(a)
    if len(pos) != 1:
        print(__doc__)
        return 2
    rows = read_ledger(pos[0])
    n = ledger_check(rows, root)
    for d in drafts:
        n += draft_check(rows, d)
    for t in texts:
        text_check(rows, t)
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
