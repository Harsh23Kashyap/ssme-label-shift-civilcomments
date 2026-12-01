# validate

- `validate_extension.py`: independent check of the extension output. Imports numpy and scipy only, never `ssme_shift` or `scripts/`. Recomputes every per-split MAE, the primary statistic, intervals, discordance, sign test and mechanism count, then confirms that 7 planted corruptions are rejected. Expected: `passed True: 19 of 19 checks, 7 of 7 corruptions rejected`.
- `compare_rerun.py`: compares `results/rerun-extension/` with `results/extension/` at 1e-9 and writes `results/rerun.json` (refuses to overwrite it).
