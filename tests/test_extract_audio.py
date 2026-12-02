"""Tests for skills/film-project/scripts/extract-audio.sh.

Makes small camera-like clips with ffmpeg, runs the script on them, and checks
that every audio channel lands in its own 16 kHz mono FLAC, in the right
order, with the start timecode printed. Needs ffmpeg and ffprobe.
"""
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / 'skills' / 'film-project' / 'scripts' / 'extract-audio.sh'
HAVE_FFMPEG = bool(shutil.which('ffmpeg') and shutil.which('ffprobe'))
# The GitHub check sets REQUIRE_FFMPEG=1 so these tests can never be skipped there.
REQUIRED = os.environ.get('REQUIRE_FFMPEG') == '1'


def ff(*args):
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *args], check=True)


def probe(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(path)],
                       capture_output=True, text=True, check=True)
    return json.loads(r.stdout)['streams']


def peak_db(path):
    """Loudest sample in a file, in dB (about -91 for digital silence)."""
    r = subprocess.run(['ffmpeg', '-nostdin', '-i', str(path), '-af', 'volumedetect',
                        '-f', 'null', '-'], capture_output=True, text=True)
    m = re.search(r'max_volume: (-?[\d.]+|-inf) dB', r.stderr)
    return float('-inf') if m.group(1) == '-inf' else float(m.group(1))


@unittest.skipUnless(HAVE_FFMPEG or REQUIRED, 'ffmpeg and ffprobe are needed for this test')
class ExtractAudioTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        # A1: stereo stream, tone on the left, silence on the right.
        # A2: mono stream with a tone. Video stream carries a start timecode.
        cls.cam = cls.tmp / 'A001_C002.mov'
        ff('-f', 'lavfi', '-i', 'testsrc=size=64x36:rate=24:duration=1',
           '-f', 'lavfi', '-i', 'sine=frequency=440:sample_rate=48000:duration=1',
           '-f', 'lavfi', '-i', 'anullsrc=channel_layout=mono:sample_rate=48000',
           '-f', 'lavfi', '-i', 'sine=frequency=880:sample_rate=48000:duration=1',
           '-filter_complex', '[1:a][2:a]amerge=inputs=2,atrim=duration=1[st]',
           '-map', '0:v', '-map', '[st]', '-map', '3:a',
           '-c:v', 'mpeg4', '-c:a', 'pcm_s16le',
           '-timecode', '01:02:03:04', '-shortest', str(cls.cam))
        # A clip with no audio and no timecode.
        cls.silent = cls.tmp / 'B001_C001.mov'
        ff('-f', 'lavfi', '-i', 'testsrc=size=64x36:rate=24:duration=1',
           '-c:v', 'mpeg4', str(cls.silent))

    def run_script(self, *args):
        return subprocess.run(['bash', str(SCRIPT), *map(str, args)],
                              capture_output=True, text=True)

    def test_every_channel_gets_its_own_file(self):
        out = self.tmp / 'audio1'
        r = self.run_script(out, self.cam)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(sorted(p.name for p in out.iterdir()), [
            'A001_C002_s1_ch1.flac', 'A001_C002_s1_ch2.flac', 'A001_C002_s2_ch1.flac'])
        for f in out.iterdir():
            (stream,) = probe(f)
            self.assertEqual(stream['codec_name'], 'flac')
            self.assertEqual(stream['sample_rate'], '16000')
            self.assertEqual(stream['channels'], 1)

    def test_channels_are_not_mixed(self):
        out = self.tmp / 'audio2'
        self.assertEqual(self.run_script(out, self.cam).returncode, 0)
        self.assertGreater(peak_db(out / 'A001_C002_s1_ch1.flac'), -20)  # left tone
        self.assertLess(peak_db(out / 'A001_C002_s1_ch2.flac'), -80)     # right silence
        self.assertGreater(peak_db(out / 'A001_C002_s2_ch1.flac'), -20)  # second stream

    def test_prints_start_timecode_and_count(self):
        r = self.run_script(self.tmp / 'audio3', self.cam)
        line = next(l for l in r.stdout.splitlines() if l.startswith('A001_C002'))
        self.assertIn('01:02:03:04', line)
        self.assertIn('3 channel file(s)', line)

    def test_clip_without_audio(self):
        out = self.tmp / 'audio4'
        r = self.run_script(out, self.silent)
        self.assertEqual(r.returncode, 0, r.stderr)
        line = next(l for l in r.stdout.splitlines() if l.startswith('B001_C001'))
        self.assertIn('unknown', line)
        self.assertIn('no audio', line)
        self.assertEqual(list(out.iterdir()), [])

    def test_missing_file_is_skipped_but_reported(self):
        out = self.tmp / 'audio5'
        r = self.run_script(out, self.tmp / 'nope.mov', self.cam)
        self.assertEqual(r.returncode, 1)  # so a batch with a missing file is noticed
        self.assertIn('Skipping', r.stderr)
        self.assertEqual(len(list(out.iterdir())), 3)  # the good clip still extracted

    def test_unreadable_file_is_not_called_silent(self):
        bad = self.tmp / 'broken.mov'
        bad.write_text('not a video')
        out = self.tmp / 'audio7'
        r = self.run_script(out, bad, self.cam)
        self.assertEqual(r.returncode, 1)
        line = next(l for l in r.stdout.splitlines() if l.startswith('broken'))
        self.assertIn('unreadable', line)
        self.assertNotIn('no audio', line)
        self.assertEqual(len(list(out.iterdir())), 3)

    def test_same_clip_name_on_two_cards_is_not_overwritten(self):
        # Cameras restart clip numbers on every card.
        for card in ('card A', 'card B'):
            (self.tmp / card).mkdir(exist_ok=True)
            shutil.copy(self.cam, self.tmp / card / 'C0001.mov')
        out = self.tmp / 'audio8'
        r = self.run_script(out, self.tmp / 'card A' / 'C0001.mov',
                            self.tmp / 'card B' / 'C0001.mov')
        self.assertEqual(r.returncode, 0, r.stderr)
        names = sorted(p.name for p in out.iterdir())
        self.assertEqual(len(names), 6)
        self.assertIn('C0001_s1_ch1.flac', names)
        self.assertIn('C0001_2_s1_ch1.flac', names)
        self.assertIn('C0001_2', r.stdout)

    def test_rerun_into_same_folder_overwrites_cleanly(self):
        out = self.tmp / 'audio9'
        self.assertEqual(self.run_script(out, self.cam).returncode, 0)
        self.assertEqual(self.run_script(out, self.cam).returncode, 0)
        self.assertEqual(len(list(out.iterdir())), 3)  # no _2 copies on a second run

    def test_recorder_wav(self):
        # A synced shoot pulls audio from the recorder too (BWF WAV, no video).
        wav = self.tmp / 'ZOOM0001.WAV'
        ff('-f', 'lavfi', '-i', 'sine=frequency=440:sample_rate=48000:duration=1',
           '-f', 'lavfi', '-i', 'sine=frequency=880:sample_rate=48000:duration=1',
           '-filter_complex', 'amerge=inputs=2', '-c:a', 'pcm_s24le', '-write_bext', '1', str(wav))
        out = self.tmp / 'audio10'
        r = self.run_script(out, wav)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(sorted(p.name for p in out.iterdir()),
                         ['ZOOM0001_s1_ch1.flac', 'ZOOM0001_s1_ch2.flac'])

    def test_usage_without_arguments(self):
        r = self.run_script(self.tmp / 'audio6')
        self.assertEqual(r.returncode, 1)
        self.assertIn('Usage:', r.stderr)


if __name__ == '__main__':
    unittest.main()
