# scripts

- `run_extension.py`: runs the 60 evaluation splits (ids 100 to 159) under label shift and writes `splits.json` and `progress.jsonl` to `--out`. Reads the authors' scores from `--score-dir` (default `private/third_party/SSME/inputs/CivilComments`).
- `launch_extension.py`: wraps the run with a receipt (`receipt.json.gz`).
- `analyze_extension.py`: computes the primary statistic, intervals, discordance and mechanism check into `results/extension-analysis.json`. Written after the seal, before any evaluation result was read.
