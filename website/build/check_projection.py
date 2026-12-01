"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    if set(claims) != {c["id"] for c in data["claims"]}:
        problems.append("claim ids differ from claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "label", "evidence", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")
    src_path = os.path.join(PKG, data["source"]["splits"])
    if hashlib.sha256(open(src_path, "rb").read()).hexdigest() != data["source"]["splits_sha256"]:
        problems.append("splits.json hash differs")
    src_splits = {s["split"]: s for s in json.load(open(src_path))["splits"]}
    if len(data["splits"]) != len(src_splits):
        problems.append("split count differs")
    for s in data["splits"]:
        ref = src_splits.get(s["split"])
        if ref is None:
            problems.append(f"split {s['split']} not in results")
            continue
        for k, v in s.items():
            if ref.get(k) != v:
                problems.append(f"split {s['split']} field {k} differs")
    body = json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True).encode()
    if hashlib.sha256(body).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(data['claims'])} claims, {len(data['splits'])} splits)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
