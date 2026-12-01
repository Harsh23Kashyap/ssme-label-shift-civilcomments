# Data and licenses

| Item | Source | License | Used how |
|---|---|---|---|
| Our code (`src/`, `scripts/`, `tests/`, `validate/`, `website/`) | this project | MIT (`LICENSE`) | published |
| Paper, arXiv 2501.11866v3 | https://arxiv.org/abs/2501.11866 | arXiv distribution terms | read and cited; PDF kept private |
| CivilComments dataset | WILDS (https://github.com/p-lambda/wilds), loader `wilds/datasets/civilcomments_dataset.py` | stated CC0 in the loader ("distributed under CC0") | not downloaded; the run uses scores, not text |
| Classifier score files, 7 WILDS DistilBERT classifiers | SSME repository https://github.com/divyashan/SSME, commit 6052ecb, `inputs/CivilComments` | no license file | used locally from `private/` only; not redistributed |
| SSME reference code | same repository | no license file | used in `private/` for the baseline replay; the method in `src/` was written again from the paper |
| Derived results (`results/`) | produced by our code from the score files | our code is MIT; no license is claimed over values derived from the unlicensed scores | published as per-split, per-classifier accuracies and estimates; no raw scores |
| Python dependencies | PyPI, pinned in `environment/requirements.lock.txt` | each package's own license | installed, not shipped |
| Vite, TypeScript | npm | MIT | site build tools, not shipped in `website/dist/` |
| Unslop design review method | https://heydamir.design/unslop | CC BY 4.0 | method followed; credited in `THIRD_PARTY_NOTICES.md` |

No personal data is collected.
