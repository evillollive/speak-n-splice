---
name: film-project
description: Set up, organize or resume any film project (doc, narrative, branded) in a standard folder layout, and run doc-style films in FilmCraft in ten gated stages, from brief through rough cut, client notes, picture lock, color, sound and delivery.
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

| # | Stage | Skill that does the work | Gate: what the user approves |
|---|---|---|---|
| 1 | Brief | `video-creative-brief` | The brief |
| 2 | Shoot prep | `shoot-prep` | Their cut-down question list and the shot list |
| 3 | Transcribe | this skill | Speaker names and the spot-check list |
| 4 | Radio cut | `interview-stringout` | The script, after as many rounds as it takes |
| 5 | Revise and learn | `interview-stringout` | The locked script |
| 6 | Assemble | this skill | The assembled sequence |
| 7 | Rough cut, client notes and picture lock | this skill | Each new version, then the lock |
| 8 | Color | this skill, `color/grading.md` | Each pass, shot by shot, on the review page |
| 9 | Sound | this skill, with whoever mixes | The handoff before it goes out, then the mix |
| 10 | Captions, export and delivery | this skill | The finished files, before they go to the client |

Color and sound can run at the same time, but only after picture lock. B-roll selection is not a stage yet.

Never start a stage before the gate ahead of it is passed. Never skip the gate because the next step looks obvious. If the user chooses to go ahead early, say what it risks once, note it in `STATUS.md` and carry on. Work in small increments the user can review.

**Editor's notes at every gate.** When the user hands back a stage (brief, questions, radio cut, assembly, each cut version), review it like a seasoned editor and give notes, not just a summary. First say briefly what they kept, changed, moved or added. Then give numbered notes, each one specific and checkable with a timecode or line: music edits that no longer land after a reorder, audio gaps or dropouts, trims that change what the subject meant, lines that end mid-thought, leftover partial words, pacing, redundancy, guardrail risks (branding, screens, identifying details) and anything needing clearance. Say plainly when something is fine. Keep it short, and log the notes in the edit log.

If a called skill or app is not installed, say so and point the user to what this workflow needs: the skills `video-creative-brief`, `shoot-prep` and `interview-stringout`, plus Pluralyze (github.com/evillollive/Pluralyze) for shoots with more than one camera or separate audio, Whisper Transcriber Suite (github.com/Milomilo777/whisper-transcriber-suite), FilmCraft, app and command-line tool at the same version (getartcraft.com/apps/filmcraft), and ffmpeg (ffmpeg.org). All the skills are at github.com/evillollive/speak-n-splice. Do not improvise its job.

### Start of every session

1. Read the user's `Film preferences.md` and the project's `STATUS.md` (Part 1). If there is no `STATUS.md`, set up the project per Part 1 and start at stage 1.
2. Check for updates and report what changed: the FilmCraft app and its command-line tool (same version, always), Whisper Transcriber Suite, and the skills this one calls.
3. Look before asking. List the connected folders and the Applications folder yourself and work out which tools are there. Do not ask the user what is installed.
4. Then ask, once and up front, for everything only the user can supply. Do not drip questions through the session.

Update `STATUS.md` at every gate: current stage, decisions made, open questions, file versions.

File locations in the stages below follow the Part 1 layout.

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

Run `video-creative-brief`. Read every source before asking anything.

### Stage 2: Shoot prep

Run `shoot-prep`. It drafts more questions than needed so the user can cut, and a shot list grouped by location and setup.

### Stage 3: Transcribe

Goal: a word-level, speaker-labelled transcript on every clip that has talking, loaded onto the clips in a FilmCraft project.

0. **Sync first, if needed.** If the interview had more than one camera, or audio was recorded separately, sync everything with Pluralyze (github.com/evillollive/Pluralyze) before anything else. Write its settings file for the shoot (media folder, day folders, camera folders, recorder folders, and each camera's audio offset: 0.0426 for DJI MP4s, 0 if unsure), run `python3 pluralyze/run.py <settings file>`, and read every day's report CSV for clock-only placements and other flags before going on. Spot-check a few claps with its `slatecheck.py`. It writes a FilmCraft project with a synced sequence per take, which replaces importing raw clips in step 7. It handles any number of cameras of any common make (anything ffmpeg can read with a sound track: MP4, MOV, MXF and so on) and any recorder (BWF WAV at any sample rate, or plain audio files). Blackmagic RAW and RED files need proxies or a transcode first. With no recorder, set `audio_folders` to `[]` and it syncs every camera to the first one (or to `reference_camera`). A camera that recorded no sound cannot be synced by sound: tell the user rather than improvising a sync. On a synced shoot, pull audio from the recorder files as well as the cameras: the recorder usually holds the lavalier.
1. **Pull audio.** For each camera file with talking, extract every audio channel to its own 16 kHz mono FLAC in `_Claude/Audio` with `scripts/extract-audio.sh` (in this skill's folder). The script also prints each clip's start timecode. This is fast: 18 clips of cinema-camera footage took about two minutes.
2. **Pick what to transcribe.** For a sit-down interview, use the subject's lavalier channel. For on-the-fly clips, use a mix of the channels. Copy those files into `_Claude/Transcribe Inbox`.
3. **Transcribe.** Whisper Transcriber Suite watches the inbox. The app must be open on the user's computer. Settings: JSON output on, per-word timestamps on, hotwords from the brief (names, products, jargon), speaker count set to the real number of people, never Auto. The app only picks up new files. Its settings window ignores background clicks, so changing settings needs the user or full control of the screen.
4. **Label speakers.** Do not trust the app's speaker labels. For a sit-down interview, label each segment by microphone level: the subject when the lavalier channel is louder than the camera microphone, otherwise the interviewer. Decide per segment, not per word, and compare the louder of the lavalier channels against the camera microphone. For on-the-fly clips this does not work: label them by reading, and mark unsure segments as unsure. Anyone who is not an interviewee can be labelled "Interviewer".
5. **Spot check.** List words the transcriber scored below 0.5 confidence, leaving out fillers, plus every name and figure, with timecodes. A phrase repeated several times in a row is often a transcriber stutter: re-run that passage before trusting it.
6. **Build the transcript.** One corrected file per clip with words, times, speaker and start timecode, and one readable document covering every transcribed clip, interview and on-the-fly alike, with timecodes.
7. **Load into FilmCraft.** Import the clips (or open Pluralyze's FilmCraft project on a synced shoot), set each clip's transcript, save the project to `4 Edits`. Details under "FilmCraft" below.

Gate: the user confirms speaker names and answers the spot-check list.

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
- When the script locks, the edit log becomes one entry in the stringout skill's calibration log, not one per round. A pattern becomes a rule there only after two films.

### Stage 6: Assemble

Goal: a FilmCraft sequence that matches the locked script, saved as a project the user opens.

1. From the locked script's bite data, find each kept run of words in the clip's word timings. That gives one in and out per unbroken run, so a bite with internal cuts becomes several pieces.
2. Handles: half a second before the first word and after the last word of each bite. At an internal join, at most two frames, and never past the midpoint to the neighbouring word.
3. Build the sequence with the command-line tool, one piece at a time in script order. Do not add bite markers: they don't move with the user's edits and are not useful to a human.
4. Check: piece count matches, and total length is the script length plus handles.
5. Save to `4 Edits` with a version number, and move the project it replaces into `4 Edits/_OLD`. Tell the user the length, the piece count, and anything to listen for.

Gate: the user watches it.

### Stage 7: Rough cut, client notes and picture lock

The user cuts in FilmCraft from the assembly. Claude reviews each version they save and turns client notes into alternate versions.

**Reviewing a version.** Read the saved project (never the open one; say which save date you read). Compare it with the previous version bite by bite: bites added, cut, moved, brought back from Parked, lines pulled fresh from the transcript, trims. List the b-roll, music, stock and graphics added, and how much of the b-roll came from Claude's selects. Pull one frame from every b-roll shot, make a contact sheet, and check it against the subject's guardrails and anything that needs clearance (branding, artwork, stock licences). Log the pass in the edit log.

**Meaning check, on every version.** Trims and splices can change what a line says even when every word is verbatim. For each bite that was trimmed or joined since the last version, whoever did it, read the subject's full answer in the transcript next to the line as cut, and ask:
- Did the cut drop the setup that says who or what the line is about ("in this field", "for me", "sometimes")?
- Does a join turn two thoughts into one claim the subject never made?
- Does it now sound harsher, more certain or more sweeping than the full answer?
- Would the subject be comfortable hearing it played to people they work with?

Flag every yes with the timecode, the full answer, the line as cut, and a fix in the subject's own words with its length. This is a note, not a veto: the user decides. (Learned when a subject asked to change a line whose setup had been trimmed off: the joined line read as a swipe at the whole field.)

**Client notes.** Answer each note with concrete options built from the cut, the Parked bites and the bank, with timings. Give a view on which is stronger and why. When a note suggests a different structure, offer it as an alternate version rather than replacing the user's cut.

**Building alternate versions.** Duplicate the user's sequence for each version, so their cut stays untouched:
1. Mark section boundaries at the start of bites (timeline seconds, snapped to frames).
2. Razor the dialogue, b-roll and nat-sound tracks at those boundaries with `timeline.razor` per track. Leave the music tracks alone: say the music needs re-cutting.
3. Move every clip on those tracks in one `timeline.move` far past the end, then a second `timeline.move` to its section's new position. Two steps avoid collisions.
4. New picture ideas (say, shots that put a theme on screen earlier) go on a new track above, labelled, so the user can delete the track to undo them.
5. Check: no overlaps on any track, length unchanged, dialogue in the new order.
Name versions `<film> v. 2a (what changed)`. Update STATUS.md and the edit log.

**Getting new sequences into the user's project.** FilmCraft cannot import another `.fcproj` ("unrecognised format"), AAF import does not bring sequences across, and the command line can only drive the live app through a local port on the user's Mac, which needs a session running there (see `color/grading.md`). So, from the sandbox: ask the user to save and close the project; check the source sequence is the one you built from; back up their file to `_Claude/Claude outputs`; add the sequences to their file; write it back under the same name; tell them to reopen it. Never write into a project while it is open.

**Alternate versions.** When a note or an idea could go more than one way, build each way as its own sequence (`v. 2a`, `v. 2b`) rather than describing the options. Two or three at most, each changing one clear thing, named for what it changes.

**Short cuts.** Once the main edit is locked, build short versions straight in FilmCraft, not as scripts: the user would rather watch them. Make three, differing mostly in how they open (an idea in the subject's words, the strongest line as a cold open, the robot or product in action first). Use only bites and b-roll from the main edit, moved as whole sections the same way as alternate versions, and add little or nothing new. Keep the client's must-have lines in all three. Aim for the stated length (about 90 seconds for social), end on the end card, leave music out and say so. Name them `<film> short 1 (what opens it)`. A script first is only for before a main edit exists, or when the user asks for one. Shorts built before the lock go stale: rebuild them from the locked cut rather than patching them.

**Picture lock.** Lock before color or sound starts. After it, even a small change means re-timing both. Before asking the user to lock, check:
1. The client has approved the cut.
2. The subject has seen it, if they were promised a look or the film speaks for them. Send it to them before sound goes out, not after.
3. The meaning check has been run on the version being locked, and its flags are answered.
4. Music edits land where they should after any reorder, and no line ends mid-thought.
5. Clearances are listed with who owes what (artwork, stock, logos, music licences, releases). They take longest, so start them early. An open one doesn't stop the lock unless losing the shot would change the cut.

Then name the locked sequence and its exact length in `STATUS.md`. If something must change after lock, make it in a copy, and write a change list for color and sound: old and new timecodes, the words that changed, and how far everything after it moved.

Gate: the user says it is locked.

### Stage 8: Color

Goal: a graded copy of the locked cut, approved shot by shot by the user. Follow `color/grading.md`: grade in a `<film> COLOR` copy through the app's control channel from a session on the user's Mac, back up before every pass, and send each pass as a review page built from `color/review-page.html` so the user can mark each shot and leave notes. Start from the defaults listed there and the user's own color notes in `Film preferences.md`. If the user grades in another app or hands color off, this stage is the handoff and a check of what comes back: same length, same cut, nothing missing.

Gate: every shot marked approved.

### Stage 9: Sound

Goal: a finished mix, in sync with the locked cut.

**Sound handoff (AAF for audio post).** Before the AAF goes to the audio house, check that every stereo source came out stereo. Music, sound effects and logo stings are usually stereo. Put them on stereo tracks in the sequence, not on a mono dialogue track. If the AAF is made in another app (for example DaVinci Resolve), that app can turn stereo clips into mono files that hold only the left channel. Run `ffprobe` on every exported media file for music and effects and confirm it shows 2 channels. If any came out mono, rebuild them in stereo from the originals: same file names, same length (handles included), resampled to the session rate, with the left channel checked against the mono file. Add full-length stereo stems that start at 00:00:00:00 and a README with each cue's in and out timecode. Put them in a folder of their own for the user to share. Send nothing to the audio house without the user's go-ahead.

FilmCraft's own AAF export has not been tried for this. Test it on a short sequence before relying on it. Send the audio house, with the AAF, a reference video with burned-in timecode and the loudness spec.

**When the mix comes back.** Expect a full mix and splits (dialogue, music, effects).
1. Run `ffprobe` on each file: 2 channels, the right sample rate, and a length that matches the sequence it was mixed for. If two versions of the cut exist, say which one it fits.
2. Lay the mix in a copy of the locked, graded sequence, starting at the first frame, and mute the production tracks under it.
3. Check sync near the start, middle and end, and at every place the cut changed after the handoff.
4. Measure loudness with ffmpeg's `ebur128` filter and compare it with the spec. Report the number; don't change the mix.
5. Shorts need sound too. They can usually be built from the splits, plus any line that differs from the main cut.

Gate: the user listens and approves the mix.

### Stage 10: Captions, export and delivery

Goal: finished files that meet the spec, checked before anyone outside sees them.

1. **Confirm the specs** for every version: format, frame size, frame rate, loudness, captions, file names.
2. **Captions.** Build an SRT for each version from the corrected word timings and the locked sequence, not from a fresh transcription. Words are verbatim to the final audio. Keep to two lines, break at natural pauses, and check every name. Offer burned-in captions for social versions. If the film is about accessibility or the client requires it, raise audio description or a text version early.
3. **Export** from the graded sequence with the final mix. The user exports in the app unless they ask Claude to drive it.
4. **Check each file:** `ffprobe` for size, frame rate, length and channels; the first and last frames; no black or missing frames; loudness; captions in sync at the start, middle and end. Tell the user to watch it once all the way through, because these checks don't replace that.
5. **Clearances:** list anything still open. Say plainly if the film isn't clear to publish.
6. **Close out.** Put the final files where the user wants them, update `STATUS.md` with what was delivered, and finish the edit log and calibration log.

Nothing goes to the client, the subject or a public page without the user's go-ahead.

Gate: the user approves the finished files.

### FilmCraft

The command-line tool runs in the session's sandbox, and the app on the user's computer opens the result. Download the release that matches the app version and verify its checksum. If the sandbox resets between sessions, redo this each time (about a minute).

```
filmcraft-cli --project p.fcproj --save import <files>
filmcraft-cli --project p.fcproj --save run script.jsonl
filmcraft-cli --project p.fcproj inspect project
filmcraft-cli commands        # list every command
filmcraft-cli describe <id>   # parameters for one
```

A script is one command per line:

```
{"id":"clip.audioChannels","params":{"items":[1,2],"format":"mono"}}
{"id":"file.newSequence","params":{"name":"Radio cut v3","fps":23.976,"width":3840,"height":2160,"video":1,"audio":4,"trackType":"Mono"}}
{"id":"source.open","params":{"item":1}}
{"id":"markers.markIn","params":{"seconds":1079.88,"target":"source"}}
{"id":"markers.markOut","params":{"seconds":1085.54,"target":"source"}}
{"id":"source.insert","params":{}}
```

`transcript.set` takes `{item, transcript:{language, speakers:[{name}], words:[{text,start,end,speaker}]}}`. Times inside the project file are in ticks: 254016000000 per second.

Learned the hard way:
- **Audio channels.** A camera clip with several audio channels imports as one stream. Set every clip to mono with `clip.audioChannels` before cutting, and make the sequence with one mono track per channel. Otherwise only one channel reaches the timeline. Muting channels is the user's call in the app.
- **Reviewing the user's edit.** Never write into a project the user may have open; the app's next save overwrites it. Read their file, and save any changes as a new version. Bites they move to the end of the sequence after a gap are parked, not cut.
- **Create sequences empty.** `file.newSequence` with `fromItem` drops the whole clip onto the timeline.
- **Media paths.** The project file is JSON. Paths saved in the sandbox point at the sandbox: replace the sandbox prefix with the real path on the user's computer before saving to `4 Edits`.
- **Import in batches.** Large camera files import at roughly 1 GB per second, and a sandbox call may be time-limited (three minutes in some setups). Background jobs die when the call ends.
- **Codecs.** If the app shows "media unreadable", the build may not decode that camera's format. Ask whether the user has a build that does. The sandbox tool can still cut footage it cannot play, because cutting only needs timings.
- Match the sequence frame rate and frame size to the footage.

### Not proven yet

- Stage 10, and the steps in stage 9 for when a mix comes back. They have not been through a full film. Say so the first time, and note what the user changes.
- Speaker labels on on-the-fly clips are by reading, unverified.
- A paper edit in Open Filmmaker Toolkit as the review surface for stages 4 and 5.

### Standing rules

- Plain language. The user may not be a coder.
- Say when something is wrong or could be better. Do not wait to be asked.
- By default subjects get a name key on screen, so the cut needs no self-introduction.
- Finishing happens in FilmCraft unless the user's preferences or the project say otherwise.
