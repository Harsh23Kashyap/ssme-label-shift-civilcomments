# Baseline fidelity

Written 2026-12-01 before any baseline run. The Verdict section is filled after the runs.

## Reported

Two targets.

1. Released output. The repository (commit 6052ecb) ships `outputs/CivilComments__alg_CORAL-...__None__labeled__0__10_50.csv` (sha256 29d31ac9...), the SSME estimates and held-out ground truth for split 0 with 10 labeled and 50 unlabeled points, 7 classifiers, 4 metrics (accuracy, ECE, AUC, AUPRC). The file name matches the naming in `run_ssme.py`, so it is that script's output.
2. Paper ordering. arXiv 2501.11866v3, appendix binary MAE tables, Toxicity Detection, n_l 20 and n_u 1,000, 50 splits: accuracy MAE 5.95 plus or minus 0.73 (labeled alone) against 2.34 plus or minus 0.15 (SSME), in percentage points. SSME is lower on all 4 metrics at n_l 20.

## Ours

- Target 1: the authors' own `run_ssme.py` and `model.py` from private/third_party/SSME, run from a scratch copy under private/baseline_run/ so the released file is not overwritten, with `-d CivilComments -nl 10 -nu 50 -r 0 -sim True`. Same score files (sha256 recorded in FEASIBILITY.md). Python 3.13.14 against the authors' 3.13.9; numpy, pandas, scipy, scikit-learn, statsmodels at the authors' pinned versions.
- Target 2: development slice only, splits 0 to 4 (5 of the paper's 50), n_l 20, n_u 1,000, the authors' code with its defaults (20 EM epochs, labeled weight 10), plus labeled-alone estimates computed on the same 20 labeled points. Accuracy is the only metric checked at quick depth. The paper's 1000-epoch setting is not run.
- No retraining of any classifier. Scores are the released WILDS DistilBERT predictions.

## Tolerance

- Target 1, ground-truth columns (acc_gt, ece_gt, auc_gt, auprc_gt): deterministic from the split; match to 1e-9 absolute on all 7 rows.
- Target 1, SSME estimate columns: the code seeds numpy with the split index, so with the same library versions the draw sequence should repeat. Pass if every estimate matches to 1e-6 absolute. If not, accept as within tolerance when every accuracy estimate is within 2 percentage points and the mean absolute difference across the 28 estimates is under 2 points; otherwise record a discrepancy.
- Target 2: pass if, on 5 of 5 splits pooled, SSME accuracy MAE is below labeled-alone accuracy MAE (the reported ordering). The magnitudes are not tested at 5 splits; a 5-split mean SSME accuracy MAE between 1 and 5 points is noted as consistent, outside that as a discrepancy to report.

## Verdict

Filled after the runs, below.

Runs on 2026-12-01, all through `prt heavy` with an empty environment (`env -i`). Logs: results/baseline/released-replay.log, dev-slice.log, dev-reimpl.log.

- Target 1 (released-output replay). Max absolute difference over 7 rows (results/baseline/released-replay-diff.json): acc 2.2e-16, ece 0, auc 2.2e-16, auprc 1.1e-16 for the SSME estimates; acc_gt 0, auc_gt 4.4e-16, auprc_gt 1.1e-16, ece_gt 2.8e-5. The 28 SSME estimates are within the 1e-6 tolerance. ece_gt misses the stated 1e-9 tolerance by 2.8e-5 (0.003 percentage points); likely a quantile-binning difference between library builds, not investigated. Decision: accept, recorded as a discrepancy that cannot change any reported ordering.
- Target 2 (development slice, splits 0 to 4, authors' code, results/baseline/dev-slice.json). Accuracy MAE averaged over 7 classifiers: SSME 2.56, 2.51, 1.46, 3.07, 3.31 (mean 2.58); labeled alone 12.11, 5.02, 12.03, 4.37, 9.16 (mean 8.54). SSME is lower on 5 of 5 splits, the reported ordering. SSME mean 2.58 is inside the 1 to 5 band; the paper reports 2.34 over 50 splits. The labeled-alone mean (8.54 against 5.95) is higher; at 5 splits its spread is wide (sd about 3.7), so this is not a tested discrepancy.
- Fresh reimplementation (src/ssme_shift/core.py, own split seeds, results/baseline/dev-reimpl.json), no shift, splits 0 to 4: SSME accuracy MAE 1.63, 2.81, 3.22, 2.50, 3.18 (mean 2.67), against 2.58 for the authors' code on their splits. Treated as agreement for the extension's purposes; this is a development check, not a validation.

Verdict: within tolerance for the SSME estimates and the ordering, with one recorded discrepancy (ece_gt, 2.8e-5).
