# Feasibility

Checked 2026-12-01 on this laptop (macOS, Apple silicon, CPU only).

## Tools

- uv 0.11.31 (Homebrew). Python 3.13.14 from uv (authors used 3.13.9).
- Pinned to the authors' environment.yml versions: numpy 2.3.3, pandas 2.3.3, scipy 1.16.2, scikit-learn 1.7.2, statsmodels 0.14.5, composition-stats 2.0.0, tqdm 4.67.1; plus pytest 8.4.2.
- Lockfile: environment/requirements.lock.txt (with hashes), sha256 e09ce39c238190f5a41a0a6170fa94dd81cdf6452e90308ce401a06bdb040ddf.

## Install commands used

```
cd environment
uv pip compile requirements.in --python-version 3.13 -o requirements.lock.txt --generate-hashes
uv venv --python 3.13 .venv
uv pip install --python .venv/bin/python -r requirements.lock.txt
```

## Pinned inputs

- SSME code: https://github.com/divyashan/SSME at 6052ecb233998832c24e89df71f8f8a71fd45e4a, no license, private/third_party/SSME only.
- Released scores (7 classifiers used, 133,782 rows each, positive rate 0.114): private/third_party/SSME/inputs/CivilComments. Full sha256 of every preds.npy and labels.npy in results/baseline/input-hashes.txt (for example alg_ERM preds.npy d2a1f20a4c9db2d05c9a634d1bac5222b5352b64962f89a0de3bff6b3d982488). The CORAL seed1 and seed2 directories are present but not used.
- Released output used for the replay: sha256 29d31ac97c85826773eacce79a2d70fab4d9308f8f3ab0f04cda9796ffd12320.

## Preflight

- `pytest tests`: 7 passed (17 s).
- Authors' run_ssme.py on n_l 10, n_u 50: exit 0, 48 s wall including data load.
- Authors' code, 5 splits at n_l 20, n_u 1,000: exit 0; about 20 to 30 s per split for 20 EM epochs.
- Fresh implementation, 10 development splits: exit 0. Estimated 60 evaluation splits at about 30 s each: about 30 minutes, an estimate, unrun.

## Limits

The score files come from an unlicensed repository and stay in private/. Public regeneration from the CC0 CivilComments data and the MIT-licensed WILDS models (DistilBERT inference on 133,782 comments per model) is unrun.
