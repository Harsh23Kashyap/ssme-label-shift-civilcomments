# SSME under label shift on CivilComments

[Study website](https://harsh23kashyap.github.io/ssme-label-shift-civilcomments/)

This study reproduces part of "Evaluating multiple models using labeled and unlabeled data" (Shanmugam, Sadhuka, Raghavan, Guttag, Berger, Pierson; arXiv 2501.11866v3) and tests one condition the paper leaves for future work: the labeled and unlabeled data have different positive rates.

## Question

SSME (semi-supervised model evaluation) fits a mixture over classifier scores on labeled and unlabeled points together. When the unlabeled pool's positive rate differs from the labeled set's, does SSME still estimate each classifier's accuracy on the shifted population better than a shift-aware control?

## Finding

Setup: CivilComments, 7 classifiers, 20 labeled points at positive rate 0.114, 1,000 unlabeled points at positive rate 0.30, 60 sealed evaluation splits (ids 100 to 159). Error is accuracy mean absolute error (MAE) in percentage points.

- SSME: MAE 3.75 points over 60 of 60 splits.
- Control, BBSE (black-box shift estimation on the same points): MAE 9.88 points. Labeled alone: 8.09 points.
- BBSE MAE minus SSME MAE: mean 6.13 points, sd 9.15, paired t 95% interval 3.77 to 8.49. The sealed target (at least 1.5 points, lower bound above 0) was met.
- SSME was lower on 53 of 60 splits, BBSE on 7 of 60.
- Limit next to the claim: BBSE did worse than labeled alone, so it is a weak control at 20 labels. See `FINDINGS.md` and `CLAIMS.md`.

## What was reproduced, extended and built

- Reproduced (released-output replay and actual local execution): the authors' code replayed their released split-0 output, and on no-shift development splits 0 to 4 gave SSME MAE 2.58 against 8.54 for labeled alone (the paper reports 2.34 over 50 splits). See `BASELINE_FIDELITY.md`.
- Extended and measured: a fresh SSME implementation in `src/` run under label shift, sealed in `PROTOCOL.md` and `results/freeze.json` before the evaluation splits ran.
- Checked: a separately written validator (19 of 19 checks, 7 of 7 planted corruptions rejected) and a clean rerun (2,640 values, 0 differences at 1e-9).
- Application: `website/` is a split bench. You pick a split, compare it with another, read each classifier's true accuracy against the SSME, BBSE and labeled-alone estimates, and export the selection as JSON that `website/tools/check_export.py` recomputes.

## How to run

```
cd environment
uv venv --python 3.13 .venv
uv pip install --python .venv/bin/python -r requirements.lock.txt
.venv/bin/python -m pytest -q ../tests
cd ..
environment/.venv/bin/python -B validate/validate_extension.py --out "$(mktemp -d)/validation.json"
```

The extension and the rerun read the authors' released classifier scores, which have no license and are not shipped here. Fetch them with `git clone https://github.com/divyashan/SSME private/third_party/SSME` and check out commit 6052ecb233998832c24e89df71f8f8a71fd45e4a, then run `environment/.venv/bin/python -B scripts/run_extension.py --out results/rerun-new` and compare with `validate/compare_rerun.py` (edit its RERUN path to the new folder).

Site:

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

`SITE_BASE` sets the base path (default `./`).

## Evidence labels

Results carry the labels `released-output replay`, `actual local execution`, `locally frozen`, `separately implemented local validation`, `clean rerun` and `locally QA checked`. The site is `awaiting deployment`.

## Limits

One dataset, one shift size (0.114 to 0.30), 20 labels, 1,000 unlabeled points, accuracy only, and 20 EM epochs (the code default) instead of the paper's 1,000. The scores are the released WILDS DistilBERT outputs, not regenerated from the CC0 data. A stronger shift-aware control might narrow the gap.

## Licenses and credits

Our code is MIT (`LICENSE`). Data and third-party terms are in `DATA_AND_LICENSES.md` and `THIRD_PARTY_NOTICES.md`. The method is from the paper above; the SSME repository has no license, so none of its code is included and the method was written again from the paper.

This is an independent study by Harsh Kashyap, written with AI assistance. It is not affiliated with or endorsed by the paper's authors or their institutions.
