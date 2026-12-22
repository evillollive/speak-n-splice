# Sample jobs

Three small jobs per skill, each with pass or fail checks. They show whether a skill still makes Claude behave the way it should, which the tests in `tests/` can't. Every name, place and quote in them is invented.

```
python3 tools/run_evals.py                          all twelve
python3 tools/run_evals.py --skill shoot-prep       one skill
python3 tools/run_evals.py --case meaning-check     one job
```

It needs [Claude Code](https://claude.com/claude-code), signed in, plus ffmpeg and python-docx. It uses your Claude plan and takes a few minutes, so GitHub does not run it. Run the jobs for a skill after you change how it behaves.

Each job gets an empty folder with the four skills and its sample files. `commands` in `cases.json` are shell checks. `checks` are read by a second Claude, which sees the reply and the files and marks each one pass or fail. Every job also fails if Claude changed a skill's own files. Results vary a little from run to run: read the reason for a failure before you change a skill.
