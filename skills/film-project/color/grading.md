# Color grading in FilmCraft, with a review page

How to grade a locked cut in FilmCraft with Claude driving the app, and how the user reviews each pass on a web page with a note box per shot. Learned on a 70-shot documentary with five camera types, approved after five passes and a final whites check.

## What Claude needs

- The FilmCraft build the user edits in (for a custom build, the matching `filmcraft-cli` from the same checkout). Check the version of both first.
- A way to run commands on the user's Mac. The app's control channel listens only on the Mac's own loopback port, so a cloud sandbox cannot reach it. Use a session that runs on the Mac (Remote Control, or Claude Code there).
- The app's control channel on: launch the app with `--control 9876` and a fresh random token in `FILMCRAFT_CONTROL_TOKEN`. Pass the token to `filmcraft-cli` through the environment only. Never print it, log it or write it to a file.
- The user's go-ahead before any change, and the project closed in the app while Claude sets up. Never write into the `.fcproj` file while the app has it open; drive the open app through the control channel instead.

FilmCraft's color tools: Lumetri (basic, curves, color wheels, HSL secondary), masks, input and look LUTs (including built-in Canon Log 2 and DJI D-Log to Rec. 709 conversions), `lumetri.match`, and `scopes.read`, which returns the scopes as numbers Claude can check. It has no Canon RAW decode and no D-Log M transform (use DJI's LUT).

## Workflow

1. **Duplicate the cut.** Grade in a copy named `<film> COLOR`, never in the locked sequence. Back up the project file to `_Claude/Claude outputs` first.
2. **Inventory the cameras.** For every clip, read the file's metadata and list camera, codec and log profile. Wrong or missing log conversions were the biggest problem last time (DJI footage carrying a Canon LUT, some with no conversion at all). Fix those before grading anything.
3. **Strip old grades, keep the rest.** Reset Lumetri on every clip in the copy. Keep the input LUT (the camera conversion) unless the user says otherwise. Never touch motion, scale, position, crop, opacity or speed. Afterwards compare every clip with the original sequence and confirm only color settings changed.
4. **Pass 1: balance and match.** Neutralize whites fully, set exposure, match each camera to the reference camera. No creative look yet. Leave graphics, logos and stock alone.
5. **Back up before every pass**, named for the pass (`... before color pass 3.fcproj`). After each pass check that nothing but color changed and the original sequence is untouched.
6. **Export review stills.** For each clip, a 960-pixel-wide JPEG from the middle of the shot for before and for each pass (`review/before_017.jpg`, `review/pass2_017.jpg`), plus `review/manifest.json`. See "Review page" below.
7. **Publish the review page** and send the user the link. They mark each shot Looks good or Needs work and add notes. Read the notes with the artifact database tools (`db_list` on collection `notes<pass>`).
8. **Next pass on the open shots only.** Change only the shots marked Needs work, as the note says. Approved shots move to approved and show their final image only. Open shots go to the top.
9. **Final whites check.** When everything is approved, measure the whites on every shot with `scopes.read` and correct any that still read warm or cool, using temperature and tint only. Tag those shots on the page so the user can see what moved.

## Review page

`review-page.html` is the template. Copy it to `index.html` in a new artifact, add the stills and `review/manifest.json`, declare the artifact's `db` capability, and publish. For each new pass, upload the new stills and an updated manifest with `pass` raised by one. Notes for pass N are kept in collection `notes<N>` (one doc per shot, id `clip-017`, with `mark` "ok" or "fix", `note`, `clip`, `camera`, `file`, `updatedAt`), so earlier passes stay readable. The page shows each open shot's note from the pass before.

The manifest (see `manifest-example.json`):

| Field | Meaning |
|---|---|
| `title`, `intro` | Heading and one line of instructions |
| `pass` | Pass number; picks the notes collection |
| `tag_filter` | Optional. Adds a filter button for shots with a `tag` |
| `shots[]` | One entry per clip in the cut |
| `clip` | Shot number, used for ids and file names |
| `camera`, `file`, `track`, `tc_in`, `tc_out` | Shown on the card |
| `status` | `open` (gets buttons and a note box) or `approved` (final image only) |
| `grader_note` | What Claude changed on this pass, in plain words |
| `images[]` | `{src, label}` for each still, left to right. An approved shot shows the first |
| `tag` | Optional short label, such as "Whites touched up" |
| `no_still` | Optional text for a shot with no still (for example one hidden under a higher track) |

## Defaults, and the user's taste

Read the Color section of the user's `Film preferences.md` first. It wins over everything here. When the user's notes on a pass show a standing preference, add it there, not here.

- **Whites match cut to cut.** Viewers notice this most. Neutralize whites fully; a partial move (about 40% of the way) was not enough. Check each shot against the shots on either side.
- **One grade per source file.** Shots cut from the same clip share one grade, so they match. Change a single shot on its own only when the user singles it out, and then check it against the others from that clip.
- **Expect some cameras to need bigger moves.** Canon C500 shots needed larger white balance changes than the other cameras to reach neutral, and a few ran out of range. Judge by the scopes, not by how big the number looks, and say when a control has hit its limit.
- **Brighten without lifting the blacks.** Raise mids and highlights while holding the black point. Raising exposure alone and pulling blacks back was not a visible enough lift. If a dark shot starts to show noise, stop and say so.
- **Ask before changing the look of the main interview.** Show it graded and ungraded on the first pass.
- **Tinted highlights:** pull color out of bright whites that pick up a tint. Take cyan out of window light with an HSL key, not a global change.
- **Don't grade graphics, logos or stock.**
- `lumetri.match` matches the whole picture, not the whites, so it was not useful for this.
