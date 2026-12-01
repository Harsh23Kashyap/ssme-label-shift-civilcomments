"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
SPLIT_FIELDS = ("split", "truth", "ssme", "bbse", "labeled", "mae_ssme", "mae_bbse", "mae_labeled",
                "prior_learned", "prior_bbse", "prior_labeled", "prior_pooled_true")
CLASSIFIERS = ["alg_CORAL", "alg_ERM", "alg_IRM", "alg_ERM_seed1", "alg_ERM_seed2", "alg_IRM_seed1", "alg_IRM_seed2"]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def body_hash(data):
    return hashlib.sha256(json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True).encode()).hexdigest()


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    rerun = json.load(open(os.path.join(PKG, "results", "rerun.json")))
    assert rerun.get("matched") is True, "rerun did not match"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    splits = json.load(open(os.path.join(PKG, "results", "extension", "splits.json")))["splits"]
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "label", "evidence", "display_values")} for c in claims],
        "classifiers": CLASSIFIERS,
        "source": {"splits": "results/extension/splits.json", "splits_sha256": sha256(os.path.join(PKG, "results", "extension", "splits.json"))},
        "splits": [{k: s[k] for k in SPLIT_FIELDS} for s in splits],
    }
    data["data_sha256"] = body_hash(data)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
