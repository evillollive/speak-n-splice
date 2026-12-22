"""Tests for skills/interview-stringout/scripts/verify_quotes.py. All the
interview lines here are invented."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_score_pass import write_docx  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / 'skills' / 'interview-stringout' / 'scripts' / 'verify_quotes.py'
A, B, C = '00:00:01:00', '00:00:10:00', '00:00:20:00'
SAID = ("so I started the bakery in 2009, and, you know, it was really hard at first. "
        "We had one oven. Now harber row has three bakeries.")
BLOCKS = [
    {'tc_in': A, 'tc_out': B, 'speaker': 'Maria', 'text': SAID},
    {'tc_in': B, 'tc_out': C, 'speaker': 'Maria', 'text': "I don't measure the flour, I feel it."},
    {'tc_in': C, 'tc_out': C, 'speaker': 'Interviewer', 'text': 'Except on Sundays.'},
]


class VerifyQuotesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.t = self.tmp / 't.json'
        self.t.write_text(json.dumps(BLOCKS))

    def check(self, trimmed, code, contains='', tc=A, **extra):
        cut = self.tmp / 'cut.json'
        cut.write_text(json.dumps([dict({'id': 'INT-01', 'tc_in': tc, 'trimmed': trimmed}, **extra)]))
        r = subprocess.run([sys.executable, str(SCRIPT), '--transcript', str(self.t), '--cut', str(cut)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        self.assertIn(contains, r.stdout + r.stderr)
        return r.stdout

    def test_exact_and_sentence_cased(self):
        out = self.check('It was really hard at first.', 0, '1 passed, 0 failed')
        self.assertNotIn('warn  ', out)

    def test_curly_apostrophe_is_the_same_word(self):
        self.check('I don\u2019t measure the flour', 0, tc=B)

    def test_changed_added_and_dropped_words_fail(self):
        self.check('It was very hard at first.', 1, 'not word for word')
        self.check('It was really really hard at first.', 1, 'not word for word')
        self.check('It was hard at first.', 1, 'not word for word')
        self.check("I do measure the flour", 1, 'not word for word', tc=B)

    def test_marked_cut(self):
        self.check('I started the bakery in 2009 // We had one oven.', 0)

    def test_marked_cut_out_of_order_fails(self):
        self.check('We had one oven. // I started the bakery', 1, 'not in this order')

    def test_repeated_word_is_placed_where_it_fits(self):
        self.check('Bakery in 2009 // harber row has three bakeries.', 0)

    def test_stray_markers_fail(self):
        for text in ('// We had one oven.', 'We had one oven. //', 'I started // // We had one oven.'):
            self.check(text, 1, 'starts or ends the bite')
        self.check('I started the bakery // in 2009', 1, 'nothing was cut')

    def test_short_marked_cut_warns(self):
        self.check('I started the bakery in 2009, and, // it was really hard at first.', 0, 'only 2 word(s)')

    def test_editor_small_cut(self):
        text = 'I started the bakery in 2009, and, it was really hard at first.'
        self.check(text, 1, 'not word for word')
        self.check(text, 0, small_cuts=['you know'])
        self.check('I started really hard at first.', 1, 'mark it with //',
                   small_cuts=['the bakery in 2009 and you know it was'])

    def test_corrections_must_be_listed(self):
        text = 'Now [Harbor] row has three bakeries.'
        self.check(text, 1, 'not listed in corrections')
        self.check(text, 0, corrections=[{'from': 'harber', 'to': 'Harbor'}])
        self.check(text, 1, 'not word for word', corrections=[{'from': 'garden', 'to': 'Harbor'}])

    def test_splice(self):
        pieces = [{'tc_in': B, 'trimmed': 'I feel it.'}, {'tc_in': A, 'trimmed': 'We had one oven.'}]
        self.check('I feel it. // We had one oven.', 0, 'splice of 2 pieces', tc=B, pieces=pieces)
        self.check('We had one oven. // I feel it.', 1, 'do not equal', tc=B, pieces=pieces)

    def test_unknown_timecode_and_interviewer_fail(self):
        self.check('We had one oven.', 1, 'not in the transcript', tc='00:09:00:00')
        self.check('Except on Sundays.', 1, 'interviewer', tc=C)

    def test_added_punctuation_warns(self):
        self.check('I started the bakery.', 0, 'punctuation after "bakery"')

    def test_bad_input_is_an_error_not_a_pass(self):
        self.check('', 2, 'has no trimmed')
        self.t.write_text('[]')
        self.check('We had one oven.', 2, 'no timecoded blocks')

    def test_word_transcript_and_document(self):
        t = self.tmp / 't.docx'
        write_docx(t, [A + ' - ' + B, 'Maria:', SAID])
        cut = self.tmp / 'cut.json'
        cut.write_text(json.dumps([{'id': 'INT-01', 'tc_in': A, 'trimmed': 'We had one oven.'}]))
        doc = self.tmp / 'd.docx'
        source = [('\u201c' + SAID[:20], True), (SAID[20:] + '\u201d', False)]

        def run(paras):
            write_docx(doc, paras)
            return subprocess.run([sys.executable, str(SCRIPT), '--transcript', str(t), '--cut', str(cut),
                                   '--document', str(doc)], capture_output=True, text=True)
        self.assertEqual(run(['1', '\u201cWe had one oven.\u201d', source]).returncode, 0)
        r = run(['\u201cWe had two ovens.\u201d', source])
        self.assertEqual(r.returncode, 1)
        self.assertIn('was never checked', r.stdout)
        self.assertIn('not in the document', r.stdout)


if __name__ == '__main__':
    unittest.main()
