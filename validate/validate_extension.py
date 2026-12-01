"""Independent validator for the label-shift extension.

Reads only raw outputs (results/extension/splits.json, progress.jsonl) and the rules in
PROTOCOL.md. Does not import ssme_shift or anything under scripts/.

Usage: python validate_extension.py [--out results/extension-validation.json]
"""
import argparse
import copy
import hashlib
import json
import math
import os
import sys

import numpy as np
from scipy import stats

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPLITS = os.path.join(PKG, "results", "extension", "splits.json")
PROGRESS = os.path.join(PKG, "results", "extension", "progress.jsonl")
ANALYSIS = os.path.join(PKG, "results", "extension-analysis.json")

# Rules copied from PROTOCOL.md.
FIRST_SPLIT, N_SPLITS = 100, 60
DEV_SPLITS = set(range(0, 5))
N_CLF, N_L, N_U, N_U_POS = 7, 20, 1000, 300
TARGET, MECH_THRESHOLD = 1.5, 48
TOL = 1e-9


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def mae(est, truth):
    return float(np.mean(np.abs(np.asarray(est) - np.asarray(truth))) * 100)


def recompute(rows):
    """Recompute primary endpoint, interval, bootstrap, discordance and mechanism from per-classifier values."""
    m_ssme = np.array([mae(r["ssme"], r["truth"]) for r in rows])
    m_bbse = np.array([mae(r["bbse"], r["truth"]) for r in rows])
    m_lab = np.array([mae(r["labeled"], r["truth"]) for r in rows])
    d = m_bbse - m_ssme
    n = len(d)
    mean, sd = float(d.mean()), float(d.std(ddof=1))
    half = stats.t.ppf(0.975, n - 1) * sd / math.sqrt(n)
    rng = np.random.default_rng(0)
    boot = d[rng.integers(0, n, size=(10000, n))].mean(axis=1)
    ssme_lower = int((d > 0).sum())
    bbse_lower = int((d < 0).sum())
    sign_p = float(stats.binomtest(ssme_lower, ssme_lower + bbse_lower, 0.5).pvalue)
    mech = sum(abs(r["prior_learned"] - r["prior_pooled_true"]) < abs(r["prior_labeled"] - r["prior_pooled_true"])
               for r in rows)
    return {
        "per_split": {"mae_ssme": m_ssme, "mae_bbse": m_bbse, "mae_labeled": m_lab},
        "primary_endpoint": mean, "sd": sd, "t_ci95": [mean - half, mean + half],
        "bootstrap_ci95": [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))],
        "mae_mean": {"mae_ssme": float(m_ssme.mean()), "mae_bbse": float(m_bbse.mean()),
                     "mae_labeled": float(m_lab.mean())},
        "splits_ssme_lower": ssme_lower, "splits_bbse_lower": bbse_lower, "sign_test_p": sign_p,
        "mechanism_splits_passing": int(mech), "n_splits": n,
    }


def check(data, progress, analysis, splits_sha):
    """Return a list of (name, ok, detail). Pure function of the inputs so corruptions can be tested."""
    out = []
    rows = data["splits"]
    ids = [r["split"] for r in rows]

    def add(name, ok, detail=""):
        out.append({"name": name, "ok": bool(ok), "detail": detail})

    add("split ids are 100 to 159 in order", ids == list(range(FIRST_SPLIT, FIRST_SPLIT + N_SPLITS)), f"{len(ids)} ids")
    add("no development split used", not (set(ids) & DEV_SPLITS))
    cfg = data["config"]
    add("config matches protocol", (cfg["first_split"], cfg["n_splits"], cfg["n_labeled"], cfg["n_unlabeled"],
                                    cfg["target_prev"], cfg["skip_seal_check"]) == (FIRST_SPLIT, N_SPLITS, N_L, N_U, 0.3, False))
    lens = all(len(r[k]) == N_CLF for r in rows for k in ("truth", "ssme", "ssme_pooled", "labeled", "bbse"))
    add("7 classifiers per method per split", lens)
    rng_ok = all(0 <= v <= 1 for r in rows for k in ("truth", "ssme", "labeled", "bbse") for v in r[k])
    add("accuracies in [0, 1]", rng_ok)
    lab_grid = all(abs(v * N_L - round(v * N_L)) < 1e-9 for r in rows for v in r["labeled"])
    add("labeled-alone accuracies are multiples of 1/20", lab_grid)

    # Membership identity: pooled positives = labeled positives + 300 unlabeled positives.
    bad = []
    for r in rows:
        k_lab = r["prior_labeled"] * N_L
        k_pool = r["prior_pooled_true"] * (N_L + N_U)
        if abs(k_lab - round(k_lab)) > 1e-6 or not 1 <= round(k_lab) <= N_L - 1 or abs(k_pool - (round(k_lab) + N_U_POS)) > 1e-6:
            bad.append(r["split"])
    add("labeled set has both classes and unlabeled pool has exactly 300 positives", not bad, f"failing splits {bad}")

    rec = recompute(rows)
    stored_bad = [r["split"] for r, a, b, c in zip(rows, rec["per_split"]["mae_ssme"], rec["per_split"]["mae_bbse"],
                                                   rec["per_split"]["mae_labeled"])
                  if abs(r["mae_ssme"] - a) > TOL or abs(r["mae_bbse"] - b) > TOL or abs(r["mae_labeled"] - c) > TOL]
    add("stored per-split MAEs equal MAE recomputed from per-classifier values", not stored_bad, f"failing splits {stored_bad}")

    prog_bad = [] if len(progress) == len(rows) else ["count"]
    for p, r in zip(progress, rows):
        if p["split"] != r["split"] or abs(p["mae_ssme"] - r["mae_ssme"]) > TOL or abs(p["mae_bbse"] - r["mae_bbse"]) > TOL:
            prog_bad.append(p["split"])
    add("progress.jsonl agrees with splits.json", not prog_bad, f"{len(progress)} lines; failing {prog_bad}")

    add("analysis input hash equals splits.json hash", analysis["input_sha256"] == splits_sha, splits_sha)
    a = analysis
    add("primary endpoint matches analysis", abs(a["primary"]["value"] - rec["primary_endpoint"]) < TOL,
        f"recomputed {rec['primary_endpoint']:.12f}")
    add("t interval matches analysis", all(abs(x - y) < TOL for x, y in zip(a["primary"]["t_ci95"], rec["t_ci95"])))
    add("bootstrap interval matches analysis", all(abs(x - y) < 1e-6 for x, y in zip(a["primary"]["bootstrap_ci95"], rec["bootstrap_ci95"])))
    add("mean MAEs match analysis", all(abs(a["mae_mean"][k] - rec["mae_mean"][k]) < TOL for k in rec["mae_mean"]))
    add("discordance counts match analysis", (a["discordance"]["splits_ssme_lower"], a["discordance"]["splits_bbse_lower"])
        == (rec["splits_ssme_lower"], rec["splits_bbse_lower"]), f"{rec['splits_ssme_lower']} vs {rec['splits_bbse_lower']} of {rec['n_splits']}")
    add("sign test p matches analysis", math.isclose(a["discordance"]["sign_test_p"], rec["sign_test_p"], rel_tol=1e-6))
    add("mechanism count matches analysis", a["mechanism"]["splits_passing"] == rec["mechanism_splits_passing"],
        f"{rec['mechanism_splits_passing']} of {rec['n_splits']}")
    met = rec["primary_endpoint"] >= TARGET and rec["t_ci95"][0] > 0
    add("target verdict matches analysis", a["primary"]["target_met"] == met)
    add("mechanism verdict matches analysis", a["mechanism"]["met"] == (rec["mechanism_splits_passing"] >= MECH_THRESHOLD))
    return out, rec


def corruptions(data, progress, analysis, splits_sha):
    """Planted corruptions; each must make at least one check fail."""
    tests = []

    def run(name, mutate):
        d = copy.deepcopy(data)
        mutate(d)
        sha = hashlib.sha256(json.dumps(d).encode()).hexdigest()
        res, _ = check(d, progress, analysis, sha if d != data else splits_sha)
        failed = [c["name"] for c in res if not c["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed})

    run("reorder two splits", lambda d: d["splits"].__setitem__(slice(0, 2), d["splits"][1::-1][:2]))

    def score_change(d):
        d["splits"][5]["ssme"][2] += 0.01
    run("change one SSME estimate by 0.01", score_change)

    def membership(d):
        d["splits"][10]["prior_pooled_true"] = (d["splits"][10]["prior_labeled"] * N_L + N_U_POS + 1) / (N_L + N_U)
    run("membership change: one extra unlabeled positive", membership)

    def swap_split(d):
        d["splits"][59]["split"] = 3
    run("membership change: replace split 159 with dev split 3", swap_split)

    def label_flip(d):
        r = d["splits"][20]
        r["labeled"][0] = min(1.0, r["labeled"][0] + 1 / N_L)
    run("label flip in labeled set (one labeled accuracy moves by 1/20)", label_flip)

    def truth_flip(d):
        d["splits"][30]["truth"][1] = 1 - d["splits"][30]["truth"][1]
    run("flip ground truth accuracy to its complement", truth_flip)

    def drop(d):
        d["splits"].pop()
    run("drop one split", drop)
    return tests


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(PKG, "results", "extension-validation.json"))
    a = ap.parse_args()
    if os.path.exists(a.out):
        sys.exit(f"refusing to overwrite {a.out}")
    with open(SPLITS) as f:
        data = json.load(f)
    with open(PROGRESS) as f:
        progress = [json.loads(line) for line in f if line.strip()]
    with open(ANALYSIS) as f:
        analysis = json.load(f)
    splits_sha = sha256(SPLITS)
    checks, rec = check(data, progress, analysis, splits_sha)
    corr = corruptions(data, progress, analysis, splits_sha)
    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in corr)
    rel = lambda p: os.path.relpath(p, PKG)
    result = {
        "validator": "validate/validate_extension.py",
        "inputs": {rel(SPLITS): splits_sha, rel(PROGRESS): sha256(PROGRESS), rel(ANALYSIS): sha256(ANALYSIS),
                   "PROTOCOL.md": sha256(os.path.join(PKG, "PROTOCOL.md"))},
        "passed": passed,
        "checks": checks,
        "corruption_tests": corr,
        "recomputed": {k: v for k, v in rec.items() if k != "per_split"},
    }
    with open(a.out, "x") as f:
        json.dump(result, f, indent=1)
    print(f"passed {passed}: {sum(c['ok'] for c in checks)} of {len(checks)} checks, "
          f"{sum(t['rejected'] for t in corr)} of {len(corr)} corruptions rejected")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
