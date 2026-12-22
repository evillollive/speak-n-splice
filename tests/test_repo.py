"""Checks on the repository's own files: skill front matter, file references,
house style, README links and the ZIPs' layout."""
import json
import os
import re
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = sorted(p for p in (ROOT / 'skills').iterdir() if p.is_dir())
TEXT_SUFFIXES = {'.md', '.py', '.sh', '.yml', '.yaml', '.txt', '.html', '.json'}


def front_matter(skill_md):
    m = re.match(r'^---\n(.*?)\n---\n', skill_md.read_text(encoding='utf-8'), re.S)
    assert m, '%s has no front matter' % skill_md
    out = {}
    for line in m.group(1).splitlines():
        key, _, value = line.partition(':')
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] == '"':
            value = value[1:-1]
        out[key.strip()] = value
    return out


def text_files():
    for p in ROOT.rglob('*'):
        if '.git' in p.parts or not p.is_file() or p.suffix not in TEXT_SUFFIXES:
            continue
        yield p


class SkillFilesTest(unittest.TestCase):
    def test_there_are_skills(self):
        self.assertGreaterEqual(len(SKILLS), 1)

    def test_front_matter(self):
        for skill in SKILLS:
            with self.subTest(skill=skill.name):
                fm = front_matter(skill / 'SKILL.md')
                self.assertEqual(fm.get('name'), skill.name)
                self.assertRegex(fm['name'], r'^[a-z0-9]+(-[a-z0-9]+)*$')
                self.assertLessEqual(len(fm['name']), 64)
                self.assertTrue(fm.get('description'))
                self.assertLessEqual(len(fm['description']), 1024)
                self.assertNotIn('<', fm['description'])

    def test_files_named_in_a_skill_exist_in_that_skill(self):
        # A skill is uploaded on its own, so everything it points to must be inside it.
        for skill in SKILLS:
            for md in skill.rglob('*.md'):
                text = md.read_text(encoding='utf-8')
                for ref in re.findall(r'`([\w./-]+\.(?:py|sh|md|json|html))`', text):
                    if '/' not in ref and not ref.endswith('-template.md'):
                        continue
                    if ref.startswith('review/'):
                        continue  # files the review page is published with
                    with self.subTest(file=str(md.relative_to(skill)), ref=ref):
                        self.assertTrue((skill / ref).is_file(), '%s is not in %s' % (ref, skill.name))

    def test_every_extra_file_is_named_in_its_skill(self):
        # Claude only opens a file it is told about.
        for skill in SKILLS:
            text = '\n'.join(p.read_text(encoding='utf-8') for p in skill.rglob('*.md'))
            for p in skill.rglob('*'):
                if p.is_file() and p.name != 'SKILL.md' and '__pycache__' not in p.parts:
                    with self.subTest(skill=skill.name, file=p.name):
                        self.assertIn(p.name, text)

    def test_headers_are_strict_yaml(self):
        # Claude's upload repairs a sloppy header. Stricter readers reject it.
        try:
            import yaml
        except ImportError:
            if os.environ.get('CI'):
                raise
            self.skipTest('PyYAML is not installed')
        for skill in SKILLS:
            with self.subTest(skill=skill.name):
                header = (skill / 'SKILL.md').read_text(encoding='utf-8').split('---\n')[1]
                fields = yaml.safe_load(header)
                self.assertEqual(fields['name'], skill.name)
                self.assertIsInstance(fields['description'], str)

    def test_every_skill_has_three_sample_jobs(self):
        cases = json.loads((ROOT / 'evals/cases.json').read_text(encoding='utf-8'))
        for skill in SKILLS:
            with self.subTest(skill=skill.name):
                self.assertGreaterEqual(sum(c['skill'] == skill.name for c in cases), 3)
        for c in cases:
            for src in c['files']:
                self.assertTrue((ROOT / 'evals/files' / src).exists(), src)

    def test_skills_never_save_rules_into_themselves(self):
        for skill in SKILLS:
            for md in skill.rglob('*.md'):
                with self.subTest(file=str(md.relative_to(ROOT))):
                    self.assertNotRegex(md.read_text(encoding='utf-8'), r'(?i)becomes a rule (here|there|in the skill)|to a rule here')

    def test_no_pointer_to_a_readme_the_skill_does_not_ship(self):
        for skill in SKILLS:
            if (skill / 'README.md').exists():
                continue
            text = (skill / 'SKILL.md').read_text(encoding='utf-8')
            with self.subTest(skill=skill.name):
                self.assertNotRegex(text, r"(?i)this skill'?s README")

    def test_skills_named_in_other_skills_exist(self):
        names = {s.name for s in SKILLS}
        for skill in SKILLS:
            text = (skill / 'SKILL.md').read_text(encoding='utf-8')
            for ref in re.findall(r'`([a-z]+(?:-[a-z]+)+)`', text):
                if ref in ('video-creative-brief', 'shoot-prep', 'interview-stringout',
                           'film-project') or ref.endswith(('-brief', '-prep', '-stringout')):
                    with self.subTest(skill=skill.name, ref=ref):
                        self.assertIn(ref, names)

    def test_scripts_are_executable(self):
        for script in sorted(ROOT.glob('skills/*/scripts/*')):
            if script.suffix in ('.py', '.sh'):
                with self.subTest(script=script.name):
                    self.assertTrue(script.stat().st_mode & 0o111, '%s is not executable' % script)
                    first = script.read_text(encoding='utf-8').splitlines()[0]
                    self.assertTrue(first.startswith('#!'), '%s has no #! line' % script)


class WorkflowTest(unittest.TestCase):
    def test_every_skill_reads_the_preferences_file(self):
        for skill in SKILLS:
            with self.subTest(skill=skill.name):
                self.assertIn('`Film preferences.md`', (skill / 'SKILL.md').read_text(encoding='utf-8'))

    def test_readme_and_skill_list_the_same_stages(self):
        skill = (ROOT / 'skills/film-project/SKILL.md').read_text(encoding='utf-8')
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        row = re.compile(r'^\| (\d+) \| ([^|]+) \|', re.M)
        table = [int(n) for n, _ in row.findall(skill)]
        self.assertEqual(table, list(range(1, len(table) + 1)))
        self.assertEqual(table, [int(n) for n, _ in row.findall(readme)])
        own = {int(n) for n in re.findall(r'^### Stage (\d+):', skill, re.M)}
        files = {int(p.name.split('-')[0]) for p in (ROOT / 'skills/film-project/stages').glob('[0-9]*.md')}
        self.assertEqual(own | files, set(table))
        self.assertFalse(own & files, 'a stage is described in two places')


class HouseStyleTest(unittest.TestCase):
    def test_no_em_dashes(self):
        for p in text_files():
            with self.subTest(file=str(p.relative_to(ROOT))):
                self.assertNotIn(chr(0x2014), p.read_text(encoding='utf-8'))  # em dash


class ReadmeAndZipsTest(unittest.TestCase):
    def setUp(self):
        self.readme = (ROOT / 'README.md').read_text(encoding='utf-8')

    def test_every_skill_has_a_download_link_that_exists(self):
        for skill in SKILLS:
            with self.subTest(skill=skill.name):
                link = 'raw/main/downloads/%s.zip' % skill.name
                self.assertIn(link, self.readme)
                self.assertTrue((ROOT / 'downloads' / (skill.name + '.zip')).is_file())

    def test_relative_links_in_readmes_exist(self):
        for md in [ROOT / 'README.md', ROOT / 'downloads' / 'README.md']:
            for target in re.findall(r'\]\(([^)#]+)\)', md.read_text(encoding='utf-8')):
                if '://' in target:
                    continue
                with self.subTest(file=md.name, link=target):
                    self.assertTrue((md.parent / target).exists())

    def test_files_listed_in_whats_in_here_exist(self):
        section = self.readme.split('## What\'s in here', 1)[1].split('```')[1]
        for name in re.findall(r'([\w-]+\.(?:md|py|sh|html))', section):
            with self.subTest(name=name):
                self.assertTrue(list(ROOT.glob('**/' + name)), '%s is listed but missing' % name)

    def test_zip_layout(self):
        for skill in SKILLS:
            with self.subTest(skill=skill.name):
                with zipfile.ZipFile(ROOT / 'downloads' / (skill.name + '.zip')) as z:
                    names = z.namelist()
                    self.assertIn(skill.name + '/SKILL.md', names)
                    self.assertTrue(all(n.startswith(skill.name + '/') for n in names))
                    for info in z.infolist():
                        if '/scripts/' in info.filename and not info.is_dir():
                            self.assertTrue((info.external_attr >> 16) & 0o111,
                                            '%s lost its executable bit' % info.filename)


if __name__ == '__main__':
    unittest.main()
