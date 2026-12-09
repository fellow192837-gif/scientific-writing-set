# -*- coding: utf-8 -*-
"""Render an HTML deck to PDF with headless Edge or Chrome, then check it.

Checks: page count against the number of <section class="slide"> blocks, pages whose text runs into
the bottom edge (possible clipping), and a contact sheet PNG of all pages for a visual look.

Usage:
    python render_pdf.py <deck.html> [--out deck.pdf] [--show-fragments] [--cols 4]
--show-fragments writes a temporary copy next to the deck that forces click-revealed items
(.frag, .fragment) visible, so the PDF shows every line.
Needs: pymupdf (pip install pymupdf).
"""
import argparse, io, os, re, shutil, subprocess, sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

BROWSERS = [
    r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
    r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
    r'C:\Program Files\Google\Chrome\Application\chrome.exe',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
]
SHOW = '<style>.frag,.fragment{opacity:1!important;visibility:visible!important;transform:none!important}</style>'


def browser():
    for b in BROWSERS:
        if os.path.exists(b):
            return b
    for n in ('msedge', 'google-chrome', 'chromium', 'chrome'):
        if shutil.which(n):
            return shutil.which(n)
    sys.exit('no Edge or Chrome found')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('html'); p.add_argument('--out'); p.add_argument('--show-fragments', action='store_true')
    p.add_argument('--cols', type=int, default=4)
    a = p.parse_args()
    import pymupdf
    src = os.path.abspath(a.html)
    html = io.open(src, encoding='utf-8').read()
    expected = len(re.findall(r'<section[^>]*class="[^"]*\bslide\b', html))
    target = src
    if a.show_fragments:
        target = src[:-5] + '.__print.html'
        io.open(target, 'w', encoding='utf-8').write(html.replace('</head>', SHOW + '</head>', 1))
    out = os.path.abspath(a.out or src[:-5] + '.pdf')
    url = 'file:///' + target.replace('\\', '/').lstrip('/')
    cmd = [browser(), '--headless=new', '--disable-gpu', '--no-pdf-header-footer', '--virtual-time-budget=8000',
           '--print-to-pdf=' + out, url]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if target != src:
        os.remove(target)
    if not os.path.exists(out):
        sys.exit('PDF not written\n' + r.stderr[-2000:])
    doc = pymupdf.open(out)
    print('PDF:', out)
    print('pages %d, slides in HTML %d%s' % (len(doc), expected, '' if len(doc) == expected else '  <-- MISMATCH: a slide spills onto another page or print CSS is missing'))
    for i, page in enumerate(doc, 1):
        h = page.rect.height
        # page-number footers ("7", "7 / 20") sit at the edge on purpose; skip them
        low = [b for b in page.get_text('blocks') if b[4].strip() and b[3] > h * 0.985
               and not re.fullmatch(r'[\d\s/·.|-]{1,9}', b[4].strip())]
        if low:
            print('page %d: text touches the bottom edge (possible clipping): %s' % (i, low[0][4].strip()[:60].replace('\n', ' ')))
        if not page.get_text().strip() and not page.get_images():
            print('page %d: blank' % i)
    # contact sheet
    cols = a.cols
    thumbs = [page.get_pixmap(matrix=pymupdf.Matrix(0.35, 0.35)) for page in doc]
    if thumbs:
        w, h = thumbs[0].width, thumbs[0].height
        rows = (len(thumbs) + cols - 1) // cols
        sheet = pymupdf.open()
        pg = sheet.new_page(width=cols * (w + 8) + 8, height=rows * (h + 22) + 8)
        for k, t in enumerate(thumbs):
            x, y = 8 + (k % cols) * (w + 8), 8 + (k // cols) * (h + 22)
            pg.insert_image(pymupdf.Rect(x, y + 14, x + w, y + 14 + h), pixmap=t)
            pg.insert_text((x, y + 10), str(k + 1), fontsize=10)
            pg.draw_rect(pymupdf.Rect(x, y + 14, x + w, y + 14 + h), color=(0.7, 0.7, 0.7), width=0.5)
        png = out[:-4] + '.contact.png'
        pg.get_pixmap(matrix=pymupdf.Matrix(1, 1)).save(png)
        print('contact sheet:', png)


if __name__ == '__main__':
    main()
