# -*- coding: utf-8 -*-
"""Feed a deck to the listener agent one slide at a time.

The listener must not see slides it has not reached, nor go back to earlier ones.
So every listener call gets only: the memo it wrote after the previous slide, and the current slide
(screen text, spoken script, and the projected slide image, which the listener opens itself).
The caller passes the printed prompt to a fresh `listener` agent; the agent writes its output file,
from which the next memo is taken.

Slide sets come from extract_deck.py (<dir>/slides.json with NN.png). A plain text.txt
("=== N장 ===" / "화면:" / "말:") still works through `split`, but then there are no images, and
mismatches between a figure and the speech go unnoticed.

Usage:
    python listener_feed.py prompt <run_dir> --deck <slides_dir> --role d --slide 3
    python listener_feed.py prompt <run_dir> --deck <slides_dir> --role a --stage end
    python listener_feed.py prompt <run_dir> --deck <slides_dir> --role a --stage backup --backup <backup_slides_dir>
    python listener_feed.py status <run_dir> --deck <slides_dir>
    python listener_feed.py split  <text.txt> <slides_dir>            (text-only fallback)
Outputs of the agent go to run_dir/<role>/NN.md, end.md, backup.md.
"""
import argparse, io, json, os, re, sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

ROLES = {
    'a': '발표 뒤 질문하는 청자',
    'b': '청중 여럿(학부생, 임상 대학원생, 교수)',
    'c': '방법론 발표회 질문자(반박할 곳을 모음)',
    'd': '해석 전달 확인(들은 뒤 이 연구가 말한 것을 한 문장으로)',
}
HEAD = re.compile(r'^===\s*(\d+)\s*장\s*===\s*$', re.M)


def load(slides_dir):
    path = os.path.join(slides_dir, 'slides.json')
    if not os.path.exists(path):
        sys.exit('no slides.json in %s: run extract_deck.py (or split) first' % slides_dir)
    return json.load(io.open(path, encoding='utf-8'))


def parse_text(path):
    raw = io.open(path, encoding='utf-8').read().replace('\r\n', '\n')
    marks = list(HEAD.finditer(raw))
    if not marks:
        sys.exit('no "=== N장 ===" blocks in %s' % path)
    out = []
    for i, m in enumerate(marks):
        body = raw[m.end():marks[i + 1].start() if i + 1 < len(marks) else len(raw)].strip('\n')
        screen, speech = body, ''
        sm = re.search(r'^말:\s?', body, re.M)
        if sm:
            screen, speech = body[:sm.start()], body[sm.end():]
        screen = re.sub(r'^화면:\s*\n?', '', screen.strip())
        n = int(m.group(1))
        out.append({'n': n, 'name': str(n), 'heading': '', 'screen': screen.strip(), 'speech': speech.strip(), 'png': None})
    return out


def memo_of(path):
    if not os.path.exists(path):
        sys.exit('missing %s: run the previous slide first' % path)
    txt = io.open(path, encoding='utf-8').read()
    m = re.search(r'^## 들고 가는 메모\s*\n(.*?)(?=^## |\Z)', txt, re.M | re.S)
    if not m:
        sys.exit('%s has no "## 들고 가는 메모" section' % path)
    return m.group(1).strip()


def block(s, kind='장'):
    img = ('화면 그림: %s' % s['png']) if s.get('png') else '화면 그림: (없음 — 글로만 들음)'
    return '--- %s%s ---\n%s\n[화면 글]\n%s\n[말]\n%s' % (s.get('name') or s['n'], kind, img,
                                                     s['screen'] or '(화면 글 없음)', s['speech'] or '(말 없음)')


def cmd_prompt(a):
    meta = load(a.deck)
    slides = meta['slides']
    total = len(slides)
    role_dir = os.path.join(a.run_dir, a.role)
    os.makedirs(role_dir, exist_ok=True)
    L = ['역할: (%s) %s' % (a.role, ROLES[a.role])]
    if meta.get('audience'):
        L.append('발표 정보: ' + meta['audience'])
    if a.stage == 'slide':
        idx = [i for i, s in enumerate(slides) if s['n'] == a.slide]
        if not idx:
            sys.exit('no slide %d' % a.slide)
        i = idx[0]
        memo = '(첫 장입니다. 아직 들은 것이 없습니다.)' if i == 0 else memo_of(os.path.join(role_dir, '%02d.md' % slides[i - 1]['n']))
        L += ['단계: 장 듣기 (%d / 총 %d장)' % (i + 1, total), '',
              '지금까지 들고 온 메모:', memo, '', '지금 장(화면 그림은 이 파일 하나만 Read로 연다):', block(slides[i]), '',
              '"## 이 장에서"에 "듣고 든 생각" 줄을 꼭 넣는다(b는 사람마다). 알아들은 문장이라도 듣는 순간 속으로 든 말이 있으면 문장을 짧게 인용하고 그 말을 그대로 적는다. '
              '공감, 흥미, 의아함, 거부감 어느 쪽이든 실제로 든 것만 적고, 별생각 없이 지나갔으면 "없음"이라고 적는다.', '',
              '출력 파일: ' + os.path.abspath(os.path.join(role_dir, '%02d.md' % a.slide))]
    elif a.stage == 'end':
        memo = memo_of(os.path.join(role_dir, '%02d.md' % slides[-1]['n']))
        L += ['단계: 발표 끝 (총 %d장을 다 들었습니다)' % total, '', '들고 온 메모:', memo, '',
              '출력 파일: ' + os.path.abspath(os.path.join(role_dir, 'end.md'))]
    else:
        if a.role not in 'ac':
            sys.exit('backup stage is for roles a and c')
        end = os.path.join(role_dir, 'end.md')
        if not os.path.exists(end):
            sys.exit('run --stage end first')
        backup = load(a.backup)['slides']
        L += ['단계: 질의응답. 발표가 끝났고 발표자가 백업 장을 엽니다. 아래 백업 장은 그림까지 모두 열어 볼 수 있습니다.', '',
              '발표 끝에 낸 내 출력:', io.open(end, encoding='utf-8').read().strip(), '', '백업 장:'] + \
             [block(s, '번 백업 장') for s in backup] + ['',
              '출력 파일: ' + os.path.abspath(os.path.join(role_dir, 'backup.md'))]
    print('\n'.join(L))


def cmd_split(a):
    slides = parse_text(a.text)
    os.makedirs(a.slides_dir, exist_ok=True)
    meta = {'source': os.path.abspath(a.text), 'audience': a.audience or '', 'slides': slides}
    json.dump(meta, io.open(os.path.join(a.slides_dir, 'slides.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('%d slides (text only, no images) -> %s' % (len(slides), os.path.join(a.slides_dir, 'slides.json')))


def cmd_status(a):
    ns = [s['n'] for s in load(a.deck)['slides']]
    for r in ROLES:
        d = os.path.join(a.run_dir, r)
        done = [n for n in ns if os.path.exists(os.path.join(d, '%02d.md' % n))]
        extra = [f for f in ('end.md', 'backup.md') if os.path.exists(os.path.join(d, f))]
        nxt = next((n for n in ns if n not in done), None)
        print('%s: %d/%d slides%s; next %s' % (r, len(done), len(ns), (' + ' + ', '.join(extra)) if extra else '',
                                              nxt if nxt else ('end' if 'end.md' not in extra else '-')))


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('split'); s.add_argument('text'); s.add_argument('slides_dir')
    s.add_argument('--audience', help='one line: event, audience, length (no study content)')
    q = sub.add_parser('prompt'); q.add_argument('run_dir'); q.add_argument('--deck', required=True)
    q.add_argument('--role', required=True, choices=list(ROLES)); q.add_argument('--slide', type=int)
    q.add_argument('--stage', default='slide', choices=['slide', 'end', 'backup']); q.add_argument('--backup')
    t = sub.add_parser('status'); t.add_argument('run_dir'); t.add_argument('--deck', required=True)
    a = p.parse_args()
    if a.cmd == 'prompt' and a.stage == 'slide' and a.slide is None:
        p.error('--slide is required for stage slide')
    if a.cmd == 'prompt' and a.stage == 'backup' and not a.backup:
        p.error('--backup (a slides dir) is required for stage backup')
    {'split': cmd_split, 'prompt': cmd_prompt, 'status': cmd_status}[a.cmd](a)


if __name__ == '__main__':
    main()
