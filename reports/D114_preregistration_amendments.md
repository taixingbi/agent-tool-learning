# D-114 preregistration amendments

## A1. Path error in the analysis script (2026-12-31, after collection, before any result was seen)

The first run of `d114_analyze.py` stopped with a `FileNotFoundError` in the serving check, its last step. The script had already redirected the input folder, so the check looked for the seed-42 rows in the wrong place. **Nothing was printed or saved,** so no result was known when the script was changed.

- **Fix:** the serving check runs before the redirect.
- **Speed:** six worker processes instead of three. Each job sets its own seed, so this cannot change a number.
- **Unchanged:** data, tests, thresholds, verdict rule and all statistics. The new hash is in `results/D114_freeze_A1.json`; the original freeze file is untouched.
