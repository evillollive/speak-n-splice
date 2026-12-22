# Stringout calibration log

Copy this file to a folder of your own (one per client works well) and keep it there, outside the skill, so updates to the skill never overwrite it.

The skill appends to this log after every edit pass you make on one of its stringouts. A pattern becomes a rule only after it shows up on two different films, and the rule goes in your `Film preferences.md`.

## How to read an entry

- **Film and pass:** which film, and which round of your edits.
- **Scores:** recall (of the words you cut, how many the skill had already cut) and precision (of the words the skill cut, how many you kept cut), from `scripts/score_pass.py`.
- **Divergences:** each bite where you and the skill disagreed: the skill's call, your call, and the rule it implies or contradicts.
- **Candidate rules:** patterns seen once. A second film promotes them.

## Entries

<!-- Newest first. Example shape:

### YYYY-MM-DD: <film>, pass 1

| run | bites | shared | recall | precision | words cut |
|---|---|---|---|---|---|

Divergences:
- Bite 4 (00:12:03:10): skill kept the closing line; client cut it. Implies: end on the first clean statement.

Candidate rules:
- ...
-->
