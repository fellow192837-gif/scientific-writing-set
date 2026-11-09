"""말뭉치 논문의 절·소제목 순서를 뽑는다(논문 틀 1절 "틀"의 입력).

쓰는 법: python -I -X utf8 corpus_headings.py --corpus <manifest.csv> [--corpus ...] [--root <프로젝트 루트>]
             [--section <절 이름 일부, 예: Methods>] [--tally]
  manifest.csv: extract_corpus.py와 같은 형식(id 열). 본문은 <root>/references/analysis/<id>/text.md에서 읽는다.
  text.md의 '## '는 절, '### '는 소제목이다(extract_corpus.py가 글꼴로 판정한 것이라 틀릴 수 있다. 이상하면 PDF로 확인).
  --section: 그 이름이 든 절만 낸다(대소문자 무시). 'Materials and methods'도 'method'로 잡힌다.
  --tally: 소제목 낱말 묶음(participants, acquisition, preprocessing, hmm, statistical …)마다 몇 편이 두는지 센다.
    낱말 묶음은 대략값이다. 우리 틀을 정하는 근거는 위 순서 목록을 사람이 읽고 정한다.
"""
import argparse
import csv
import os
import re

GROUPS = {
    "participants/sample": r"particip|subject|sample|recruit|cohort",
    "clinical/measures": r"clinical|measure|assess|questionnaire|scale|psychometric|symptom",
    "procedure/task": r"procedure|task|paradigm|stimul",
    "acquisition": r"acquisition|scann|imaging data|data collection",
    "preprocessing": r"pre-?process|quality",
    "model (HMM etc.)": r"hidden|markov|\bhmm\b",
    "model selection": r"model selection|model comparison|number of states|\border\b",
    "metrics/characterization": r"metric|measure of|characteri|parameter|dynamic|temporal|spatial",
    "statistical analysis": r"statist",
}


def headings(path, section):
    out, cur = [], None
    for line in open(path, encoding="utf-8"):
        if line.startswith("## "):
            cur = line[3:].strip()
            if not section or section.lower() in cur.lower():
                out.append((cur, []))
        elif line.startswith("### ") and out and out[-1][0] == cur:
            sub = line[4:].replace("­", "").strip().split(" > ")[0]
            sub = re.sub(r"^[\d.\s|]+", "", sub).strip()
            if re.match(r"(fig(ure)?|table)\b", sub, re.I):  # 그림·표 캡션을 소제목으로 잘못 판정한 것
                continue
            if sub and (not out[-1][1] or out[-1][1][-1] != sub):
                out[-1][1].append(sub)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", action="append", required=True)
    ap.add_argument("--root", default=".")
    ap.add_argument("--section")
    ap.add_argument("--tally", action="store_true")
    a = ap.parse_args()
    papers = {}
    for m in a.corpus:
        for r in csv.DictReader(open(m, encoding="utf-8-sig")):
            p = os.path.join(a.root, "references", "analysis", r["id"], "text.md")
            if not os.path.exists(p):
                print(f"{r['id']}\t(text.md 없음)")
                continue
            papers[r["id"]] = headings(p, a.section)
    for pid, secs in papers.items():
        if not secs:
            print(f"{pid}\t(해당 절 없음 또는 소제목 판정 실패)")
        for name, subs in secs:
            print(f"{pid}\t{name}\t{' → '.join(subs) if subs else '(소제목 없음)'}")
    if a.tally:
        print("\n소제목 묶음\t둔 논문 수 / 소제목이 있는 논문 수")
        withsub = {pid: [s for _, subs in secs for s in subs] for pid, secs in papers.items()}
        withsub = {k: v for k, v in withsub.items() if v}
        for g, rx in GROUPS.items():
            hits = {pid: [s for s in subs if re.search(rx, s, re.I)] for pid, subs in withsub.items()}
            hits = {k: v for k, v in hits.items() if v}
            print(f"{g}\t{len(hits)}/{len(withsub)}")
            for pid, hs in hits.items():  # 걸린 소제목 원문: 묶음이 맞게 잡았는지 사람이 본다
                print(f"    {pid}: {' | '.join(hs)}")


if __name__ == "__main__":
    main()
