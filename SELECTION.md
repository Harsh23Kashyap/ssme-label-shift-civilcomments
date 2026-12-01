# Paper selection

Checked 2026-12-01. Speed-first rule (Harsh, 1 Dec): at most 2 candidates, take the first that passes the feasibility gate. No pre-screen file existed at tracker/eligibility/emma-pierson-uc-berkeley.json on 2026-12-01, so nothing was inherited. Candidates came from the arXiv author listing for "Emma Pierson" (49 entries returned). She named or offered no paper.

## Candidate 1: Domain constraints improve risk prediction when outcome data is missing

- Venue and year: ICLR 2024; arXiv 2312.03878v3
- Authors (from the arXiv source): Sidhika Balachandar (Cornell Tech), Nikhil Garg (Cornell Tech), Emma Pierson (Cornell Tech), last author
- Open access: https://arxiv.org/abs/2312.03878
- Code: https://github.com/sidhikabalachandar/domain_constraints, commit 747e2cf562bdd14128eb3e60cd3f25fe9772291a. No LICENSE file in the repository root.
- Data: synthetic data from the repository scripts for the synthetic experiments; the real-data case study uses UK Biobank, a credentialed dataset (excluded by the data rule).

### Feasibility gate
- Authorship: pass
- Access: pass (arXiv)
- Artifact: fail. No license, so the code could only be used in private/. Models are written in Stan (stan_models/*.stan), which needs a C++ compile step for every model, the compile-from-source toolchain the card says to avoid.
- Data: partial. Synthetic part is open; the real-data result needs UK Biobank access.
- Compute fit: not assessed further after the artifact fail.
- Result: fail. Not scored.

## Candidate 2: Evaluating multiple models using labeled and unlabeled data (chosen)

- Venue and year: NeurIPS 2025 (the source uses neurips_2025.sty); arXiv 2501.11866v3, 13 Oct 2025
- Authors (from the arXiv source): Divya Shanmugam (Cornell), Shuvom Sadhuka (MIT), Manish Raghavan (MIT), John Guttag (MIT), Bonnie Berger (MIT), Emma Pierson (UC Berkeley EECS). Pierson is last author and marked co-corresponding with Berger.
- Open access: https://arxiv.org/abs/2501.11866
- Code: https://github.com/divyashan/SSME, commit 6052ecb233998832c24e89df71f8f8a71fd45e4a (17 Oct 2025). No LICENSE file in the repository root. Kept in private/third_party/ only; any public code must be a fresh reimplementation of the mechanism.
- Data: CivilComments through WILDS. The WILDS loader (wilds/datasets/civilcomments_dataset.py) states "This dataset is in the public domain and is distributed under CC0." The repository ships precomputed scores from 7 WILDS DistilBERT classifiers in inputs/CivilComments (175 MB). Those score files sit in an unlicensed repo, so they also stay private; the public route is to regenerate scores from the CC0 data and the MIT-licensed WILDS release.
- The paper also uses MIMIC-IV (credentialed, excluded) and three other datasets; only CivilComments is in scope.

### Feasibility gate
- Authorship: pass
- Access: pass (arXiv source bundle and PDF)
- Artifact: pass for private use. Pure Python: numpy, pandas, scipy, scikit-learn (KernelDensity), composition_stats, tqdm; all pip installable. No compile step. No license, so public code is reimplemented.
- Data: pass. CC0 public data, released labels, no new participants.
- Compute fit: pass by inspection, not yet run. One run fits per-class KDEs on 1,020 points (20 labeled, 1,000 unlabeled) in 7 dimensions with EM; the paper reports 50 random splits. Expected well under 30 minutes on CPU; this is an estimate, unrun.
- Scale: the paper's main setting (n_labeled 20, n_unlabeled 1,000) is already laptop scale, so the effect is tested at the scale it is reported.
- Ethics check: CivilComments holds public online comments with toxicity and identity annotations. The reproduction uses classifier scores and labels only; it does not read or republish comment text, adds no participants, and uses no restricted data. MIMIC-IV results are out of scope.
- Result: pass.

### Substance scores
- Scientific value: 22 of 30. Label-efficient evaluation of several classifiers is a common practical problem; the paper reports a 5.1x error reduction over labeled data alone, averaged over tasks and metrics.
- Centrality: 18 of 25. Pierson is last and co-corresponding author; fits her "safe, fair, and trustworthy AI" direction, and the paper includes a subgroup-performance case study.
- Headroom: 14 of 20. The discussion names open directions: distribution shift between labeled and unlabeled data, and KDE scaling with many classifiers or classes.
- Scale invariance: 13 of 15. Main setting is 20 labeled plus 1,000 unlabeled points.
- Application and fit: 8 of 10. Small, CPU-only, pip code, public data.
- Total: 75 of 100.

## Winner

Chosen paper: "Evaluating multiple models using labeled and unlabeled data" (arXiv 2501.11866v3). It is the first of 2 candidates to pass the gate. Target result: CivilComments (toxicity detection) rows of Figure 2 and the appendix binary MAE tables (accuracy, ECE, AUC, AUPRC; PDF page 22 onward) at n_labeled 20 and n_unlabeled 1,000, where SSME's accuracy MAE is 2.34 against 5.95 for labeled data alone.
