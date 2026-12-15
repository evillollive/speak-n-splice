# Speak-n-Splice

[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](LICENSE)

A set of Claude skills for documentary-style filmmaking. The main one, `film-project`, does two jobs:

1. **Keeps every film project organized** (doc, narrative, branded) in one standard folder layout, with a `STATUS.md` file so Claude can pick up where you left off in any session.
2. **Runs doc-style films from brief to rough cut** in eight stages, stopping for your approval after each one: brief, shoot prep, transcribe, radio cut, revise, assemble, rough cut and client notes, and color. At every stage it gives you editor's notes on what you hand back.

> **Early days.** This works on real projects, including multi-camera interview shoots. A few parts are still unproven: see "Not proven yet" in `skills/film-project/SKILL.md`. Feedback and issues welcome.

## The folder layout

```
<project name>/
  1 PrePro/        brief, sources, question and shot lists, footage location
  2 Transcripts/   readable transcripts
  3 Scripts/       scripts, radio cuts, selects, edit log
  4 Edits/         current edit project (old versions in _OLD)
  _Claude/         Claude's working files, out of your way
  STATUS.md        where the project stands
```

Footage never goes in the project folder. It stays on your local or external drive.

## The eight stages (doc-style films)

| # | Stage | Done by | You approve |
|---|---|---|---|
| 1 | Brief | `video-creative-brief` | The brief |
| 2 | Shoot prep | `shoot-prep` | Question list and shot list |
| 3 | Transcribe | `film-project` | Speaker names and spot-check list |
| 4 | Radio cut | `interview-stringout` | The script |
| 5 | Revise | `interview-stringout` | The locked script |
| 6 | Assemble | `film-project` | The assembled sequence |
| 7 | Rough cut and client notes | `film-project` | Each new version, alternate versions and short cuts |
| 8 | Color | `film-project` | Each grading pass, shot by shot, on a review page with a note box per shot |

Doc style here means subject voice only: no narration, nothing invented, every quote verbatim.

## What you need

All four skills are in this repo. Part 1 of `film-project` (folder layout and status) needs nothing else. The doc workflow also uses these apps:

| Tool | What it's for | Where to get it |
|---|---|---|
| Pluralyze | Stage 3 sync, only for shoots with more than one camera or separate audio | [github.com/evillollive/Pluralyze](https://github.com/evillollive/Pluralyze) |
| Whisper Transcriber Suite | Stage 3 transcription | [github.com/Milomilo777/whisper-transcriber-suite](https://github.com/Milomilo777/whisper-transcriber-suite) |
| FilmCraft (app and command-line tool, same version) | Stages 3 and 6 | [getartcraft.com/apps/filmcraft](https://getartcraft.com/apps/filmcraft) |
| ffmpeg | Pulling audio from camera files | [ffmpeg.org](https://ffmpeg.org) or `brew install ffmpeg` |

Claude also needs access to your projects folder and your footage drive. In the Claude desktop app, add both as connected folders.

## Install

**Claude (web, desktop, mobile):** download a skill below, then in Claude go to Customize > Skills and upload it. No unzipping needed.

| Skill | Download |
|---|---|
| `film-project` | [film-project.zip](https://github.com/evillollive/speak-n-splice/raw/main/downloads/film-project.zip) |
| `video-creative-brief` | [video-creative-brief.zip](https://github.com/evillollive/speak-n-splice/raw/main/downloads/video-creative-brief.zip) |
| `shoot-prep` | [shoot-prep.zip](https://github.com/evillollive/speak-n-splice/raw/main/downloads/shoot-prep.zip) |
| `interview-stringout` | [interview-stringout.zip](https://github.com/evillollive/speak-n-splice/raw/main/downloads/interview-stringout.zip) |

These are always the latest version. To update a skill later, download it again and upload it over the old one.

**Claude Code:** copy the folders inside `skills/` into `~/.claude/skills/`.

## Use

Just talk to Claude about your film:

- "Start a new film project called Harbor Bakery."
- "Let's pick up the Harbor Bakery project."
- "Tidy up my Harbor Bakery folder."

The first time, Claude asks where your projects folder is. After that it reads `STATUS.md` and tells you where things stand.

## What's in here

```
downloads/                    ready-to-upload ZIP of each skill
tools/build_zips.py           rebuilds the ZIPs from skills/ (run it after changing a skill)
tests/                        tests for the two scripts below
skills/
  film-project/
    SKILL.md                  folder layout, status and the eight-stage doc workflow
    scripts/extract-audio.sh  pulls every audio channel to its own 16 kHz mono FLAC and prints start timecodes
    color/grading.md          how to grade in FilmCraft pass by pass, and the user's color taste
    color/review-page.html    review page template: stills per shot, Looks good / Needs work, notes
    color/manifest-example.json  sample shot list for the review page
  video-creative-brief/
    SKILL.md                  interviews you and builds the creative brief as a Word doc
  shoot-prep/
    SKILL.md                  drafts the interview questions and a grouped shot list from the brief
    prep-log-template.md      starting point for your own prep log
  interview-stringout/
    SKILL.md                         turns interview transcripts into a verbatim, trimmed radio cut
    scripts/score_pass.py            scores the skill's trims against your edit pass
    calibration-log-template.md      starting point for your own calibration log
```

## Creative brief and shoot prep

`video-creative-brief` reads your source material (prep calls, talks, past briefs), tells you what it already knows, then asks only what it needs and builds a formatted brief. It never invents story content: narrative questions, outline and interview topics come from your sources or from you.

`shoot-prep` turns the approved brief into an interview question list (about 20% more questions than you need, so you can cut) and a shot list grouped by location and setup. When you cut the list, it logs what you changed and learns from it. The shot list half is new and hasn't been through a real shoot yet.

## Interview stringout

Give it interview transcripts, a brief and a target runtime. It pulls selects, trims each bite to the words that earn their place, and delivers a Word document: the cut with every removed word shown struck through, a parked section, a raw selects bank, and flags to check before you lock. Every surviving word is verbatim, checked by script before delivery.

It learns from you. After each edit pass you make on its document, it scores how close its trims were to yours and logs the differences. A pattern becomes a rule only after it shows up on two different films.

Keep your calibration log outside the skill folder (copy `calibration-log-template.md` somewhere of your own), so skill updates never overwrite it.

## Changing a skill

Edit the files under `skills/`, then rebuild the downloads and run the tests:

```
python3 tools/build_zips.py
python3 -m unittest discover -s tests
```

The tests need Python 3 and ffmpeg. GitHub runs the same checks on every pull request.

## License

AGPL-3.0-or-later. See [LICENSE](LICENSE).
