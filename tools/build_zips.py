#!/usr/bin/env python3
"""
Build the ready-to-upload ZIP of every skill in skills/ into downloads/.

  python3 tools/build_zips.py           rebuild every ZIP
  python3 tools/build_zips.py --check   fail if any ZIP is missing, extra or out of date

Each ZIP holds one top-level folder named after the skill, which is what
Claude's Customize > Skills upload expects. The output is reproducible: fixed
timestamps, sorted entries, and only the executable bit of each file's
permissions kept, so rebuilding an unchanged skill changes nothing.
"""
import argparse
import io
import os
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / 'skills'
DOWNLOADS = ROOT / 'downloads'

# Fixed date for every entry, so the ZIP depends only on the files' contents.
STAMP = (2026, 1, 1, 0, 0, 0)
SKIP_DIRS = {'__pycache__', '.git'}
SKIP_FILES = {'.DS_Store'}
SKIP_SUFFIXES = {'.pyc'}


def skill_files(skill_dir):
    """Every file in a skill folder, sorted, minus caches and OS clutter."""
    out = []
    for dirpath, dirnames, filenames in os.walk(skill_dir):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for f in sorted(filenames):
            if f in SKIP_FILES or Path(f).suffix in SKIP_SUFFIXES:
                continue
            out.append(Path(dirpath) / f)
    return sorted(out, key=lambda p: p.relative_to(skill_dir).as_posix())


def build_zip(skill_dir):
    """The ZIP for one skill, as bytes."""
    name = skill_dir.name
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        added_dirs = set()

        def add_dir(rel):
            if rel in added_dirs:
                return
            added_dirs.add(rel)
            info = zipfile.ZipInfo(rel + '/', STAMP)
            info.create_system = 3  # Unix, so the permission bits are read
            info.external_attr = (0o40755 << 16) | 0x10
            z.writestr(info, b'')

        add_dir(name)
        for path in skill_files(skill_dir):
            rel = path.relative_to(skill_dir)
            parts = rel.parts
            for i in range(1, len(parts)):
                add_dir('/'.join((name,) + parts[:i]))
            info = zipfile.ZipInfo('/'.join((name,) + parts), STAMP)
            info.create_system = 3
            mode = 0o755 if os.access(path, os.X_OK) else 0o644
            info.external_attr = (0o100000 | mode) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, path.read_bytes())
    return buf.getvalue()


def contents(data):
    """What a ZIP holds: each entry's name, permissions and bytes. The check
    compares this rather than the raw file, so a different zlib version on
    another machine can't make an up-to-date ZIP look stale."""
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        return [(i.filename, i.external_attr >> 16, z.read(i)) for i in z.infolist()]


def skills():
    return sorted(p for p in SKILLS.iterdir() if p.is_dir() and (p / 'SKILL.md').is_file())


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument('--check', action='store_true',
                    help='only check; exit 1 if any ZIP needs rebuilding')
    a = ap.parse_args()

    expected = {s.name + '.zip': build_zip(s) for s in skills()}
    present = {p.name for p in DOWNLOADS.glob('*.zip')}

    if a.check:
        problems = []
        for zname, data in expected.items():
            path = DOWNLOADS / zname
            if not path.exists():
                problems.append('%s is missing' % zname)
            elif contents(path.read_bytes()) != contents(data):
                problems.append('%s is out of date' % zname)
        for zname in sorted(present - set(expected)):
            problems.append('%s has no matching folder in skills/' % zname)
        if problems:
            for p in problems:
                print('downloads/' + p, file=sys.stderr)
            print('\nRun: python3 tools/build_zips.py   then commit the downloads/ folder.',
                  file=sys.stderr)
            return 1
        print('All %d skill ZIPs are up to date.' % len(expected))
        return 0

    DOWNLOADS.mkdir(exist_ok=True)
    for zname, data in expected.items():
        path = DOWNLOADS / zname
        if path.exists() and path.read_bytes() == data:
            print('unchanged  downloads/%s' % zname)
        else:
            path.write_bytes(data)
            print('built      downloads/%s' % zname)
    for zname in sorted(present - set(expected)):
        (DOWNLOADS / zname).unlink()
        print('removed    downloads/%s (no matching skill)' % zname)
    return 0


if __name__ == '__main__':
    sys.exit(main())
