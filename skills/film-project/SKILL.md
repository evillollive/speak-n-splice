---
name: "film-project"
description: "Set up, organize or resume a film or video project, and run doc-style films in stages from brief to delivery. Use when the user starts, names, tidies or picks up a film project, asks where a film stands, or wants one job on a film: sync or transcribe footage, assemble a FilmCraft sequence, review a cut or client notes, make short versions, lock picture, color grade, prepare or check an AAF or mix for sound, or caption, export and deliver."
---

# Film project

Two parts. Part 1 applies to every film project, whatever kind: where it lives, how its folder is laid out, and how its status is kept. Part 2 is the workflow for doc-style films (brief to finished film). Use Part 2 only when the film is doc-style; other kinds of film use Part 1 and whatever workflow fits.

# Part 1: Every film project

## Where

Projects live in one projects folder the user chooses, one subfolder per project: `<projects folder>/<project name>`. A synced cloud folder (Dropbox, Google Drive, OneDrive, iCloud) works well, so files are backed up and reachable from any device. If the user hasn't said where their projects folder is, ask once and note it in the project's `STATUS.md` and in their preferences file.

Footage never goes in the projects folder: it stays on a local or external drive, connected to the session separately.

## The user's preferences

The user's own taste, paths and app choices live in `Film preferences.md` in their projects folder, not in this skill. Read it at the start of every session. **It wins over any default in the film skills.** If there isn't one, offer once to start it from `preferences-template.md` in this skill's folder, then carry on with the defaults. When the user states a standing preference ("always", "never", "from now on"), add it there and say so. A note about one film goes in that film's `STATUS.md` or edit log instead.

## Layout

```
<project name>/
  1 PrePro/
  2 Transcripts/
  3 Scripts/
  4 Edits/
    _OLD/
  _Claude/
  STATUS.md
```

| Folder | Holds |
|---|---|
| `1 PrePro` | Everything before the shoot, kept flat: source materials (call recordings and transcripts, talks, links, bios, references), the brief, question lists, shot lists, and `Footage location.txt` |
| `2 Transcripts` | Readable transcript documents |
| `3 Scripts` | Scripts and radio cuts in every version, selects lists, the edit log |
| `4 Edits` | The current edit project file(s). Every superseded project goes in `4 Edits/_OLD`. The editing app's own folders (auto-save and the like) stay where the app puts them |
| `_Claude` | Everything Claude needs only for its own work. For doc films: `Transcribe Inbox` (the transcriber's watched folder), `Audio` (per-channel audio pulled from the camera files), `Transcript data` (word-level transcripts), `Script data` (the bite data each script version is built from, `data-vN`), `Claude outputs` (tests and scratch files) |
| `STATUS.md` | Where the project stands: current files, what's waiting on whom, open items, guardrails |

`Footage location.txt` names the drive and folder the footage is on and what each camera card or folder holds, plus anything needed to play it (a special app build, a codec).

## Rules

- The root holds only these folders and `STATUS.md`. No loose files.
- The user's working files sit in the numbered folders; Claude's machinery stays in `_Claude`.
- Files carry version numbers. When a new version of an edit project is saved, the old one moves to `4 Edits/_OLD`. Before moving one, check it holds nothing the current project doesn't.
- Moving or renaming files: say exactly what will move and get a yes first. Never delete anything without asking.
- After moving edit projects, remind the user to open them from the new location. Project files that point at footage on an external drive keep working when the project folder moves.
- If a tool watches a folder in the project (a transcriber's inbox, say), tell the user to repoint it after a move.
- Never run a build and a save-to-folder of the same file at the same time: the old copy gets saved.

## Status

Read `STATUS.md` first in every session. Update it whenever something is decided, delivered or approved, before ending the session. This holds even when the work was one small job in its own session, such as a sound handoff or a color pass: the next session knows only what the file says. If there is none, the project is new: create the layout and the file.

## Tidying an existing project

List what's there, propose where each item goes in a short table, get a yes, then move. Duplicates and leftovers go to `_Claude` (or are flagged for deletion), not into the numbered folders.

# Part 2: Doc-style films

This part runs a doc-style video project in ten stages and stops for the user's approval after each one. It is thin on purpose: the craft lives in the skills it calls. It holds the order, the gates, and the technical steps no other skill owns (transcribe, assemble, color, sound and delivery).

Doc style means subject voice only. No narration, nothing invented, every quote verbatim.

### Stages

| # | Stage | Do it with | Gate: what the user approves |
|---|---|---|---|
| 1 | Brief | `video-creative-brief` | The brief |
| 2 | Shoot prep | `shoot-prep` | Their cut-down question list and the shot list |
| 3 | Transcribe | `stages/3-transcribe.md` | Speaker names and the spot-check list |
| 4 | Radio cut | `interview-stringout` | The script, after as many rounds as it takes |
| 5 | Revise and learn | `interview-stringout` | The locked script |
| 6 | Assemble | `stages/6-assemble.md` | The assembled sequence |
| 7 | Rough cut, client notes and picture lock | `stages/7-rough-cut.md` | Each new version, then the lock |
| 8 | Color | `stages/8-color.md`, then `color/grading.md` | Each pass, shot by shot, on the review page |
| 9 | Sound | `stages/9-sound.md` | The handoff before it goes out, then the mix |
| 10 | Captions, export and delivery | `stages/10-delivery.md` | The finished files, before they go to the client |

**Read only the file for the stage you are on.** Read `stages/filmcraft.md` as well before opening, building or changing a FilmCraft project file (stages 3, 6 and 7, and any later stage that touches one).

**One small job.** When the user asks for one thing (check these files for sound, make a short, fix a line), read `Film preferences.md`, `STATUS.md` and that stage's file, and do the job. Skip the update check and the project questions unless the job needs an answer. Still say so if an earlier gate was missed and it matters, and still update `STATUS.md` at the end.

Color and sound can run at the same time, but only after picture lock. B-roll selection is not a stage yet.

Never start a stage before the gate ahead of it is passed. Never skip the gate because the next step looks obvious. If the user chooses to go ahead early, say what it risks once, note it in `STATUS.md` and carry on. Work in small increments the user can review.

**Editor's notes at every gate.** When the user hands back a stage (brief, questions, radio cut, assembly, each cut version), review it like a seasoned editor and give notes, not just a summary. First say briefly what they kept, changed, moved or added. Then give numbered notes, each one specific and checkable with a timecode or line: music edits that no longer land after a reorder, audio gaps or dropouts, trims that change what the subject meant, lines that end mid-thought, leftover partial words, pacing, redundancy, guardrail risks (branding, screens, identifying details) and anything needing clearance. Say plainly when something is fine. Keep it short, and log the notes in the edit log.

If a called skill or app is not installed, say so and point the user to what this workflow needs: the skills `video-creative-brief`, `shoot-prep` and `interview-stringout`, plus Pluralyze (github.com/evillollive/Pluralyze) for shoots with more than one camera or separate audio, Whisper Transcriber Suite (github.com/Milomilo777/whisper-transcriber-suite), FilmCraft, app and command-line tool at the same version (getartcraft.com/apps/filmcraft), and ffmpeg (ffmpeg.org). All the skills are at github.com/evillollive/speak-n-splice. Do not improvise its job.

### Start of a full session

For working through the stages, not for one small job.

1. Read the user's `Film preferences.md` and the project's `STATUS.md` (Part 1). If there is no `STATUS.md`, set up the project per Part 1 and start at stage 1.
2. Check for updates and report what changed: the FilmCraft app and its command-line tool (same version, always), Whisper Transcriber Suite, and the skills this one calls.
3. Look before asking. List the connected folders and the Applications folder yourself and work out which tools are there. Do not ask the user what is installed.
4. Then ask, once and up front, for everything only the user can supply. Do not drip questions through the session.

Update `STATUS.md` at every gate: current stage, decisions made, open questions, file versions.

File locations in the stage files follow the Part 1 layout.

### Questions to ask every project

- How many cameras were on the interview? ("Single camera" means cameras on the interview, not cameras brought to the shoot.)
- Was audio recorded separately from the camera?
- Which camera and clips hold the interview, and is there usable talking anywhere else (on-the-fly bites while the subject works)?
- Who speaks on the recordings?
- Target runtime, and any shorter versions.
- Guardrails the subject set (what must not be shown or said).
- Does the subject get to see the cut before it goes out? Who else signs off?
- Who does color and sound, and in which app?
- Delivery specs: formats, frame sizes (including any vertical or square version), loudness, captions.

### Stage 1: Brief

Run `video-creative-brief`. It reads every source before asking anything.

### Stage 2: Shoot prep

Run `shoot-prep`. It drafts more questions than needed so the user can cut, and a shot list grouped by location and setup.

### Stage 4: Radio cut

Run `interview-stringout` with the transcripts, the brief and the question list.

- Target length: 50% over the stated runtime, unless the user gives a number. Editors cut by subtraction and want something to cut.
- Strong bites that did not make the cut go in the bank at the end of the script.
- Every bite's caption carries its clip and timecode, so stage 6 can cut from it.
- Keep the bite data (the kept words per bite, per clip) in `_Claude/Script data/data-vN`. Stage 6 reads it.

### Stage 5: Revise and learn

- The user usually edits a downloaded copy of the script. If the edited file is not in the folder, ask them to attach it. Do not go looking twice.
- Always build a clean version of the script for approval before assembling anything.
- Keep `3 Scripts/<project> edit log.md`: every change in every pass, and the patterns seen. Changes the user makes in FilmCraft after stage 6 go in the same log.
- When the script locks, the edit log becomes one entry in the stringout skill's calibration log, not one per round. A pattern becomes a rule only after two films, and the rule goes in `Film preferences.md`, never in a skill file: updates replace those.

### Not proven yet

- Stage 10, and the steps in stage 9 for when a mix comes back. They have not been through a full film. Say so the first time, and note what the user changes.
- Speaker labels on on-the-fly clips are by reading, unverified.
- A paper edit in Open Filmmaker Toolkit as the review surface for stages 4 and 5.

### Standing rules

- Plain language. The user may not be a coder.
- Say when something is wrong or could be better. Do not wait to be asked.
- By default subjects get a name key on screen, so the cut needs no self-introduction.
- Finishing happens in FilmCraft unless the user's preferences or the project say otherwise.
