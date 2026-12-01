"""Compare the clean rerun (results/rerun-extension) with the original run (results/extension).

Rule from PROTOCOL.md: every per-split MAE and the primary statistic must match to 1e-9.
All other numeric fields per split are compared at the same tolerance; timings and the
output path in config are excluded. Writes results/rerun.json and refuses to overwrite it.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate_extension import recompute  # noqa: E402  (validator code, not producer code)

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIG = os.path.join(PKG, "results", "extension", "splits.json")
RERUN = os.path.join(PKG, "results", "rerun-extension", "splits.json")
OUT = os.path.join(PKG, "results", "rerun.json")
TOL = 1e-9
EXCLUDED = ["splits[].seconds", "config.out"]
COMMAND = ("cd ../../toolkit && python3 -m prt heavy -- "
           "/usr/bin/env -i PATH=/usr/bin:/bin HOME=/tmp PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 PYTHONHASHSEED=0 "
           f"{PKG}/environment/.venv/bin/python -B {PKG}/scripts/run_extension.py --out {PKG}/results/rerun-extension")


def flat(prefix, v, acc):
    if isinstance(v, list):
        for i, x in enumerate(v):
            flat(f"{prefix}[{i}]", x, acc)
    else:
        acc[prefix] = v


def main():
    if os.path.exists(OUT):
        sys.exit(f"refusing to overwrite {OUT}")
    a, b = json.load(open(ORIG)), json.load(open(RERUN))
    diffs, compared = [], set()
    ca = {k: v for k, v in a["config"].items() if k != "out"}
    cb = {k: v for k, v in b["config"].items() if k != "out"}
    compared.add("config (except out)")
    if ca != cb:
        diffs.append({"field": "config", "original": ca, "rerun": cb})
    if [r["split"] for r in a["splits"]] != [r["split"] for r in b["splits"]]:
        diffs.append({"field": "splits[].split", "original": len(a["splits"]), "rerun": len(b["splits"])})
    n_values = 0
    for ra, rb in zip(a["splits"], b["splits"]):
        fa, fb = {}, {}
        for k in ra:
            if k == "seconds":
                continue
            compared.add(f"splits[].{k}")
            flat(k, ra[k], fa)
            flat(k, rb.get(k), fb)
        for k, va in fa.items():
            vb = fb.get(k)
            n_values += 1
            if vb is None or abs(va - vb) > TOL:
                diffs.append({"field": f"split {ra['split']}.{k}", "original": va, "rerun": vb})
    pa, pb = recompute(a["splits"])["primary_endpoint"], recompute(b["splits"])["primary_endpoint"]
    compared.add("primary_endpoint (recomputed by validate/validate_extension.py)")
    if abs(pa - pb) > TOL:
        diffs.append({"field": "primary_endpoint", "original": pa, "rerun": pb})
    max_abs = max((abs(x - y) for ra, rb in zip(a["splits"], b["splits"])
                   for k in ("mae_ssme", "mae_bbse", "mae_labeled") for x, y in [(ra[k], rb[k])]), default=None)
    res = {
        "label": "clean rerun",
        "environment": "same locked venv (environment/.venv, requirements.lock.txt), no new build; env -i, "
                       "python -B, PYTHONDONTWRITEBYTECODE=1, PYTHONNOUSERSITE=1, new output directory",
        "commands": [COMMAND],
        "methods_rerun": ["SSME", "SSME pooled", "BBSE control", "labeled alone"],
        "compared": sorted(compared),
        "excluded_fields": EXCLUDED,
        "tolerances": {"absolute": TOL},
        "n_splits": [len(a["splits"]), len(b["splits"])],
        "n_values_compared": n_values,
        "max_abs_mae_difference": max_abs,
        "primary_endpoint": {"original": pa, "rerun": pb},
        "matched": not diffs,
        "differences": diffs[:200],
        "n_differences": len(diffs),
    }
    with open(OUT, "x") as f:
        json.dump(res, f, indent=1)
    print(f"matched {res['matched']}: {n_values} values, {len(diffs)} differences, primary {pa} vs {pb}")


if __name__ == "__main__":
    main()
