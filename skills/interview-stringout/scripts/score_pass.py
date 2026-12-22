#!/usr/bin/env python3
"""
score_pass.py: score a stringout trim pass.

Two modes:

  Against the client's marked-up Word document (the real measurement):
    score_pass.py --transcript T.docx --client CLIENT_EDIT.docx --run run/trims.json

  Against another run of the same skill (the noise floor):
    score_pass.py --transcript T.docx --run a/trims.json --run b/trims.json

Recall:    of the words the client cut, how many the run had already cut.
Precision: of the words the run cut, how many the client also cut.

Bites the client parked or deleted outright are excluded from the trim score:
those are placement disagreements, and scoring them together hides both.

Prints a markdown block ready to paste into the calibration log.
"""
import argparse, json, re, difflib, sys, statistics
from xml.etree import ElementTree as ET
import zipfile

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
NS = {'w': W}
# Timecode in, then out. The last separator may be ';' (drop-frame), and the
# in and out may be split by a dash, an en dash or just a space or tab.
_T = r'\d\d:\d\d:\d\d[:;]\d\d'
TC = re.compile(r'^(%s)\s*(?:[-\u2013]\s*)?(%s)' % (_T, _T))

_OFF = {'0', 'false', 'off', 'none'}

def _struck(rPr):
    """True if a run's formatting has single or double strikethrough turned on.
    Word writes <w:strike w:val="0"/> when strikethrough is switched off, so the
    element being there is not enough."""
    if rPr is None: return False
    for tag in ('strike', 'dstrike'):
        el = rPr.find('w:' + tag, NS)
        if el is not None and el.get('{%s}val' % W, 'true').lower() not in _OFF:
            return True
    return False

def _run_text(r):
    """A run's text in order. Tabs and line breaks count as spaces, so words on
    either side of them don't fuse into one."""
    out = []
    for n in r:
        tag = n.tag.rsplit('}', 1)[-1]
        if tag == 't': out.append(n.text or '')
        elif tag in ('tab', 'br', 'cr'): out.append(' ')
    return ''.join(out)

def _paras(path):
    root = ET.fromstring(zipfile.ZipFile(path).read('word/document.xml'))
    for p in root.iter('{%s}p' % W):
        runs = []
        for r in p.iter('{%s}r' % W):
            t = _run_text(r)
            if not t: continue
            runs.append({'t': t, 'struck': _struck(r.find('w:rPr', NS))})
        if runs: yield runs

def parse_transcript(path):
    """Timecoded blocks from the source transcript."""
    blocks, cur = [], None
    for runs in _paras(path):
        line = ''.join(r['t'] for r in runs).strip()
        m = TC.match(line)
        if m:
            cur = {'in': m.group(1), 'out': m.group(2), 'text': []}
            blocks.append(cur); continue
        if cur is not None and line and line.rstrip(':').lower() not in ('speaker',) and not line.endswith(':'):
            cur['text'].append(line)
    for b in blocks: b['text'] = ' '.join(b['text'])
    return {b['in']: b for b in blocks if b['text']}

STOP = re.compile(r'^(part 2|selects bank|parked)\b', re.I)

def parse_client_edit(path):
    """Kept vs struck text per bite, from the client's strikethrough pass.
    Only the cut is scored: stop at the selects bank, where nothing is struck
    because it is raw stock, and whose untouched bites would otherwise read as
    'the client cut nothing here' and wreck precision.
    Word merges runs on save, so compare text and never run counts."""
    out, cur = {}, None
    for runs in _paras(path):
        line = ''.join(r['t'] for r in runs).strip()
        if STOP.match(line.lstrip('# ').strip()): break
        m = TC.match(line)
        if m: cur = m.group(1); continue
        if cur and line.startswith('\u201c'):
            out[cur] = {'kept': ''.join(r['t'] for r in runs if not r['struck']),
                        'struck': ''.join(r['t'] for r in runs if r['struck'])}
            cur = None
    return out

def toks(s):
    # Curly apostrophes count as straight ones: Word turns don't into don\u2019t.
    s = re.sub(r'[\u2018\u2019\u02bc]', "'", s)
    s = re.sub(r'[\[\]\u201c\u201d\u2026]', '', s)
    return [w for w in re.sub(r"[^\w\s']", ' ', s.lower()).split() if w]

def kept_positions(src_t, kept_t):
    """Map surviving words onto source positions with a real sequence matcher.
    Greedy search stitches a word to its first occurrence and misplaces the join."""
    sm = difflib.SequenceMatcher(None, src_t, kept_t, autojunk=False)
    out = set()
    for a, _, n in sm.get_matching_blocks(): out.update(range(a, a + n))
    return out

def cut_sets(blocks, tc, kept_text):
    st = toks(blocks[tc]['text'])
    return st, set(range(len(st))) - kept_positions(st, toks(kept_text))

def score(blocks, ref, run, ref_name, run_name):
    TP = FP = FN = 0; rows = []
    for tc, kept in run.items():
        if tc not in ref or tc not in blocks: continue
        st, rcut = cut_sets(blocks, tc, ref[tc])
        _,  ucut = cut_sets(blocks, tc, kept)
        if not rcut and not ucut: continue
        tp, fp, fn = len(rcut & ucut), len(ucut - rcut), len(rcut - ucut)
        TP += tp; FP += fp; FN += fn
        rows.append((tc, len(st), len(rcut), len(ucut), tp))
    rec = TP / (TP + FN) if TP + FN else 0.0
    pre = TP / (TP + FP) if TP + FP else 0.0
    # Shared cuts over every word either side cut. Symmetric, so it suits two
    # runs where neither is the reference.
    agree = TP / (TP + FP + FN) if TP + FP + FN else 0.0
    return {'shared': len(rows), 'recall': rec, 'precision': pre, 'agreement': agree,
            'ref_cut': TP + FN, 'run_cut': TP + FP, 'rows': rows,
            'ref': ref_name, 'run': run_name}

def load_run(path):
    with open(path, encoding='utf-8') as f:
        d = json.load(f)
    # Same file verify_quotes.py checks. Only the cut is scored, and a splice
    # spans several source blocks, so there is no single block to score it on.
    d = [x for x in d if x.get('section', 'cut') == 'cut']
    spliced = [x['tc_in'] for x in d if len(x.get('pieces') or []) > 1]
    if spliced:
        print('note: %d splice(s) not scored: %s' % (len(spliced), ', '.join(spliced)), file=sys.stderr)
    return {x['tc_in']: x['trimmed'] for x in d if x['tc_in'] not in spliced}, len(d)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--transcript', required=True)
    ap.add_argument('--client')
    ap.add_argument('--run', action='append', required=True)
    ap.add_argument('--park', default='', help='comma-separated tc_in the client parked or deleted')
    ap.add_argument('--cut-only', action='store_true', default=True,
                    help='score only bites the client actually placed in the cut (default)')
    a = ap.parse_args()
    blocks = parse_transcript(a.transcript)
    park = {x.strip() for x in a.park.split(',') if x.strip()}
    runs = [(p, *load_run(p)) for p in a.run]

    print('| run | bites | shared | recall | precision | words cut |')
    print('|---|---|---|---|---|---|')
    if a.client:
        ref = {k: v['kept'] for k, v in parse_client_edit(a.client).items() if k not in park}
        if not ref: sys.exit('no bites parsed from the client edit: check the document')
        for p, r, n in runs:
            missing = [tc for tc in r if tc not in blocks]
            if missing:
                print('note: %d bite(s) in %s are not in the transcript and were not scored: %s'
                      % (len(missing), p, ', '.join(sorted(missing))), file=sys.stderr)
            s = score(blocks, ref, r, 'client', p)
            print('| %s | %d | %d | %.0f%% | %.0f%% | %d vs client %d |'
                  % (p, n, s['shared'], 100*s['recall'], 100*s['precision'], s['run_cut'], s['ref_cut']))
    if len(runs) > 1:
        print()
        print('Run-to-run agreement (the noise floor: same skill, same inputs):')
        base = runs[0]
        for p, r, n in runs[1:]:
            s = score(blocks, base[1], r, base[0], p)
            ov = set(base[1]) & set(r)
            smaller = min(base[2], n)
            print('- %s vs %s: %d and %d bites, %d placed in common (%.0f%% of the smaller run); '
                  'on shared bites the two trims agree on %.0f%% of cuts'
                  % (base[0].split("/")[-2] if "/" in base[0] else base[0],
                     p.split("/")[-2] if "/" in p else p,
                     base[2], n, len(ov), 100*len(ov)/smaller if smaller else 0,
                     100*s['agreement']))

if __name__ == '__main__':
    main()
