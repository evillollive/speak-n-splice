"""Tests for skills/interview-stringout/scripts/score_pass.py.

Builds tiny Word documents on the fly (no extra libraries needed) and checks
that recall and precision come out exactly as worked out by hand.
"""
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / 'skills' / 'interview-stringout' / 'scripts' / 'score_pass.py'
sys.path.insert(0, str(SCRIPT.parent))
import score_pass  # noqa: E402

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'


def write_docx(path, paragraphs):
    """paragraphs: list of paragraphs; each is a string or a list of
    (text, struck) runs."""
    body = []
    for p in paragraphs:
        runs = [(p, False)] if isinstance(p, str) else p
        xml_runs = []
        for text, struck in runs:
            rpr = '<w:rPr><w:strike/></w:rPr>' if struck else ''
            xml_runs.append('<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r>'
                            % (rpr, escape(text)))
        body.append('<w:p>%s</w:p>' % ''.join(xml_runs))
    doc = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           '<w:document xmlns:w="%s"><w:body>%s</w:body></w:document>'
           % (W, ''.join(body)))
    with zipfile.ZipFile(path, 'w') as z:
        z.writestr('[Content_Types].xml',
                   '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"/>')
        z.writestr('word/document.xml', doc)


TC1 = '00:00:01:00'
TC2 = '00:00:10:00'
TC3 = '00:00:20:00'
BITE1 = 'So I started the bakery in 2009 and um it was really hard at first.'
BITE2 = 'We bake everything by hand, every single morning.'
BITE3 = 'My mother taught me the sourdough.'

TRANSCRIPT = [
    'Harbor Bakery interview',
    TC1 + ' - 00:00:05:00',
    'Speaker:',
    BITE1,
    TC2 + ' – 00:00:14:00',
    'Speaker:',
    BITE2,
    TC3 + ' - 00:00:24:00',
    'Maria:',
    BITE3,
]

# The client's pass: strikes "So" and "um" in bite 1, and "every single
# morning" in bite 2. Bite 3 sits in the selects bank, below the cut, and must
# be ignored even though nothing in it is struck.
CLIENT = [
    '# Part 1: The cut',
    TC1 + ' - 00:00:05:00',
    [('“', False), ('So ', True),
     ('I started the bakery in 2009 and ', False), ('um ', True),
     ('it was really hard at first.”', False)],
    TC2 + ' - 00:00:14:00',
    [('“We bake everything by hand, ', False),
     ('every single morning.', True), ('”', False)],
    '# Selects bank',
    TC3 + ' - 00:00:24:00',
    '“' + BITE3 + '”',
]


class ScorePassTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.transcript = self.tmp / 'transcript.docx'
        self.client = self.tmp / 'client.docx'
        write_docx(self.transcript, TRANSCRIPT)
        write_docx(self.client, CLIENT)

    def write_run(self, name, trims):
        path = self.tmp / name / 'trims.json'
        path.parent.mkdir()
        path.write_text(json.dumps([{'tc_in': k, 'trimmed': v} for k, v in trims.items()]))
        return path

    def run_script(self, *args):
        r = subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    # Parsing

    def test_transcript_blocks(self):
        blocks = score_pass.parse_transcript(self.transcript)
        self.assertEqual(sorted(blocks), [TC1, TC2, TC3])
        self.assertEqual(blocks[TC1]['text'], BITE1)
        self.assertEqual(blocks[TC2]['out'], '00:00:14:00')  # en dash separator
        self.assertEqual(blocks[TC3]['text'], BITE3)        # speaker line dropped

    def test_client_edit_stops_at_selects_bank(self):
        edit = score_pass.parse_client_edit(self.client)
        self.assertEqual(sorted(edit), [TC1, TC2])
        self.assertEqual(edit[TC1]['struck'], 'So um ')
        self.assertEqual(edit[TC2]['kept'], '“We bake everything by hand, ”')

    # Scoring

    def test_scores_against_client(self):
        blocks = score_pass.parse_transcript(self.transcript)
        ref = {k: v['kept'] for k, v in score_pass.parse_client_edit(self.client).items()}
        # Bite 1: run cuts So, um, at, first (client cut So, um): TP 2, FP 2.
        # Bite 2: run cuts nothing (client cut 3 words): FN 3.
        run = {TC1: 'I started the bakery in 2009 and it was really hard',
               TC2: BITE2}
        s = score_pass.score(blocks, ref, run, 'client', 'run')
        self.assertEqual(s['shared'], 2)
        self.assertEqual(s['ref_cut'], 5)
        self.assertEqual(s['run_cut'], 4)
        self.assertAlmostEqual(s['recall'], 2 / 5)
        self.assertAlmostEqual(s['precision'], 2 / 4)

    def test_perfect_match(self):
        blocks = score_pass.parse_transcript(self.transcript)
        ref = {k: v['kept'] for k, v in score_pass.parse_client_edit(self.client).items()}
        run = {TC1: 'I started the bakery in 2009 and it was really hard at first.',
               TC2: 'We bake everything by hand,'}
        s = score_pass.score(blocks, ref, run, 'client', 'run')
        self.assertEqual((s['recall'], s['precision']), (1.0, 1.0))

    def test_repeated_word_is_placed_correctly(self):
        # "the" appears twice; cutting the second one must not be read as
        # cutting the first.
        blocks = {TC1: {'text': 'the dough and the oven'}}
        st, cut = score_pass.cut_sets(blocks, TC1, 'the dough and oven')
        self.assertEqual(cut, {3})

    def test_bites_nobody_cut_are_skipped(self):
        blocks = score_pass.parse_transcript(self.transcript)
        s = score_pass.score(blocks, {TC3: BITE3}, {TC3: BITE3}, 'a', 'b')
        self.assertEqual(s['shared'], 0)
        self.assertEqual((s['recall'], s['precision']), (0.0, 0.0))

    # Word formatting and typography that real documents contain

    def write_raw(self, name, paragraphs_xml):
        path = self.tmp / name
        doc = ('<?xml version="1.0" encoding="UTF-8"?><w:document xmlns:w="%s"><w:body>%s'
               '</w:body></w:document>' % (W, ''.join('<w:p>%s</w:p>' % p for p in paragraphs_xml)))
        with zipfile.ZipFile(path, 'w') as z:
            z.writestr('word/document.xml', doc)
        return path

    @staticmethod
    def run_xml(text, rpr=''):
        rpr = '<w:rPr>%s</w:rPr>' % rpr if rpr else ''
        return '<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r>' % (rpr, escape(text))

    def test_strikethrough_switched_off_is_not_a_cut(self):
        # Word writes <w:strike w:val="0"/> when strikethrough is turned off.
        path = self.write_raw('off.docx', [
            self.run_xml(TC1 + ' - 00:00:05:00'),
            self.run_xml('\u201cHello ') + self.run_xml('there ', '<w:strike w:val="0"/>')
            + self.run_xml('friend ', '<w:strike w:val="false"/>')
            + self.run_xml('again\u201d', '<w:strike w:val="1"/>')])
        edit = score_pass.parse_client_edit(path)
        self.assertEqual(edit[TC1]['struck'], 'again\u201d')
        self.assertEqual(edit[TC1]['kept'], '\u201cHello there friend ')

    def test_double_strikethrough_is_a_cut(self):
        path = self.write_raw('dstrike.docx', [
            self.run_xml(TC1 + ' - 00:00:05:00'),
            self.run_xml('\u201cHello ') + self.run_xml('there ', '<w:dstrike/>')
            + self.run_xml('friend\u201d')])
        self.assertEqual(score_pass.parse_client_edit(path)[TC1]['struck'], 'there ')

    def test_curly_apostrophe_matches_straight(self):
        blocks = {TC1: {'text': "I don't know why"}}
        _, cut = score_pass.cut_sets(blocks, TC1, 'I don\u2019t know why')
        self.assertEqual(cut, set())

    def test_drop_frame_timecode(self):
        m = score_pass.TC.match('00:00:01;00 - 00:00:05;12')
        self.assertEqual(m.groups(), ('00:00:01;00', '00:00:05;12'))

    def test_tabs_and_line_breaks_separate_words(self):
        path = self.write_raw('tabs.docx', [
            '<w:r><w:t>00:00:01:00</w:t><w:tab/><w:t>00:00:02:00</w:t></w:r>',
            '<w:r><w:t>Speaker:</w:t></w:r>',
            '<w:r><w:t>it was hard</w:t><w:br/><w:t>at first</w:t></w:r>'])
        blocks = score_pass.parse_transcript(path)
        self.assertEqual(blocks['00:00:01:00']['out'], '00:00:02:00')
        self.assertEqual(blocks['00:00:01:00']['text'], 'it was hard at first')

    # Command line

    def test_cli_against_client(self):
        run = self.write_run('run1', {
            TC1: 'I started the bakery in 2009 and it was really hard',
            TC2: BITE2})
        out = self.run_script('--transcript', self.transcript,
                              '--client', self.client, '--run', run)
        self.assertIn('| 2 | 2 | 40% | 50% | 4 vs client 5 |', out)

    def test_cli_park_excludes_bite(self):
        run = self.write_run('run1', {
            TC1: 'I started the bakery in 2009 and it was really hard',
            TC2: BITE2})
        out = self.run_script('--transcript', self.transcript, '--client', self.client,
                              '--run', run, '--park', TC2)
        self.assertIn('| 2 | 1 | 100% | 50% | 4 vs client 2 |', out)

    def test_cli_noise_floor(self):
        a = self.write_run('a', {TC1: 'I started the bakery in 2009 and it was really hard',
                                 TC2: BITE2})
        b = self.write_run('b', {TC1: 'I started the bakery in 2009 and it was really hard at first.'})
        out = self.run_script('--transcript', self.transcript, '--run', a, '--run', b)
        self.assertIn('a vs b: 2 and 1 bites, 1 placed in common (100% of the smaller run)', out)
        self.assertIn('agree on 50% of cuts', out)

    def test_noise_floor_agreement_is_symmetric(self):
        # Run a cuts 4 words of bite 1, run b cuts 2 of them. They share 2 of
        # the 4 words cut in total: 50% either way round, not 100% one way.
        blocks = score_pass.parse_transcript(self.transcript)
        a = {TC1: 'I started the bakery in 2009 and it was really hard'}
        b = {TC1: 'I started the bakery in 2009 and it was really hard at first.'}
        self.assertAlmostEqual(score_pass.score(blocks, a, b, 'a', 'b')['agreement'], 0.5)
        self.assertAlmostEqual(score_pass.score(blocks, b, a, 'b', 'a')['agreement'], 0.5)

    def test_cli_noise_floor_with_empty_run(self):
        a = self.write_run('a', {TC1: BITE1})
        b = self.write_run('b', {})
        out = self.run_script('--transcript', self.transcript, '--run', a, '--run', b)
        self.assertIn('a vs b: 1 and 0 bites, 0 placed in common', out)

    def test_cli_reports_bites_missing_from_transcript(self):
        run = self.write_run('run1', {TC1: BITE1, '09:09:09:09': 'From another interview'})
        r = subprocess.run([sys.executable, str(SCRIPT), '--transcript', str(self.transcript),
                            '--client', str(self.client), '--run', str(run)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('1 bite(s)', r.stderr)
        self.assertIn('09:09:09:09', r.stderr)

    def test_cli_reads_curly_quotes_in_run_file(self):
        path = self.tmp / 'utf8' / 'trims.json'
        path.parent.mkdir()
        trimmed = '\u201cI started the bakery in 2009 and it was really hard at first.\u201d'
        path.write_bytes(json.dumps([{'tc_in': TC1, 'trimmed': trimmed}],
                                    ensure_ascii=False).encode('utf-8'))
        out = self.run_script('--transcript', self.transcript, '--client', self.client,
                              '--run', path)
        self.assertIn('100% | 100% |', out)

    def test_cli_empty_client_edit_fails_clearly(self):
        empty = self.tmp / 'empty.docx'
        write_docx(empty, ['Nothing marked up here'])
        run = self.write_run('run1', {TC1: BITE1})
        r = subprocess.run([sys.executable, str(SCRIPT), '--transcript', str(self.transcript),
                            '--client', str(empty), '--run', str(run)],
                           capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('no bites parsed from the client edit', r.stderr)


if __name__ == '__main__':
    unittest.main()
