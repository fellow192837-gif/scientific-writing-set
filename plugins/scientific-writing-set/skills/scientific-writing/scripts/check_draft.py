"""초안 문단을 절별 규칙의 기계 검사 항목으로 검사한다(문단 루프의 "자동 검사" 단계).

쓰는 법: python -I -X utf8 check_draft.py <초안.txt> <절 머리글자 I|M|R|D> [--flag-these]
  초안.txt: 빈 줄로 문단을 나눈다. '#'로 시작하는 줄과 문장 부호 없이 끝나는 짧은 줄은 소제목으로 보고 건너뛴다.
  --flag-these: 'these'가 든 문장을 "확인"으로 표시한다(지시 대상이 하나로 정해지는지 사람이 본다).
    프로젝트 규칙에 'these' 제한이 있을 때만 켠다. 기본은 끔.

검사 항목과 기준값은 아래 RULES에 있고, 근거는 프로젝트의 규칙 문서(예: profiles/methods-rules.md)다.
"오류"는 고쳐야 하는 것, "확인"은 사람이 보고 판단할 것이다.
"""
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_corpus as e  # noqa: E402

RULES = {
    # 절: (문장 단어 상한, 문단 문장 수 범위, 문단 안 문두 연결어 상한)
    "M": {"long": 35, "sents": (2, 8), "conn": 1},
}


def main(path, sec, flag_these=False):
    r = RULES[sec]
    text = open(path, encoding="utf-8").read()
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip() and not p.strip().startswith("#")]
    # 문장 부호로 끝나지 않는 12단어 미만 줄은 소제목으로 본다
    paras = [p for p in paras if not (len(p.split()) < 12 and not re.search(r"[.?!]$", p))]
    n_err = n_chk = 0
    for pi, p in enumerate(paras, 1):
        p = re.sub(r"\s+", " ", p)
        ss = e.sentences(p)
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
                msgs.append(("확인", f"[{si}] {f['words']}단어 (>{r['long']}; 말뭉치 Methods 문장 2–20%만 이 길이)"))
            if f["first_connective"]:
                conn += 1
        if conn > r["conn"]:
            msgs.append(("확인", f"문두 연결어 {conn}개 (말뭉치 Methods 문장의 1–11%)"))
        voice = sum(e.features(s)["voice"] == "passive" for s in ss)
        we = sum(bool(re.search(r"\b(we|our|us)\b", s, re.I)) for s in ss)
        print(f"P{pi}: 문장 {len(ss)}, 단어 {[e.features(s)['words'] for s in ss]}, 수동태 {voice}/{len(ss)}, we·our {we}/{len(ss)}")
        for kind, m in msgs:
            print(f"  {kind}: {m}")
            n_err += kind == "오류"
            n_chk += kind == "확인"
    print(f"\n오류 {n_err}, 확인 {n_chk}")
    return n_err


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--flag-these"]
    sys.exit(1 if main(args[0], args[1], "--flag-these" in sys.argv) else 0)
