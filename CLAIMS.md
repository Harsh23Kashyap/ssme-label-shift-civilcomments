# Claims

Every sentence and number that may appear on the site or in the email. Evidence paths are relative to the package root; `#/` points into a JSON file.

## C1

With 20 labeled points at positive rate 0.114 and 1,000 unlabeled points at positive rate 0.30, SSME's accuracy MAE was 3.75 points over 60 of 60 evaluation splits.

- Label: clean rerun
- Evidence: `results/extension-analysis.json#/mae_mean/mae_ssme`, `results/extension-analysis.json#/n_splits`, `results/rerun.json`, `PROTOCOL.md`
- Display values: 20, 0.114, 1,000, 0.30, 3.75, 60

## C2

BBSE, the control, had accuracy MAE 9.88 points on the same splits, and labeled-alone accuracy had 8.09 points.

- Label: clean rerun
- Evidence: `results/extension-analysis.json#/mae_mean/mae_bbse`, `results/extension-analysis.json#/mae_mean/mae_labeled`, `results/rerun.json`
- Display values: 9.88, 8.09

## C3

BBSE MAE minus SSME MAE had mean 6.13 points (sd 9.15, paired t 95% interval 3.77 to 8.49), meeting the sealed target of at least 1.5 points with the lower bound above 0.

- Label: clean rerun
- Evidence: `results/extension-analysis.json#/primary/value`, `results/extension-analysis.json#/primary/sd`, `results/extension-analysis.json#/primary/t_ci95`, `results/extension-analysis.json#/primary/target_met`, `results/freeze.json`
- Display values: 6.13, 9.15, 95, 3.77, 8.49, 1.5, 0

## C4

The bootstrap 95% interval over splits was 4.20 to 8.73.

- Label: clean rerun
- Evidence: `results/extension-analysis.json#/primary/bootstrap_ci95`
- Display values: 95, 4.20, 8.73

## C5

SSME had the lower MAE on 53 of 60 splits and BBSE on 7 of 60 (sign test p = 7.7e-10).

- Label: clean rerun
- Evidence: `results/extension-analysis.json#/discordance`
- Display values: 53, 60, 7, 7.7e-10

## C6

SSME's learned positive rate was closer to the pooled true rate than the labeled rate on 52 of 60 splits, against a sealed threshold of 48.

- Label: clean rerun
- Evidence: `results/extension-analysis.json#/mechanism/splits_passing`, `results/extension-analysis.json#/mechanism/threshold`
- Display values: 52, 60, 48

## C7

Mean positive rates: SSME learned 0.238, labeled set 0.158, BBSE 0.292, pooled truth 0.297; BBSE loses on TPR and FPR from 20 labels, not on prevalence.

- Label: clean rerun
- Evidence: `results/extension-analysis.json#/mechanism/prior_learned_mean`, `results/extension-analysis.json#/mechanism/prior_labeled_mean`, `results/extension-analysis.json#/mechanism/prior_bbse_mean`, `results/extension-analysis.json#/mechanism/prior_pooled_true_mean`
- Display values: 0.238, 0.158, 0.292, 0.297, 20

## C8

A separately written validator passed 19 of 19 checks and rejected 7 of 7 planted corruptions.

- Label: separately implemented local validation
- Evidence: `results/extension-validation.json`, `validate/validate_extension.py`
- Display values: 19, 7

## C9

A clean rerun matched 2,640 values over 60 of 60 splits with 0 differences at tolerance 1e-9.

- Label: clean rerun
- Evidence: `results/rerun.json`, `validate/compare_rerun.py`
- Display values: 2,640, 60, 0, 1e-9

## C10

On no-shift development splits 0 to 4, the authors' code gave SSME accuracy MAE 2.58 against 8.54 for labeled alone, lower on 5 of 5 splits; the paper reports 2.34 over 50 splits.

- Label: actual local execution
- Evidence: `results/baseline/dev-slice.json`, `BASELINE_FIDELITY.md`, `SOURCES.md`
- Display values: 0, 4, 2.58, 8.54, 5, 2.34, 50

## C11

The evaluation sd of the paired difference (9.15) was more than twice the development sd (4.10) used for the power calculation.

- Label: clean rerun
- Evidence: `results/extension-analysis.json#/primary/sd`, `PROTOCOL.md`
- Display values: 9.15, 4.10

## C12

Tested on one dataset, one shift size, 20 labels and accuracy only, with 20 EM epochs rather than the paper's 1,000.

- Label: locally frozen
- Evidence: `PROTOCOL.md`, `results/freeze.json`
- Display values: 20, 1,000
