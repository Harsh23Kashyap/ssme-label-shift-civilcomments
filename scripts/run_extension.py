"""Sealed runner for the label-shift extension. Refuses to start if the seal is broken or the output exists."""
import argparse
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.abspath(os.path.join(PKG, "..", "..", "toolkit")))

from prt import integrity  # noqa: E402
from ssme_shift.core import load_scores, run_split  # noqa: E402

SCORE_DIR = os.path.join(PKG, "private", "third_party", "SSME", "inputs", "CivilComments")
DEV_SPLITS = range(0, 5)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--first-split", type=int, default=100)
    ap.add_argument("--n-splits", type=int, default=60)
    ap.add_argument("--n-labeled", type=int, default=20)
    ap.add_argument("--n-unlabeled", type=int, default=1000)
    ap.add_argument("--target-prev", type=float, default=0.30)
    ap.add_argument("--out", default=os.path.join(PKG, "results", "extension"))
    ap.add_argument("--score-dir", default=SCORE_DIR)
    ap.add_argument("--skip-seal-check", action="store_true", help="tests only")
    a = ap.parse_args(argv)

    if not a.skip_seal_check:
        broken = integrity.check_seal(PKG)
        if broken:
            sys.exit("seal broken: " + "; ".join(broken))
    splits = list(range(a.first_split, a.first_split + a.n_splits))
    if any(s in DEV_SPLITS for s in splits):
        sys.exit("evaluation splits overlap the development slice")

    out_json = os.path.join(a.out, "splits.json")
    if os.path.exists(out_json):
        sys.exit(f"refusing to overwrite {out_json}")
    scores, labels = load_scores(a.score_dir)
    progress = os.path.join(a.out, "progress.jsonl")
    rows = []
    for s in splits:
        t0 = time.time()
        row = run_split(scores, labels, s, a.n_labeled, a.n_unlabeled, a.target_prev)
        row["seconds"] = round(time.time() - t0, 2)
        rows.append(row)
        os.makedirs(a.out, exist_ok=True)
        integrity.append_progress(progress, {"split": s, "mae_ssme": row["mae_ssme"],
                                             "mae_bbse": row["mae_bbse"], "seconds": row["seconds"]})
    with integrity.open_new(out_json) as f:
        json.dump({"config": vars(a), "splits": rows}, f, indent=1)
    return rows


if __name__ == "__main__":
    main()
