"""Primary analysis of results/extension/splits.json, following PROTOCOL.md Analysis plan.

Written after the seal and before reading any evaluation result. Writes results/extension-analysis.json once.
Usage: python analyze_extension.py [splits.json] [out.json]
"""
import json
import os
import sys

import numpy as np
from scipy import stats

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.abspath(os.path.join(PKG, "..", "..", "toolkit")))
from prt import integrity  # noqa: E402

TARGET = 1.5
MARGIN = 1.5


def analyze(rows):
    d = np.array([r["mae_bbse"] - r["mae_ssme"] for r in rows])
    n = len(d)
    mean, sd = float(d.mean()), float(d.std(ddof=1))
    half = float(stats.t.ppf(0.975, n - 1) * sd / np.sqrt(n))
    lo, hi = mean - half, mean + half
    rng = np.random.default_rng(0)
    boot = d[rng.integers(0, n, size=(10_000, n))].mean(axis=1)
    b_lo, b_hi = (float(x) for x in np.percentile(boot, [2.5, 97.5]))
    ssme_wins = int((d > 0).sum())
    bbse_wins = int((d < 0).sum())
    sign_p = float(stats.binomtest(ssme_wins, ssme_wins + bbse_wins, 0.5).pvalue) if ssme_wins + bbse_wins else 1.0
    t_dir = 1 if lo > 0 else (-1 if hi < 0 else 0)
    sign_dir = (1 if ssme_wins > bbse_wins else -1) if sign_p < 0.05 else 0
    target_met = mean >= TARGET and lo > 0
    if -MARGIN < lo and hi < MARGIN:
        reading = "tie"
    elif target_met:
        reading = "target met"
    elif lo > 0:
        reading = "SSME better, below the 1.5-point target"
    elif hi < 0:
        reading = "BBSE better"
    else:
        reading = "inconclusive"
    mech = [abs(r["prior_learned"] - r["prior_pooled_true"]) < abs(r["prior_labeled"] - r["prior_pooled_true"])
            for r in rows]
    return {
        "n_splits": n,
        "primary": {
            "statistic": "mean over splits of (BBSE MAE minus SSME MAE), accuracy, percentage points",
            "value": mean, "sd": sd, "t_ci95": [lo, hi], "bootstrap_ci95": [b_lo, b_hi],
            "target": TARGET, "target_met": bool(target_met), "reading": reading,
        },
        "mae_mean": {k: float(np.mean([r[k] for r in rows])) for k in ("mae_ssme", "mae_bbse", "mae_labeled")},
        "discordance": {
            "splits_ssme_lower": ssme_wins, "splits_bbse_lower": bbse_wins, "ties": n - ssme_wins - bbse_wins,
            "sign_test_p": sign_p, "sign_test_agrees_with_t": bool(sign_dir == t_dir),
            "floor_rule": "directional if min(splits_ssme_lower, splits_bbse_lower) >= 10 or the sign test agrees with the t interval",
            "directional": bool(min(ssme_wins, bbse_wins) >= 10 or sign_dir == t_dir),
        },
        "mechanism": {
            "rule": "learned prior closer to the pooled true positive rate than the labeled positive rate, on at least 48 splits",
            "splits_passing": int(sum(mech)), "threshold": int(np.ceil(0.8 * n)), "met": bool(sum(mech) >= np.ceil(0.8 * n)),
            "prior_learned_mean": float(np.mean([r["prior_learned"] for r in rows])),
            "prior_bbse_mean": float(np.nanmean([r["prior_bbse"] for r in rows])),
            "prior_labeled_mean": float(np.mean([r["prior_labeled"] for r in rows])),
            "prior_pooled_true_mean": float(np.mean([r["prior_pooled_true"] for r in rows])),
        },
        "seconds_per_split_mean": float(np.mean([r["seconds"] for r in rows])),
    }


def main(argv):
    src = argv[1] if len(argv) > 1 else os.path.join(PKG, "results", "extension", "splits.json")
    out = argv[2] if len(argv) > 2 else os.path.join(PKG, "results", "extension-analysis.json")
    with open(src) as f:
        rows = json.load(f)["splits"]
    res = {"input": os.path.relpath(src, PKG), "input_sha256": integrity.sha256_file(src), **analyze(rows)}
    with integrity.open_new(out) as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res["primary"]), json.dumps(res["discordance"]), json.dumps(res["mechanism"]), sep="\n")


if __name__ == "__main__":
    main(sys.argv)
