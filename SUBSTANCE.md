# Substance

## What an expert learns

When only 20 labels exist and the unlabeled pool's positive rate moves from 0.114 to 0.30, SSME's mixture fit on all 1,020 points still estimates target accuracy with 3.75 points of error against 9.88 for BBSE on the same points, over 60 of 60 sealed splits, and the gain comes from SSME's class-conditional fit rather than its prevalence estimate, which BBSE gets closer (0.292 against SSME's 0.238, truth 0.297).

## Strongest objection

The control is weak at this label budget: BBSE (9.88) did worse than scoring the 20 labeled points (8.09), because its TPR and FPR come from about 3 labeled positives per split (mean labeled positive rate 0.158 of 20 points). A fairer shift-aware control, such as BBSE with the confusion rates smoothed or taken from SSME's own posterior, might narrow the 6.13-point gap; that is untested. The test also covers one dataset, one shift size, accuracy only, and 20 EM epochs instead of the paper's 1,000.

## Auditor verdict

Accept. All 12 claims in claims.json trace to values in results/extension-analysis.json, results/rerun.json, results/extension-validation.json or results/baseline/dev-slice.json, and the headline numbers match those files to the shown precision (3.75, 9.88, 8.09, 6.13, interval 3.77 to 8.49, 53 of 60, 52 of 60 against 48). The result is narrow (one dataset, one shift size, accuracy only, a weak control at 20 labels) and the page and email say so. Not parked as thin: it answers a question the paper lists as future work, with a sealed protocol, an independent validator and a clean rerun.
