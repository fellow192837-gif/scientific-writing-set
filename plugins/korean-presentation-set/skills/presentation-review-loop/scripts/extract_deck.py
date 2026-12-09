# -*- coding: utf-8 -*-
"""Turn an HTML deck and its spoken script into the slide set the reviewers read.

For every slide it writes, in <out_dir>:
    NN.txt   [화면] screen text, extracted with an HTML parser (entities decoded, "<" kept),
             images as [그림: alt]  +  [말] the spoken script for that slide
    NN.png   the slide as projected (printed by headless Edge/Chrome, all click-revealed items shown)
    slides.json  the same, for listener_feed.py
Screen text is never taken with regular expressions over raw HTML: that is how "p < .05" turned into
"p Result:" and "&nbsp;" reached the accuracy reviewer as a false error.

Script contract: a Markdown file whose "## " headings start one slide each, in deck order
(e.g. "## 3. Methods", "## B2. Why ...", "## 표지"). Text before the first heading is ignored.

Usage:
    python extract_deck.py <deck.html> <script.md> <out_dir> [--audience "행사, 청중, 길이"] [--label B]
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


def speeches(path):
    raw = io.open(path, encoding='utf-8').read().replace('\r\n', '\n')
    parts = re.split(r'^## +(.*)$', raw, flags=re.M)
    return [(parts[i].strip(), parts[i + 1].strip()) for i in range(1, len(parts), 2)]


def main():
    p = argparse.ArgumentParser()
    p.add_argument('html'); p.add_argument('script'); p.add_argument('out_dir')
    p.add_argument('--audience', default='', help='one line: event, audience, length (no study content)')
    p.add_argument('--label', default='', help='prefix for slide numbers in the text, e.g. B for a backup deck')
    p.add_argument('--no-png', action='store_true')
    a = p.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    sp = Slides()
    sp.feed(io.open(a.html, encoding='utf-8').read())
    screens = sp.slides
    talk = speeches(a.script)
    if len(talk) != len(screens):
        print('WARNING: %d slides in HTML but %d "## " blocks in the script; speech is matched by order' % (len(screens), len(talk)))
    pngs = [None] * len(screens)
    if not a.no_png:
        import pymupdf
        pdf, _ = render_pdf.render(a.html, os.path.join(a.out_dir, 'deck.pdf'), True)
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
    meta = {'source': os.path.abspath(a.html), 'script': os.path.abspath(a.script), 'audience': a.audience, 'slides': slides}
    json.dump(meta, io.open(os.path.join(a.out_dir, 'slides.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    io.open(os.path.join(a.out_dir, 'deck.txt'), 'w', encoding='utf-8', newline='\n').write(
        '\n'.join(io.open(os.path.join(a.out_dir, '%02d.txt' % s['n']), encoding='utf-8').read() for s in slides))
    print('%d slides -> %s (NN.txt, NN.png, slides.json, deck.txt)' % (len(slides), a.out_dir))


if __name__ == '__main__':
    main()
