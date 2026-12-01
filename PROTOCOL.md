# Protocol: SSME under label shift on CivilComments

## Status at registration

UNRUN; locally frozen on 2026-12-01 by `prt seal` (results/freeze.json). Development slice used before the seal: own splits 0 to 4 (results/exposure-ledger.md). Evaluation splits 100 to 159 not run.

## Question

When the unlabeled pool has a different positive rate from the labeled set, does SSME still estimate each classifier's accuracy on the unlabeled population better than an equally informed label-shift estimator?

## Hypothesis

With 20 labeled points at the source positive rate (0.114) and 1,000 unlabeled points at positive rate 0.30, SSME's accuracy MAE on the target population is lower than BBSE's by at least 1.5 percentage points. Mechanism: class-conditional score densities are shared across label shift and SSME fits them on all 1,020 points; its learned prior is driven mostly by the unlabeled points.

## Data

CivilComments released WILDS DistilBERT scores for 7 classifiers (alg_CORAL, alg_ERM, alg_IRM, alg_ERM_seed1, alg_ERM_seed2, alg_IRM_seed1, alg_IRM_seed2), 133,782 rows, labels from the same release. Hashes in results/baseline/input-hashes.txt. Comment text is not read.

## Evaluation cohort

Rule fixed now: splits 100 to 159 (60 splits), seed 10,000 plus split index. Each split halves the rows at random into an estimation pool and an evaluation set; 20 labeled points drawn uniformly from the pool with at least one of each class; 1,000 unlabeled points drawn from the rest of the pool with exactly 300 positives. Ground truth is each classifier's accuracy on the evaluation half reweighted to positive rate 0.30 (0.30 times TPR plus 0.70 times TNR). Splits 0 to 4 were the development slice and the runner refuses them.

## Methods

SSME, fresh implementation in src/ssme_shift/core.py from the paper's Section 3: logit transform of the positive-class scores, two-component Gaussian KDE mixture with one shared bandwidth (smallest per-dimension Sheather-Jones bandwidth divided by 4), stochastic EM for 20 epochs, labeled weight 10, initial labels drawn from the mean score, learned prior. These match the authors' code defaults. The accuracy estimate on the target is the posterior-expected accuracy over the 1,000 unlabeled rows.

## Control

BBSE (black-box shift estimation) on the same data: TPR and FPR per classifier from the 20 labeled points, target positive rate solved per classifier from its positive-prediction rate on the 1,000 unlabeled points, median over the 7 classifiers, clipped to [0, 1]; accuracy = pi times TPR plus (1 minus pi) times (1 minus FPR). It uses the same labeled and unlabeled points and no oracle prevalence. Labeled-alone accuracy is reported as a secondary reference.

## Primary endpoint

Per split, accuracy MAE in percentage points averaged over the 7 classifiers, for SSME and for BBSE. Primary statistic: mean over 60 splits of the paired difference (BBSE MAE minus SSME MAE). Target: at least 1.5 points with the 95% interval lower bound above 0.

## Analysis plan

- Independent unit: the split. Classifiers within a split are averaged, not treated as independent.
- Interval: paired t interval over 60 splits, and a percentile bootstrap over splits (10,000 resamples, numpy default_rng seed 0) reported beside it; the t interval decides.
- Minimum detectable effect and sample size: on the development slice the paired difference had mean 3.88 and sd 4.10 over 5 splits. For 80% power at two-sided alpha 0.05 and an effect of 1.5 points, n = ((1.96 + 0.84) x 4.10 / 1.5)^2 = 58.6, rounded up to 60. With 60 splits the half-width of the 95% interval at sd 4.10 is about 1.06 points, which resolves the 1.5-point margin.
- Discordant-pair floor: report the number of splits where SSME has the lower MAE; the result is read as directional only if at least 10 of 60 splits are discordant in either direction or the sign test agrees with the t interval.
- Equivalence margin for a tie: plus or minus 1.5 points; tie if the 95% interval lies inside it.
- Inconclusive: the interval crosses 0 or a margin bound without lying inside the tie band.
- Mechanism check: the learned prior is closer to the pooled true positive rate than the labeled set's positive rate on at least 48 of 60 splits (80%). Reported with the primary result whatever its direction.
- Seeds: split seed 10,000 plus index; EM randomness uses the same generator after the split draw.

## Secondary measures

Labeled-alone accuracy MAE; SSME scored on the pooled 1,020 points (the paper's estimand) against target truth; learned prior and BBSE prevalence against the pooled and target positive rates; per-classifier absolute errors; seconds per split.

## Costs

CPU only, about 30 s per split from the development runs, so about 30 minutes for 60 splits (estimate). No downloads. Disk under 5 MB of outputs.

## Rerun tolerance

The code is deterministic given the seeds and the locked library versions. A clean rerun must reproduce every per-split MAE to 1e-9; the primary statistic must match to 1e-9.

## Failure handling

The runner checks the seal and refuses to overwrite results/extension/splits.json. A crash or timeout keeps the receipt and progress.jsonl; a fix goes in AMENDMENT-1.md and a new output directory, and the failed run stays on disk. A split where KDE fitting raises stops the run; the error stays in the receipt, and any rule for handling such a split is set in an amendment before the rerun.

## Validation scope

Validated before the seal: the authors' code replays their released output (BASELINE_FIDELITY.md); the fresh implementation matches the authors' code on no-shift development splits (mean accuracy MAE 2.67 against 2.58) and passes 7 unit tests (target accuracy formula, closed-form draw average, prior moving toward the unlabeled rate, split sizes, runner refusals). Not validated: a separately written validator recomputing the evaluation results, the paper's 1,000-epoch setting, other metrics (ECE, AUC, AUPRC), other shift sizes, other datasets.

## Unrun

- The extension: `cd <workspace>/toolkit && python3 -m prt heavy -- /usr/bin/env -i PATH=/usr/bin:/bin HOME=/tmp ./environment/.venv/bin/python ./scripts/launch_extension.py ./environment/.venv/bin/python`
- Analysis of results/extension/splits.json (script not yet written; must follow the plan above).
- Public regeneration of the CivilComments scores from the CC0 data and WILDS models.
- Baseline at the paper's full 50 splits and 1,000 epochs.
