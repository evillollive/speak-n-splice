# Downloads

One ready-to-upload ZIP per skill. In Claude, go to Customize > Skills and upload the one you want.

These are built from the `skills/` folder by `tools/build_zips.py`. After changing a skill, run it and commit the `downloads/` folder with your change:

```
python3 tools/build_zips.py
```

A GitHub check fails any pull request whose ZIPs don't match the skill folders, so an out-of-date download can't reach `main`.
