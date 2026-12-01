# Findings: SSME under label shift on CivilComments

Paper: Shanmugam, Sadhuka, Raghavan, Guttag, Berger, Pierson, "Evaluating multiple models using labeled and unlabeled data", arXiv 2501.11866v3. Method: SSME (semi-supervised model evaluation). All numbers below are accuracy mean absolute error (MAE) in percentage points, averaged over 7 CivilComments classifiers per split.

## Primary result

Setup: 20 labeled points at the source positive rate (0.114) and 1,000 unlabeled points at positive rate 0.30, over 60 sealed evaluation splits (ids 100 to 159). The target is each classifier's accuracy on a held-out half reweighted to positive rate 0.30.

- SSME accuracy MAE was 3.75 points, averaged over 60 of 60 splits.
- The control, BBSE (black-box shift estimation on the same 20 labeled and 1,000 unlabeled points), had MAE 9.88 points.
- The sealed primary statistic, BBSE MAE minus SSME MAE, had mean 6.13 points (sd 9.15, paired t 95% interval 3.77 to 8.49; bootstrap 95% interval 4.20 to 8.73). The sealed target was at least 1.5 points with the lower bound above 0. The target was met.
- SSME had the lower MAE on 53 of 60 splits and BBSE on 7 of 60 (sign test p = 7.7e-10), which agrees with the t interval.
- Labeled-alone accuracy, the secondary reference, had MAE 8.09 points. BBSE did worse than scoring the 20 labeled points.

Mechanism check (sealed, threshold 48 of 60): SSME's learned positive rate was closer to the pooled true rate than the labeled set's rate on 52 of 60 splits, so the check was met. Mean rates: learned 0.238, labeled 0.158, pooled truth 0.297. BBSE's prevalence estimate (mean 0.292) was closer to the truth than SSME's. So BBSE does not lose on prevalence. It loses because its TPR and FPR come from only 20 labels.

This is consistent with the paper. The paper's Discussion lists distribution shift between labeled and unlabeled data as future work and reports no shift experiment, so this is an added condition, not a re-test of a reported number.

## Checks on the result

- Separately implemented validator (validate/validate_extension.py, numpy and scipy only, no project code imported): 19 of 19 checks passed and 7 of 7 planted corruptions were rejected. It recomputed the primary statistic as 6.1286 with t interval 3.77 to 8.49.
- Clean rerun in a fresh process with the same locked environment: 2,640 values over 60 of 60 splits, 0 differences at tolerance 1e-9. The primary statistic was identical.
- Baseline before the extension: the authors' code replayed their released split-0 output (SSME estimates to 1e-16, one recorded discrepancy of 2.8e-5 in a calibration field). On no-shift development splits 0 to 4, SSME MAE was 2.58 against 8.54 for labeled alone, lower on 5 of 5 splits; the paper reports 2.34 over 50 splits. The fresh implementation gave 2.67 on its own 5 development splits.

## What failed or differed from plan

- The evaluation sd of the paired difference (9.15) was more than twice the development sd (4.10) used for the power calculation. The 60 splits still gave an interval whose lower bound (3.77) clears the 1.5-point target.
- SSME's learned prior undershoots the truth (0.238 against 0.297), so it moves toward the unlabeled rate but not all the way.
- On independent synthetic scores, the KDE posterior stayed near its initial draw. A unit test was changed to check only the direction of the prior. Real scores did not show this.
- The rerun took about 19 minutes against a 12-minute time box, and the analysis script was written after the seal (not sealed itself, but it follows the sealed plan and the validator recomputes it independently).

## Limits

- One dataset (CivilComments), one shift size (0.114 to 0.30), one labeled size (20), one unlabeled size (1,000), and accuracy only. ECE, AUC and AUPRC were not tested under shift.
- 20 EM epochs (the authors' code default), not the paper's 1,000.
- BBSE did worse than labeled alone, so it is a weak control at 20 labels. A stronger shift-aware estimator might narrow the gap.
- Scores are the released WILDS DistilBERT outputs from an unlicensed repository, used locally only. They were not regenerated from the CC0 data.

## Unrun

- Public regeneration of the CivilComments scores from the CC0 data and WILDS models.
- The baseline at the paper's full 50 splits and 1,000 epochs.
- Other shift sizes, labeled sizes, metrics and datasets.
