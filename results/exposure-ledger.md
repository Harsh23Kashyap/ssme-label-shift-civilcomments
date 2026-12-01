# Exposure ledger

Every look at data that could shape the sealed design, before the seal.

| Date | What was looked at | Splits | Used for |
|---|---|---|---|
| 2026-12-01 | Released output CSV, split 0, n_l 10, n_u 50 | authors' split 0 | Baseline target 1 |
| 2026-12-01 | Authors' code, accuracy MAE, no shift, n_l 20, n_u 1,000 | authors' splits 0 to 4 | Baseline target 2 |
| 2026-12-01 | Fresh implementation, no shift and unlabeled prevalence 0.30, accuracy MAE for SSME, labeled alone, BBSE control; learned prior | own splits 0 to 4 | Discriminating-power calculation, choice of 60 evaluation splits and 1.5-point margin |

Evaluation splits 100 to 159 have not been run. The runner refuses splits 0 to 4.
