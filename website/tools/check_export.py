"""Check a split export from the site: provenance matches the bundled data.json and every value and MAE recomputes."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
METHODS = ("ssme", "bbse", "labeled")


def load_data():
    for rel in ("../dist/data.json", "../public/data.json"):
        path = os.path.join(HERE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    sys.exit("FAIL no bundled data.json found")


def main(path):
    exp = json.load(open(path))
    data = load_data()
    body = json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True).encode()
    problems = []
    if hashlib.sha256(body).hexdigest() != data["data_sha256"]:
        problems.append("bundled data.json does not match its own data_sha256")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("export data_sha256 differs from the bundled data")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append("claim_ids missing or unknown")
    by_id = {s["split"]: s for s in data["splits"]}
    cases = exp.get("splits") or []
    if not 1 <= len(cases) <= 2:
        problems.append("export must hold one or two splits")
    for case in cases:
        ref = by_id.get(case.get("split"))
        if ref is None:
            problems.append(f"split {case.get('split')} is not in the data")
            continue
        if case.get("classifiers") != data["classifiers"]:
            problems.append(f"split {case['split']}: classifier order differs")
        for key in ("truth",) + METHODS:
            if case.get(key) != ref[key]:
                problems.append(f"split {case['split']}: {key} values differ")
        for m in METHODS:
            mae = sum(abs(e - t) for e, t in zip(ref[m], ref["truth"])) / len(ref["truth"]) * 100
            if abs(mae - case.get(f"mae_{m}", float("nan"))) > 1e-9:
                problems.append(f"split {case['split']}: mae_{m} does not recompute")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"({len(cases)} split(s))")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
