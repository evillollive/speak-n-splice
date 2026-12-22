# Stage 7: Rough cut, client notes and picture lock

Read `stages/filmcraft.md` too before touching a project file.

The user cuts in FilmCraft from the assembly. Claude reviews each version they save and turns client notes into alternate versions.

**Reviewing a version.** Read the saved project (never the open one; say which save date you read). Compare it with the previous version bite by bite: bites added, cut, moved, brought back from Parked, lines pulled fresh from the transcript, trims. List the b-roll, music, stock and graphics added, and how much of the b-roll came from Claude's selects. Pull one frame from every b-roll shot, make a contact sheet, and check it against the subject's guardrails and anything that needs clearance (branding, artwork, stock licences). Log the pass in the edit log.

**Meaning check, on every version.** Trims and splices can change what a line says even when every word is verbatim. For each bite that was trimmed or joined since the last version, whoever did it, read the subject's full answer in the transcript next to the line as cut, and ask:
- Did the cut drop the setup that says who or what the line is about ("in this field", "for me", "sometimes")?
- Does a join turn two thoughts into one claim the subject never made?
- Does it now sound harsher, more certain or more sweeping than the full answer?
- Would the subject be comfortable hearing it played to people they work with?

Flag every yes with the timecode, the full answer, the line as cut, and a fix in the subject's own words with its length. This is a note, not a veto: the user decides.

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

**Short cuts.** Once the main edit is locked, build short versions straight in FilmCraft, not as scripts: the user would rather watch them. Make three, differing mostly in how they open (an idea in the subject's words, the strongest line as a cold open, the subject or product in action first). Use only bites and b-roll from the main edit, moved as whole sections the same way as alternate versions, and add little or nothing new. Keep the client's must-have lines in all three. Aim for the stated length (about 90 seconds for social), end on the end card, leave music out and say so. Name them `<film> short 1 (what opens it)`. A script first is only for before a main edit exists, or when the user asks for one. Shorts built before the lock go stale: rebuild them from the locked cut rather than patching them.

**Picture lock.** Lock before color or sound starts. After it, even a small change means re-timing both. Before asking the user to lock, check:
1. The client has approved the cut.
2. The subject has seen it, if they were promised a look or the film speaks for them. Send it to them before sound goes out, not after.
3. The meaning check has been run on the version being locked, and its flags are answered.
4. Music edits land where they should after any reorder, and no line ends mid-thought.
5. Clearances are listed with who owes what (artwork, stock, logos, music licences, releases). They take longest, so start them early. An open one doesn't stop the lock unless losing the shot would change the cut.

Then name the locked sequence and its exact length in `STATUS.md`. If something must change after lock, make it in a copy, and write a change list for color and sound: old and new timecodes, the words that changed, and how far everything after it moved.

Gate: the user says it is locked.
