# Working with FilmCraft project files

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
