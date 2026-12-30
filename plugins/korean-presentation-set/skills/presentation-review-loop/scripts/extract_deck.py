# -*- coding: utf-8 -*-
"""Turn a PPTX or HTML deck and its spoken script into the slide set the reviewers read.

For every slide it writes, in <out_dir>:
    NN.txt   [화면] screen text, read from the PPTX shapes or with an HTML parser (entities decoded, "<" kept),
             images as [그림: alt]  +  [말] the spoken script for that slide
    NN.png   the slide as projected (PowerPoint or headless Edge/Chrome, all click-revealed items shown)
    slides.json  the same, for listener_feed.py
Screen text is never taken with regular expressions over raw HTML: that is how "p < .05" turned into
"p Result:" and "&nbsp;" reached the accuracy reviewer as a false error.

Script contract: a Markdown file whose "## " headings start one slide each, in deck order
(e.g. "## 3. Methods", "## B2. Why ...", "## 표지"). Text before the first heading is ignored.
For a PPTX the script may be left out: each slide's speaker notes are then its speech.
Hidden PPTX slides are not projected, so they are left out and slides are numbered without them.

Usage:
    python extract_deck.py <deck.pptx> [script.md] <out_dir> [--audience "행사, 청중, 길이"] [--label B]
    python extract_deck.py <deck.html> <script.md> <out_dir> [...]
--label B numbers backup slides B0, B1, ... in the text (files stay NN.*).
"""
import argparse, html.parser, io, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_pdf  # noqa: E402

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

BLOCK = {'p', 'div', 'li', 'tr', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'br', 'table', 'ul', 'ol', 'figcaption',
         'figure', 'section', 'blockquote', 'pre'}
CELL = {'td', 'th'}
SKIP = {'script', 'style', 'noscript', 'template'}


class Slides(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.slides, self.depth, self.skip, self.buf = [], 0, 0, None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'section' and 'slide' in (a.get('class') or '').split():
            if self.buf is None:
                self.buf, self.depth = [], 0
        if self.buf is None:
            return
        if tag == 'section':
            self.depth += 1
        if tag in SKIP:
            self.skip += 1
        elif tag == 'img':
            alt = (a.get('alt') or '').strip()
            self.buf.append('\n[그림: %s]\n' % (alt or os.path.basename(a.get('src') or '?')))
        elif tag in BLOCK:
            self.buf.append('\n')
        elif tag in CELL:
            self.buf.append(' | ')

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag == 'section':
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if self.buf is None:
            return
        if tag in SKIP:
            self.skip = max(0, self.skip - 1)
        elif tag in BLOCK:
            self.buf.append('\n')
        if tag == 'section':
            self.depth -= 1
            if self.depth == 0:
                txt = ''.join(self.buf).replace('\xa0', ' ')
                lines = [re.sub(r'[ \t]+', ' ', l).strip(' |') for l in txt.split('\n')]
                self.slides.append('\n'.join(l for l in lines if l))
                self.buf = None

    def handle_data(self, data):
        if self.buf is not None and not self.skip:
            self.buf.append(data)


def ln(el):
    return el.tag.rsplit('}', 1)[-1] if isinstance(el.tag, str) else ''


def pptx_text(el, out):
    """Collect the text a slide shows. Walks the XML because python-pptx skips equations. Charts and SmartArt become [그림: name]."""
    tag = ln(el)
    if tag in ('sp', 'pic', 'graphicFrame', 'grpSp', 'cxnSp'):
        pr = next((e for e in el.iter() if ln(e) == 'cNvPr'), None)
        if pr is not None and pr.get('hidden') in ('1', 'true'):
            return
        if tag == 'pic':
            out.append('\n[그림: %s]\n' % ((pr.get('descr') or '').strip() or pr.get('name') or '?'))
            return
        if tag == 'graphicFrame' and not any(ln(e) == 'tbl' for e in el.iter()):
            out.append('\n[그림: %s]\n' % ((pr.get('descr') or '').strip() or pr.get('name') or '?'))
            return
    if tag == 'Fallback':
        return
    if tag == 't':
        out.append(el.text or '')
    elif tag == 'br':
        out.append('\n')
    elif tag == 'tc':
        cell = []
        for c in el:
            pptx_text(c, cell)
        out.append(' | ' + ' '.join(''.join(cell).split()))
        return
    for c in el:
        pptx_text(c, out)
    if tag in ('p', 'tr'):
        out.append('\n')


def pptx_slides(path):
    """[(screen text, speaker notes)] for the projected slides."""
    res = []
    for s in render_pdf.shown_slides(path):
        out = []
        pptx_text(s.shapes._spTree, out)
        lines = [re.sub(r'[ \t]+', ' ', l).strip(' |') for l in re.sub('[\v\xa0]', ' ', ''.join(out)).split('\n')]
        tf = s.notes_slide.notes_text_frame if s.has_notes_slide else None
        res.append(('\n'.join(l for l in lines if l), tf.text.replace('\v', '\n').strip() if tf is not None else ''))
    return res


def speeches(path):
    raw = io.open(path, encoding='utf-8').read().replace('\r\n', '\n')
    parts = re.split(r'^## +(.*)$', raw, flags=re.M)
    return [(parts[i].strip(), parts[i + 1].strip()) for i in range(1, len(parts), 2)]


def main():
    p = argparse.ArgumentParser()
    p.add_argument('deck', help='.pptx or .html')
    p.add_argument('script', nargs='?', help='Markdown script; may be left out for a PPTX with speaker notes')
    p.add_argument('out_dir')
    p.add_argument('--audience', default='', help='one line: event, audience, length (no study content)')
    p.add_argument('--label', default='', help='prefix for slide numbers in the text, e.g. B for a backup deck')
    p.add_argument('--no-png', action='store_true')
    a = p.parse_args()
    pptx = render_pdf.is_pptx(a.deck)
    if not a.script and not pptx:
        p.error('an HTML deck needs a script')
    os.makedirs(a.out_dir, exist_ok=True)
    if pptx:
        pairs = pptx_slides(a.deck)
        screens = [t for t, _ in pairs]
    else:
        sp = Slides()
        sp.feed(io.open(a.deck, encoding='utf-8').read())
        screens = sp.slides
    talk = speeches(a.script) if a.script else [('', note) for _, note in pairs]
    if not a.script:
        silent = [str(i) for i, (_, t) in enumerate(talk, 1) if not t]
        if silent:
            print('NOTE: no speaker notes on slide(s) ' + ', '.join(silent))
    if len(talk) != len(screens):
        print('WARNING: %d slides in the deck but %d "## " blocks in the script; speech is matched by order' % (len(screens), len(talk)))
    pngs = [None] * len(screens)
    if not a.no_png:
        import pymupdf
        pdf, _ = render_pdf.render(a.deck, os.path.join(a.out_dir, 'deck.pdf'), True)
        doc = pymupdf.open(pdf)
        if len(doc) != len(screens):
            print('WARNING: PDF has %d pages for %d slides; PNGs are matched by order, check the contact sheet' % (len(doc), len(screens)))
        for i, page in enumerate(doc):
            if i < len(screens):
                pngs[i] = os.path.abspath(os.path.join(a.out_dir, '%02d.png' % (i + 1)))
                page.get_pixmap(matrix=pymupdf.Matrix(1.6, 1.6)).save(pngs[i])
        render_pdf.check(pdf, len(screens))
    slides = []
    for i, scr in enumerate(screens):
        n = i + 1
        name = '%s%d' % (a.label, i if a.label else n)
        head, speech = talk[i] if i < len(talk) else ('', '')
        slides.append({'n': n, 'name': name, 'heading': head, 'screen': scr, 'speech': speech, 'png': pngs[i]})
        io.open(os.path.join(a.out_dir, '%02d.txt' % n), 'w', encoding='utf-8', newline='\n').write(
            '[%s장]\n\n[화면]\n%s\n\n[말]\n%s\n' % (name, scr, speech or '(말 없음)'))
    meta = {'source': os.path.abspath(a.deck), 'script': os.path.abspath(a.script) if a.script else '(speaker notes)', 'audience': a.audience, 'slides': slides}
    json.dump(meta, io.open(os.path.join(a.out_dir, 'slides.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    io.open(os.path.join(a.out_dir, 'deck.txt'), 'w', encoding='utf-8', newline='\n').write(
        '\n'.join(io.open(os.path.join(a.out_dir, '%02d.txt' % s['n']), encoding='utf-8').read() for s in slides))
    print('%d slides -> %s (NN.txt, NN.png, slides.json, deck.txt)' % (len(slides), a.out_dir))


if __name__ == '__main__':
    main()
