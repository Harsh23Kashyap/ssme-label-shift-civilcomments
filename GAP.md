# Gap

Source: arXiv 2501.11866v3 (reading at express depth, 12 of 30 pages read in full, 18 skimmed).

## Demonstrated

SSME fits a semi-supervised mixture over the joint distribution of class label and the scores of several classifiers, then estimates each classifier's metrics by drawing labels from the fitted posterior. On CivilComments toxicity detection (7 WILDS DistilBERT classifiers, positive rate 0.11), with 20 labeled and 1,000 unlabeled points over 50 splits, accuracy MAE is 2.34 points against 5.95 for labeled data alone. The result assumes the labeled and unlabeled points come from the same distribution.

## Reproducible here

Yes on CPU. The released output for split 0 (n_l 10, n_u 50) replays to 1e-16 on every SSME estimate; on 5 development splits at n_l 20, n_u 1,000 the authors' code gives SSME 2.58 against labeled alone 8.54 (5 of 5 splits in the reported order). See BASELINE_FIDELITY.md.

## Weakness

1. The same-distribution assumption. The Discussion names distribution shift between labeled and unlabeled data as future work. Under label shift (the unlabeled pool has a different positive rate), the fitted class-conditional score densities are in principle unchanged, but the learned prior and the soft labels are pulled by the labeled set and by the KDE's leave-in scoring.
2. Code defaults differ from the paper text: 20 EM epochs against 1,000, labeled weight 10 against lambda_U 1 (READ_COVERAGE.json open questions).
3. KDE cost grows with the number of classifiers and classes (stated in the paper).

## Prior work

Not searched at quick depth. In the reading, the paper itself lists distribution shift as an open direction and does not test it. Black-box shift estimation (estimating the target prevalence from a classifier's confusion rates) is a standard label-shift tool; I use it as the control and have not checked whether later work combines it with SSME.

## Outcomes

- Useful: under a prevalence shift from 0.11 to 0.30 in the unlabeled pool, SSME's accuracy MAE on the target population stays at least 1.5 points below the equally informed control, with the 95% interval excluding 0.
- Tie: the paired difference sits inside plus or minus 1.5 points.
- Failure: SSME's MAE is above the control's, which would say the mixture does not carry its same-distribution advantage over to label shift.
