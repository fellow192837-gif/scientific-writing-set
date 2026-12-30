# -*- coding: utf-8 -*-
"""Render a deck to PDF, then check it: PPTX with PowerPoint, HTML with headless Edge or Chrome.

Checks: page count against the number of slides (hidden PPTX slides excluded; <section class="slide"> in HTML), pages whose text runs into
the bottom edge (possible clipping), blank pages, and a contact sheet PNG of all pages for a visual look.

Usage:
    python render_pdf.py <deck.pptx|deck.html> [--out deck.pdf] [--show-fragments] [--cols 4]
A PPTX is opened as a temporary read-only copy, so a deck open in PowerPoint is not touched. The PDF shows
each slide with every shape on it, whatever its animation. Windows with PowerPoint only.
--show-fragments (HTML) writes a temporary copy next to the deck that forces click-revealed items
(.frag, .fragment) visible, so the PDF shows every line.
Needs: pymupdf (pip install pymupdf).
"""
import argparse, io, os, re, shutil, subprocess, sys, tempfile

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
SLIDE = re.compile(r'<section[^>]*class="[^"]*\bslide\b')


def browser():
    for b in BROWSERS:
        if os.path.exists(b):
            return b
    for n in ('msedge', 'google-chrome', 'chromium', 'chrome'):
        if shutil.which(n):
            return shutil.which(n)
    sys.exit('no Edge or Chrome found')


# Quit only the PowerPoint this script started: COM attaches to one that is already running.
PPT = r"""
$ErrorActionPreference = 'Stop'
$running = [bool](Get-Process POWERPNT -ErrorAction SilentlyContinue)
$app = New-Object -ComObject PowerPoint.Application
try {
  $deck = $app.Presentations.Open($env:DECK_IN, -1, 0, 0)
  try { $deck.SaveAs($env:DECK_OUT, 32) } finally { $deck.Close() }
} finally { if (-not $running -and $app.Presentations.Count -eq 0) { $app.Quit() } }
"""


def is_pptx(path):
    return path.lower().endswith(('.pptx', '.pptm'))


def shown_slides(path):
    """Slides that are projected, in order (hidden ones left out)."""
    from pptx import Presentation
    return [s for s in Presentation(path).slides if s._element.get('show') not in ('0', 'false')]


def render_pptx(src, out):
    from pptx import Presentation
    with tempfile.TemporaryDirectory() as tmp:
        prs = Presentation(src)
        ids = prs.slides._sldIdLst
        for sid, s in zip(list(ids), list(prs.slides)):
            if s._element.get('show') in ('0', 'false'):
                ids.remove(sid)
        copy, pdf = os.path.join(tmp, 'deck.pptx'), os.path.join(tmp, 'deck.pdf')
        prs.save(copy)
        r = subprocess.run(['powershell', '-NoProfile', '-NonInteractive', '-Command', PPT], capture_output=True,
                           text=True, errors='replace', timeout=300, env=dict(os.environ, DECK_IN=copy, DECK_OUT=pdf))
        if not os.path.exists(pdf):
            sys.exit('PDF not written by PowerPoint\n' + r.stderr[-2000:])
        shutil.copyfile(pdf, out)
        return out, len(ids)


def render(deck_path, out=None, show_fragments=True):
    """Print the deck to PDF. Returns (pdf path, number of slides in the deck)."""
    src = os.path.abspath(deck_path)
    if is_pptx(src):
        return render_pptx(src, os.path.abspath(out or os.path.splitext(src)[0] + '.pdf'))
    html = io.open(src, encoding='utf-8').read()
    expected = len(SLIDE.findall(html))
    target = src
    if show_fragments:
        target = src[:-5] + '.__print.html'  # next to the deck so relative assets resolve
        io.open(target, 'w', encoding='utf-8').write(html.replace('</head>', SHOW + '</head>', 1))
    out = os.path.abspath(out or src[:-5] + '.pdf')
    url = 'file:///' + target.replace('\\', '/').lstrip('/')
    cmd = [browser(), '--headless=new', '--disable-gpu', '--no-pdf-header-footer', '--virtual-time-budget=8000',
           '--print-to-pdf=' + out, url]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    finally:
        if target != src and os.path.exists(target):
            os.remove(target)
    if not os.path.exists(out):
        sys.exit('PDF not written\n' + r.stderr[-2000:])
    return out, expected


def check(pdf, expected, cols=4):
    import pymupdf
    doc = pymupdf.open(pdf)
    print('PDF:', pdf)
    print('pages %d, slides in deck %d%s' % (len(doc), expected, '' if len(doc) == expected else
          '  <-- MISMATCH: a slide spills onto another page or print CSS is missing'))
    for i, page in enumerate(doc, 1):
        h = page.rect.height
        # page-number footers ("7", "7 / 20") sit at the edge on purpose; skip them
        low = [b for b in page.get_text('blocks') if b[4].strip() and b[3] > h * 0.985
               and not re.fullmatch(r'[\d\s/·.|-]{1,9}', b[4].strip())]
        if low:
            print('page %d: text touches the bottom edge (possible clipping): %s' % (i, low[0][4].strip()[:60].replace('\n', ' ')))
        if not page.get_text().strip() and not page.get_images():
            print('page %d: blank' % i)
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
        png = pdf[:-4] + '.contact.png'
        pg.get_pixmap(matrix=pymupdf.Matrix(1, 1)).save(png)
        print('contact sheet:', png)
    return len(doc)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('deck'); p.add_argument('--out')
    p.add_argument('--no-fragments', dest='show_fragments', action='store_false',
                   help='print as the page loads, without forcing click-revealed items visible')
    p.add_argument('--show-fragments', dest='_legacy', action='store_true', help='(default; kept for older commands)')
    p.add_argument('--cols', type=int, default=4)
    a = p.parse_args()
    pdf, expected = render(a.deck, a.out, a.show_fragments)
    check(pdf, expected, a.cols)


if __name__ == '__main__':
    main()
