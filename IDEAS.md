# Ideas

## Candidates

1. Label shift between labeled and unlabeled data: unlabeled positive rate 0.30 against 0.11 in the labeled set; compare SSME with a label-shift-aware labeled estimator. Tests the limitation the paper names. Chosen.
2. Epoch and weight sensitivity: the code's 20 epochs and labeled weight 10 against the paper's 1,000 epochs and lambda_U 1. Tells which setting produced the tables; cheaper, but it is a replication detail, not a new question.
3. Bandwidth leave-in bias: the KDE scores each point with its own kernel at a small shared bandwidth, which on synthetic data pulled the learned prior toward 0.5 (0.386 against 0.308 in one test case). A leave-one-out density could remove it. Deferred: one synthetic case, not yet seen on real scores.

## Novelty check

Not searched (quick depth). Closest paper met in the reading: the source paper, arXiv 2501.11866v3 (Shanmugam et al.), whose Discussion lists distribution shift between labeled and unlabeled data as future work and reports no shift experiment.

## Chosen hypothesis

Under label shift, SSME estimates each classifier's accuracy on the target (unlabeled) population with lower error than black-box shift estimation (BBSE) on the same 20 labeled and 1,000 unlabeled points.

Mechanism: SSME models P(scores | class) jointly across 7 correlated classifiers using all 1,020 points, and those class-conditional densities do not change under label shift; its learned prior is fitted mostly on the unlabeled points, so it moves toward the target prevalence. BBSE takes class-conditional rates from the 20 labeled points alone (about 2 positives), so its true-positive rate is coarse.

Mechanism check: the learned prior must sit closer to the pooled true positive rate than the labeled set's positive rate on at least 80% of splits. If SSME wins without this, the win is not explained by the stated mechanism.

Outcomes that can be told apart: SSME better (paired difference BBSE minus SSME at least 1.5 points with the 95% interval above 0), tie (interval inside plus or minus 1.5), SSME worse (interval below 0).
