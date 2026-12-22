# Stage 10: Captions, export and delivery

Goal: finished files that meet the spec, checked before anyone outside sees them.

1. **Confirm the specs** for every version: format, frame size, frame rate, loudness, captions, file names.
2. **Captions.** Build an SRT for each version from the corrected word timings and the locked sequence, not from a fresh transcription. Words are verbatim to the final audio. Keep to two lines, break at natural pauses, and check every name. Offer burned-in captions for social versions. If the film is about accessibility or the client requires it, raise audio description or a text version early.
3. **Export** from the graded sequence with the final mix. The user exports in the app unless they ask Claude to drive it.
4. **Check each file:** `ffprobe` for size, frame rate, length and channels; the first and last frames; no black or missing frames; loudness; captions in sync at the start, middle and end. Tell the user to watch it once all the way through, because these checks don't replace that.
5. **Clearances:** list anything still open. Say plainly if the film isn't clear to publish.
6. **Close out.** Put the final files where the user wants them, update `STATUS.md` with what was delivered, and finish the edit log and calibration log.

Nothing goes to the client, the subject or a public page without the user's go-ahead.

Gate: the user approves the finished files.
