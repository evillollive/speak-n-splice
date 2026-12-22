# Stage 9: Sound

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
