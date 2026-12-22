#!/usr/bin/env python3
"""
verify_quotes.py: prove that every quote in a stringout is word for word.

  verify_quotes.py --transcript T --cut cut.json
  verify_quotes.py --transcript T --cut cut.json --document "Script v1.docx"

Exits 0 when every quote passes and 1 when any fails. A failed run is not
delivered. Warnings don't fail the run: read each one.

T is the transcript, as either
  .docx   a timecode line ("00:01:02:03 - 00:01:09:10"), a speaker line ending
          in a colon, then the words
  .json   [{"tc_in", "tc_out", "speaker", "text", "clip"}]   clip is optional,
          and needed when two clips share a timecode

cut.json is a list of bites, in order. score_pass.py reads the same file.
  id           the bite's name, such as "INT-04"
  tc_in        the source block's start timecode
  trimmed      the quote exactly as presented, with " // " at every cut
  clip         optional, as in the transcript
  section      optional: "cut" (default), "parked" or "bank"
  corrections  optional: [{"from": "harber", "to": "Harbor"}]. In the quote the
               corrected words sit in brackets: "[Harbor] Row"
  small_cuts   optional: ["you know"]. One to three word cuts the editor made
               themselves, which are shown with no marker
  pieces       for a splice across answers: [{"tc_in", "clip", "trimmed"}] in
               the order they play. Joined with " // " they must equal trimmed
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score_pass  # noqa: E402

MARK = '//'
WORD = re.compile(r"[^\W_]+(?:['.,:][^\W_]+)*'?")
FEW_WORDS = 4


def plain(s):
    """Straight quotes, so Word's curly ones don't count as a difference."""
    return re.sub('[\u2018\u2019\u02bc]', "'", s).replace('\u201c', '"').replace('\u201d', '"')


def tokens(s):
    """(word lower-cased, word as written, punctuation after it) for each word."""
    s = plain(s)
    found = list(WORD.finditer(s))
    out = []
    for i, m in enumerate(found):
        end = found[i + 1].start() if i + 1 < len(found) else len(s)
        after = re.sub(r'[\s"\[\]]', '', s[m.end():end])
        out.append((m.group().lower().rstrip("'"), m.group(), after))
    return out


def words(s):
    return [t[0] for t in tokens(s)]


def load_transcript(path):
    """{(clip, tc_in): {"text", "speaker"}}"""
    if str(path).lower().endswith('.json'):
        rows = json.loads(Path(path).read_text(encoding='utf-8'))
        out = {}
        for r in rows:
            key = (r.get('clip', ''), r['tc_in'])
            if key in out:
                raise ValueError('two transcript blocks start at %s: give each a clip name'
                                 % ' '.join(key).strip())
            out[key] = {'text': r['text'], 'speaker': r.get('speaker', '')}
        return out
    return {('', tc): {'text': b['text'], 'speaker': ''}
            for tc, b in score_pass.parse_transcript(path).items()}


def undo_corrections(run, corrections, problems):
    """Turn each bracketed correction back into what the transcript says."""
    known = {plain(c['to']).lower(): c['from'] for c in corrections}

    def back(m):
        said = known.get(plain(m.group(1)).lower())
        if said is None:
            problems.append('[%s] is not listed in corrections' % m.group(1))
            return m.group(1)
        return said
    return re.sub(r'\[([^\]]*)\]', back, run)


def match_at(src, run, start, small_cuts):
    """Source positions of run's words if it starts at start, else None. The
    words must be consecutive, except where a listed small cut was lifted out."""
    def step(i, j):
        if j == len(run):
            return []
        if i < len(src) and src[i] == run[j]:
            rest = step(i + 1, j + 1)
            if rest is not None:
                return [i] + rest
        if j:
            for cut in small_cuts:
                if cut and src[i:i + len(cut)] == cut:
                    rest = step(i + len(cut), j)
                    if rest is not None:
                        return rest
        return None
    return step(start, 0)


def place_runs(src, runs, small_cuts, start=0):
    """Place every run in the source, in order and without overlap."""
    if not runs:
        return []
    for s in range(start, len(src)):
        got = match_at(src, runs[0], s, small_cuts)
        if got:
            rest = place_runs(src, runs[1:], small_cuts, got[-1] + 1)
            if rest is not None:
                return [got] + rest
    return None


def check_piece(blocks, piece, bite, problems, warnings):
    key = (piece.get('clip', bite.get('clip', '')), piece['tc_in'])
    block = blocks.get(key)
    if block is None:
        problems.append('timecode %s is not in the transcript' % ' '.join(key).strip())
        return
    if re.match(r'interviewer\b', block['speaker'], re.I) and bite.get('section', 'cut') != 'bank':
        problems.append('%s is the interviewer speaking' % key[1])
    raw = [undo_corrections(r, bite.get('corrections', []), problems)
           for r in piece['trimmed'].split(MARK)]
    runs = [tokens(r) for r in raw]
    if not all(runs):
        return  # an empty run is already reported as a stray marker
    small = [words(c) for c in bite.get('small_cuts', [])]
    for c in small:
        if len(c) >= FEW_WORDS:
            problems.append('small cut "%s" is %d words: mark it with //' % (' '.join(c), len(c)))
    src = tokens(block['text'])
    placed = place_runs([t[0] for t in src], [[t[0] for t in r] for r in runs], small)
    if placed is None:
        alone = [' '.join(t[1] for t in r) for r in runs
                 if place_runs([t[0] for t in src], [[t[0] for t in r]], small) is None]
        for a in alone:
            problems.append('not word for word in %s: "%s"' % (key[1], a))
        if not alone:
            problems.append('the parts are all in %s, but not in this order' % key[1])
        return
    for a, b in zip(placed, placed[1:]):
        gap = b[0] - a[-1] - 1
        if gap == 0:
            problems.append('a // marks a cut, but nothing was cut there')
        elif gap < FEW_WORDS:
            warnings.append('a // for only %d word(s): "%s"'
                            % (gap, ' '.join(t[1] for t in src[a[-1] + 1:b[0]])))
    for r, pos in zip(runs, placed):
        for n, (tok, p) in enumerate(zip(r, pos)):
            if tok[2] and tok[2] != src[p][2]:
                warnings.append('punctuation after "%s" is "%s" here and "%s" in the transcript'
                                % (tok[1], tok[2], src[p][2]))
            same = tok[1] == src[p][1] or (n == 0 and tok[1][1:] == src[p][1][1:])
            if not same and not bite.get('corrections'):
                warnings.append('"%s" is written "%s" in the transcript' % (tok[1], src[p][1]))


def check_bite(blocks, bite):
    problems, warnings = [], []
    text = bite['trimmed']
    parts = [p.strip() for p in text.split(MARK)]
    if not all(words(p) for p in parts):
        problems.append('a // starts or ends the bite, or two sit together')
    if len(parts) > 1 and ' // '.join(parts) != text.strip():
        problems.append('// needs one space on each side')
    pieces = bite.get('pieces') or [{'tc_in': bite['tc_in'], 'trimmed': text}]
    if bite.get('pieces'):
        joined = ' // '.join(p['trimmed'].strip() for p in pieces)
        if joined != text.strip():
            problems.append('the pieces joined together do not equal trimmed')
        warnings.append('splice of %d pieces: check the join keeps the meaning' % len(pieces))
        if len({p.get('clip', bite.get('clip', '')) for p in pieces}) > 1:
            warnings.append('pieces come from different clips: they must be one interview')
    for p in pieces:
        check_piece(blocks, p, bite, problems, warnings)
    first = re.search(r'[^\W\d_]', text)
    if first and first.group().islower():
        warnings.append('the bite does not start with a capital')
    return problems, warnings


def squash(s):
    return re.sub(r'\s+', ' ', plain(s)).strip().strip('"').strip()


def check_document(path, blocks, cut):
    """The Word document must show the checked quotes and no others."""
    problems = []
    shown = []
    for runs in score_pass._paras(path):
        full = ''.join(r['t'] for r in runs).strip()
        if full.startswith('\u201c') or full.startswith('"'):
            shown.append(squash(full))
    quotes = {squash(b['trimmed']): b for b in cut}
    sources = [words(b['text']) for b in blocks.values()]
    for text, b in quotes.items():
        if text not in shown:
            problems.append('%s is not in the document as checked' % b.get('id', b['tc_in']))
    for text in shown:
        if text in quotes:
            continue
        w = words(text)
        if not any(w == s for s in sources):
            problems.append('a quote in the document was never checked: "%s"' % text[:80])
    return problems


def main():
    ap = argparse.ArgumentParser(description='Check that every quote in a stringout is word for word.')
    ap.add_argument('--transcript', required=True)
    ap.add_argument('--cut', required=True)
    ap.add_argument('--document', help='also check the finished Word document')
    a = ap.parse_args()
    try:
        blocks = load_transcript(a.transcript)
        cut = json.loads(Path(a.cut).read_text(encoding='utf-8'))
        if not blocks:
            raise ValueError('no timecoded blocks found in %s' % a.transcript)
        if not isinstance(cut, list) or not cut:
            raise ValueError('%s is not a list of bites' % a.cut)
        for n, b in enumerate(cut, 1):
            for field in ('tc_in', 'trimmed'):
                if not b.get(field):
                    raise ValueError('bite %d has no %s' % (n, field))
    except (OSError, ValueError, KeyError) as e:
        print('Could not check: %s' % e, file=sys.stderr)
        return 2

    failed = warned = 0
    for b in cut:
        problems, warnings = check_bite(blocks, b)
        name = b.get('id', b['tc_in'])
        for p in problems:
            print('FAIL  %s: %s' % (name, p))
        for w in warnings:
            print('warn  %s: %s' % (name, w))
        failed += bool(problems)
        warned += bool(warnings)
    extra = check_document(a.document, blocks, cut) if a.document else []
    for p in extra:
        print('FAIL  document: %s' % p)
    print('%d bites checked: %d passed, %d failed, %d with warnings.%s'
          % (len(cut), len(cut) - failed, failed, warned,
             ' Document: %s.' % ('%d problems' % len(extra) if extra else 'matches')
             if a.document else ''))
    return 1 if failed or extra else 0


if __name__ == '__main__':
    sys.exit(main())
