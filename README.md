# Speak-n-Splice

[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](LICENSE)

A Claude skill (named `film-project` inside) for running film projects. It does two jobs:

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
| 4 | Radio cut | `interview-stringout` skill | The script |
| 5 | Revise | `interview-stringout` skill | The locked script |
| 6 | Assemble | this skill | The assembled sequence |

Doc style here means subject voice only: no narration, nothing invented, every quote verbatim.

## What you need

Part 1 (folder layout and status) needs nothing extra. Part 2 (the doc workflow) uses the tools below. The three companion skills aren't published yet, so for now Part 2 is a preview: you can read how it works, but stages 1, 2, 4 and 5 won't run without them.

| Tool | What it's for | Where to get it |
|---|---|---|
| `video-creative-brief` skill | Stage 1 | Not public yet |
| `shoot-prep` skill | Stage 2 | Not public yet |
| `interview-stringout` skill | Stages 4 and 5 | Not public yet |
| Whisper Transcriber Suite | Stage 3 transcription | Free and open source ([listing](https://alternativeto.net/software/whisper-transcriber-suite/about/)) |
| FilmCraft (app and command-line tool, same version) | Stages 3 and 6 | [getartcraft.com/apps/filmcraft](https://getartcraft.com/apps/filmcraft) |
| ffmpeg | Pulling audio from camera files | [ffmpeg.org](https://ffmpeg.org) or `brew install ffmpeg` |

Claude also needs access to your projects folder and your footage drive. In the Claude desktop app, add both as connected folders.

## Install

**Claude (web, desktop, mobile):**
1. Download this repo as a ZIP (green **Code** button > **Download ZIP**).
2. Unzip it, then zip just the `film-project` folder.
3. In Claude, go to Customize > Skills and upload that ZIP.

**Claude Code:** copy the `film-project` folder into `~/.claude/skills/`.

## Use

Just talk to Claude about your film:

- "Start a new film project called Harbor Bakery."
- "Let's pick up the Harbor Bakery project."
- "Tidy up my Harbor Bakery folder."

The first time, Claude asks where your projects folder is. After that it reads `STATUS.md` and tells you where things stand.

## What's in here

```
film-project/
  SKILL.md                  the skill itself
  scripts/extract-audio.sh  pulls every audio channel to its own 16 kHz mono FLAC and prints start timecodes
```

## License

AGPL-3.0-or-later. See [LICENSE](LICENSE).
