# -*- coding: utf-8 -*-
"""Feed a deck to the listener agent one slide at a time.

The listener must not see slides it has not reached, nor go back to earlier ones.
So every listener call gets only: the memo it wrote after the previous slide, and the current slide.
This script splits the deck text and builds each call's prompt; the caller passes the prompt to the
`listener` agent and the agent writes its output file, from which the next memo is taken.

Deck text contract (text.txt), one block per slide:
    === 3장 ===
    화면:
    <screen text, any lines>
    말: <spoken script, may continue over several lines and paragraphs>

Usage:
    python listener_feed.py split  <text.txt> <run_dir>                 -> run_dir/slides.json
    python listener_feed.py prompt <run_dir> --role d --slide 3         -> prompt for slide 3
    python listener_feed.py prompt <run_dir> --role a --stage end       -> final output after the last slide
    python listener_feed.py prompt <run_dir> --role a --stage backup --backup <backup_text.txt>
    python listener_feed.py status <run_dir>                            -> which slide each role has reached
Outputs of the agent go to run_dir/<role>/NN.md (NN = slide), end.md, backup.md.
"""
import argparse, io, json, os, re, sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

ROLES = {
    'a': '발표 뒤 질문하는 청자',
    'b': '청중 여럿(학부생, 임상 대학원생, 교수)',
    'c': '뇌영상·방법론 발표회 질문자(반박할 곳을 모음)',
    'd': '해석 전달 확인(들은 뒤 이 연구가 말한 것을 한 문장으로)',
}
HEAD = re.compile(r'^===\s*(\d+)\s*장\s*===\s*$', re.M)


def parse(path):
    raw = io.open(path, encoding='utf-8').read().replace('\r\n', '\n')
    marks = list(HEAD.finditer(raw))
    if not marks:
        sys.exit('no "=== N장 ===" blocks in %s' % path)
    slides = []
    for i, m in enumerate(marks):
        body = raw[m.end():marks[i + 1].start() if i + 1 < len(marks) else len(raw)].strip('\n')
        screen, speech = body, ''
        sm = re.search(r'^말:\s?', body, re.M)
        if sm:
            screen, speech = body[:sm.start()], body[sm.end():]
        screen = re.sub(r'^화면:\s*\n?', '', screen.strip())
        slides.append({'n': int(m.group(1)), 'screen': screen.strip(), 'speech': speech.strip()})
    return slides


def memo_of(path):
    if not os.path.exists(path):
        sys.exit('missing %s: run the previous slide first' % path)
    txt = io.open(path, encoding='utf-8').read()
    m = re.search(r'^## 들고 가는 메모\s*\n(.*?)(?=^## |\Z)', txt, re.M | re.S)
    if not m:
        sys.exit('%s has no "## 들고 가는 메모" section' % path)
    return m.group(1).strip()


def slide_block(s, label='장'):
    return '--- %d%s: 화면 ---\n%s\n\n--- %d%s: 말 ---\n%s' % (s['n'], label, s['screen'] or '(화면 글 없음)', s['n'], label, s['speech'] or '(말 없음)')


def cmd_prompt(a):
    meta = json.load(io.open(os.path.join(a.run_dir, 'slides.json'), encoding='utf-8'))
    slides = meta['slides']
    total = len(slides)
    role_dir = os.path.join(a.run_dir, a.role)
    os.makedirs(role_dir, exist_ok=True)
    lines = ['역할: (%s) %s' % (a.role, ROLES[a.role])]
    if meta.get('audience'):
        lines.append('발표 정보: ' + meta['audience'])
    if a.stage == 'slide':
        idx = [i for i, s in enumerate(slides) if s['n'] == a.slide]
        if not idx:
            sys.exit('no slide %d' % a.slide)
        i = idx[0]
        memo = '(첫 장입니다. 아직 들은 것이 없습니다.)' if i == 0 else memo_of(os.path.join(role_dir, '%02d.md' % slides[i - 1]['n']))
        out = os.path.join(role_dir, '%02d.md' % a.slide)
        lines += ['단계: 장 듣기 (%d / 총 %d장)' % (i + 1, total), '',
                  '지금까지 들고 온 메모:', memo, '', '지금 장:', slide_block(slides[i]), '',
                  '출력 파일: ' + os.path.abspath(out)]
    elif a.stage == 'end':
        memo = memo_of(os.path.join(role_dir, '%02d.md' % slides[-1]['n']))
        lines += ['단계: 발표 끝 (총 %d장을 다 들었습니다)' % total, '', '들고 온 메모:', memo, '',
                  '출력 파일: ' + os.path.abspath(os.path.join(role_dir, 'end.md'))]
    else:
        if a.role not in 'ac':
            sys.exit('backup stage is for roles a and c')
        end = os.path.join(role_dir, 'end.md')
        if not os.path.exists(end):
            sys.exit('run --stage end first')
        backup = parse(a.backup)
        lines += ['단계: 질의응답. 발표가 끝났고 발표자가 백업 장을 엽니다. 백업 장은 모두 볼 수 있습니다.', '',
                  '발표 끝에 낸 내 출력:', io.open(end, encoding='utf-8').read().strip(), '',
                  '백업 장(B번호는 백업 덱 안의 순서):'] + [slide_block(s, '번 백업') for s in backup] + ['',
                  '출력 파일: ' + os.path.abspath(os.path.join(role_dir, 'backup.md'))]
    print('\n'.join(lines))


def cmd_split(a):
    slides = parse(a.text)
    os.makedirs(a.run_dir, exist_ok=True)
    meta = {'source': os.path.abspath(a.text), 'audience': a.audience or '', 'slides': slides}
    json.dump(meta, io.open(os.path.join(a.run_dir, 'slides.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('%d slides -> %s' % (len(slides), os.path.join(a.run_dir, 'slides.json')))


def cmd_status(a):
    meta = json.load(io.open(os.path.join(a.run_dir, 'slides.json'), encoding='utf-8'))
    ns = [s['n'] for s in meta['slides']]
    for r in ROLES:
        d = os.path.join(a.run_dir, r)
        done = [n for n in ns if os.path.exists(os.path.join(d, '%02d.md' % n))]
        extra = [f for f in ('end.md', 'backup.md') if os.path.exists(os.path.join(d, f))]
        nxt = next((n for n in ns if n not in done), None)
        print('%s: %d/%d slides%s; next %s' % (r, len(done), len(ns), (' + ' + ', '.join(extra)) if extra else '', nxt if nxt else ('end' if 'end.md' not in extra else '-')))


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('split'); s.add_argument('text'); s.add_argument('run_dir')
    s.add_argument('--audience', help='one line: event, audience, length (no study content)')
    q = sub.add_parser('prompt'); q.add_argument('run_dir'); q.add_argument('--role', required=True, choices=list(ROLES))
    q.add_argument('--slide', type=int); q.add_argument('--stage', default='slide', choices=['slide', 'end', 'backup'])
    q.add_argument('--backup')
    t = sub.add_parser('status'); t.add_argument('run_dir')
    a = p.parse_args()
    if a.cmd == 'prompt' and a.stage == 'slide' and a.slide is None:
        p.error('--slide is required for stage slide')
    if a.cmd == 'prompt' and a.stage == 'backup' and not a.backup:
        p.error('--backup is required for stage backup')
    {'split': cmd_split, 'prompt': cmd_prompt, 'status': cmd_status}[a.cmd](a)


if __name__ == '__main__':
    main()
