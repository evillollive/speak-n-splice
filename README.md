# Speak-n-Splice

[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](LICENSE)

A set of Claude skills for documentary-style filmmaking. The main one, `film-project`, does two jobs:

1. **Keeps every film project organized** (doc, narrative, branded) in one standard folder layout, with a `STATUS.md` file so Claude can pick up where you left off in any session.
2. **Runs doc-style films from brief to assembled cut** in six stages, stopping for your approval after each one: brief, shoot prep, transcribe, radio cut, revise, assemble.

> **Early days.** This works on real projects, but it has only been proven on single-camera interview shoots. See "Not proven yet" in `SKILL.md`. Feedback and issues welcome.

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

## The six stages (doc-style films)

| # | Stage | Done by | You approve |
|---|---|---|---|
| 1 | Brief | `video-creative-brief` skill | The brief |
| 2 | Shoot prep | `shoot-prep` skill | Question list and shot list |
| 3 | Transcribe | this skill | Speaker names and spot-check list |
| 4 | Radio cut | `interview-stringout` skill (included) | The script |
| 5 | Revise | `interview-stringout` skill (included) | The locked script |
| 6 | Assemble | this skill | The assembled sequence |

Doc style here means subject voice only: no narration, nothing invented, every quote verbatim.

## What you need

Part 1 (folder layout and status) needs nothing extra. Part 2 (the doc workflow) uses the tools below. `interview-stringout` is included here. The brief and shoot-prep skills are coming soon, so until then stages 1 and 2 are done by hand.

| Tool | What it's for | Where to get it |
|---|---|---|
| `video-creative-brief` skill | Stage 1 | Coming soon |
| `shoot-prep` skill | Stage 2 | Coming soon |
| `interview-stringout` skill | Stages 4 and 5 | Included, in `skills/interview-stringout` |
| Whisper Transcriber Suite | Stage 3 transcription | Free and open source ([listing](https://alternativeto.net/software/whisper-transcriber-suite/about/)) |
| FilmCraft (app and command-line tool, same version) | Stages 3 and 6 | [getartcraft.com/apps/filmcraft](https://getartcraft.com/apps/filmcraft) |
| ffmpeg | Pulling audio from camera files | [ffmpeg.org](https://ffmpeg.org) or `brew install ffmpeg` |

Claude also needs access to your projects folder and your footage drive. In the Claude desktop app, add both as connected folders.

## Install

**Claude (web, desktop, mobile):**
1. Download this repo as a ZIP (green **Code** button > **Download ZIP**).
2. Unzip it. Inside `skills/`, zip each skill folder you want on its own (`film-project`, `interview-stringout`).
3. In Claude, go to Customize > Skills and upload each ZIP.

**Claude Code:** copy the folders inside `skills/` into `~/.claude/skills/`.

## Use

Just talk to Claude about your film:

- "Start a new film project called Harbor Bakery."
- "Let's pick up the Harbor Bakery project."
- "Tidy up my Harbor Bakery folder."

The first time, Claude asks where your projects folder is. After that it reads `STATUS.md` and tells you where things stand.

## What's in here

```
skills/
  film-project/
    SKILL.md                  folder layout, status and the six-stage doc workflow
    scripts/extract-audio.sh  pulls every audio channel to its own 16 kHz mono FLAC and prints start timecodes
  interview-stringout/
    SKILL.md                         turns interview transcripts into a verbatim, trimmed radio cut
    scripts/score_pass.py            scores the skill's trims against your edit pass
    calibration-log-template.md      starting point for your own calibration log
```

## Interview stringout

Give it interview transcripts, a brief and a target runtime. It pulls selects, trims each bite to the words that earn their place, and delivers a Word document: the cut with every removed word shown struck through, a parked section, a raw selects bank, and flags to check before you lock. Every surviving word is verbatim, checked by script before delivery.

It learns from you. After each edit pass you make on its document, it scores how close its trims were to yours and logs the differences. A pattern becomes a rule only after it shows up on two different films.

Keep your calibration log outside the skill folder (copy `calibration-log-template.md` somewhere of your own), so skill updates never overwrite it.

## License

AGPL-3.0-or-later. See [LICENSE](LICENSE).
