"""수정 추적이 있는 docx에서 원문 판과 수락 판 텍스트를 뽑는다.

쓰는 법:
  python -I -X utf8 extract_tracked_changes.py <파일.docx> original > original.txt
  python -I -X utf8 extract_tracked_changes.py <파일.docx> accepted > accepted.txt

- original: 삽입(w:ins, w:moveTo)을 빼고 삭제(w:del의 w:delText, w:moveFrom)를 살린다.
- accepted: 삭제를 빼고 삽입을 살린다(모든 수정을 수락한 판).
- 문단 표시의 삽입·삭제(w:pPr/w:rPr 안의 w:ins·w:del)도 따른다. 문단 표시가 지워진 판에서는
  그 문단을 다음 문단과 잇는다. 이것을 놓치면 "e / ach"처럼 단어가 문단 사이로 갈라져 보이거나,
  남아 있는 문장을 지워진 것으로 잘못 읽는다.
- 서식 변경(w:rPrChange, w:pPrChange)과 메모는 뽑지 않는다. 메모는 word/comments.xml에 따로 있다.
문단은 빈 줄로 나눈다. 두 판을 diff로 비교하면 수정 위치가 문단 단위로 보인다.
"""
import sys
import xml.etree.ElementTree as ET
import zipfile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
INS = {W + "ins", W + "moveTo"}
DEL = {W + "del", W + "moveFrom"}


def walk(el, mode, out, ins=False, dele=False):
    if el.tag == W + "pPr":
        return
    ins, dele = ins or el.tag in INS, dele or el.tag in DEL
    if el.tag in (W + "t", W + "delText"):
        if (mode == "accepted" and not dele) or (mode == "original" and not ins):
            out.append(el.text or "")
    for child in el:
        walk(child, mode, out, ins, dele)


def mark_removed(p, mode):
    """이 판에서 문단 표시가 없으면 True(다음 문단과 이어짐)."""
    rpr = p.find(W + "pPr/" + W + "rPr")
    hit = DEL if mode == "accepted" else INS
    return rpr is not None and any(c.tag in hit for c in rpr)


def main():
    if len(sys.argv) != 3 or sys.argv[2] not in ("original", "accepted"):
        sys.exit(__doc__)
    docx, mode = sys.argv[1], sys.argv[2]
    body = ET.fromstring(zipfile.ZipFile(docx).read("word/document.xml")).find(W + "body")
    paras, buf = [], []
    for p in body.iter(W + "p"):
        walk(p, mode, buf)
        if not mark_removed(p, mode):
            paras.append("".join(buf))
            buf = []
    paras.append("".join(buf))
    print("\n\n".join(t for t in paras if t.strip()))


if __name__ == "__main__":
    main()
