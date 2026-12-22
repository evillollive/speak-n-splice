# Stage 6: Assemble

Goal: a FilmCraft sequence that matches the locked script, saved as a project the user opens.

1. From the locked script's bite data, find each kept run of words in the clip's word timings. That gives one in and out per unbroken run, so a bite with internal cuts becomes several pieces.
2. Handles: half a second before the first word and after the last word of each bite. At an internal join, at most two frames, and never past the midpoint to the neighbouring word.
3. Build the sequence with the command-line tool (see `stages/filmcraft.md`), one piece at a time in script order. Do not add bite markers: they don't move with the user's edits and are not useful to a human.
4. Check: piece count matches, and total length is the script length plus handles.
5. Save to `4 Edits` with a version number, and move the project it replaces into `4 Edits/_OLD`. Tell the user the length, the piece count, and anything to listen for.

Gate: the user watches it.
