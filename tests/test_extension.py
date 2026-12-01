import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))

from ssme_shift import core  # noqa: E402
import run_extension  # noqa: E402


def synthetic(n=4000, m=3, prev=0.2, seed=0):
    rng = np.random.default_rng(seed)
    y = (rng.random(n) < prev).astype(int)
    z = rng.normal(loc=np.where(y == 1, 1.5, -1.5)[:, None], scale=1.0, size=(n, m))
    return 1 / (1 + np.exp(-z)), y


def test_target_accuracy_matches_resampled_population():
    s, y = synthetic(prev=0.1)
    tpr = ((s[y == 1] > 0.5) == 1).mean(axis=0)
    tnr = ((s[y == 0] > 0.5) == 0).mean(axis=0)
    assert np.allclose(core.target_accuracy(s, y, 0.4), 0.4 * tpr + 0.6 * tnr)
    assert np.allclose(core.target_accuracy(s, y, y.mean()), core.accuracy(s, y))


def test_expected_accuracy_is_draw_average():
    s, _ = synthetic(n=50)
    p1 = np.linspace(0, 1, 50)
    rng = np.random.default_rng(1)
    draws = np.mean([core.accuracy(s, (rng.random(50) < p1).astype(int)) for _ in range(4000)], axis=0)
    assert np.allclose(core.expected_accuracy(s, p1), draws, atol=0.01)


def test_learned_prior_follows_unlabeled_prevalence():
    s_l, y_l = synthetic(n=20, prev=0.1, seed=4)
    y_l[0], y_l[1] = 1, 0
    s_u, y_u = synthetic(n=1000, prev=0.4, seed=5)
    _, prior = core.fit_mixture(s_l, y_l, s_u, np.random.default_rng(0), epochs=5)
    assert abs(prior[1] - y_u.mean()) < abs(y_l.mean() - y_u.mean())


def test_split_sizes_and_prevalence():
    _, y = synthetic(n=20000, prev=0.11)
    lab, unl, ev, _ = core.make_split(y, 7, 20, 1000, 0.3)
    assert len(lab) == 20 and len(unl) == 1000
    assert set(y[lab]) == {0, 1}
    assert y[unl].mean() == pytest.approx(0.3)
    assert not (set(lab) | set(unl)) & set(ev)


def write_fake_scores(tmp_path, n=6000):
    s, y = synthetic(n=n, m=7, prev=0.11, seed=3)
    for j, name in enumerate(core.CLASSIFIERS):
        d = tmp_path / "scores" / name
        d.mkdir(parents=True)
        np.save(d / "preds.npy", np.stack([1 - s[:, j], s[:, j]], axis=1).astype(np.float32))
        np.save(d / "labels.npy", y)
    return str(tmp_path / "scores")


def test_runner_refuses_to_overwrite(tmp_path):
    score_dir = write_fake_scores(tmp_path)
    args = ["--first-split", "100", "--n-splits", "1", "--n-unlabeled", "200",
            "--out", str(tmp_path / "out"), "--score-dir", score_dir, "--skip-seal-check"]
    rows = run_extension.main(args)
    assert len(rows) == 1 and rows[0]["mae_ssme"] >= 0
    with pytest.raises(SystemExit):
        run_extension.main(args)


def test_runner_refuses_dev_splits(tmp_path):
    with pytest.raises(SystemExit):
        run_extension.main(["--first-split", "3", "--n-splits", "2", "--out", str(tmp_path), "--skip-seal-check"])


def test_runner_checks_seal(tmp_path, monkeypatch):
    monkeypatch.setattr(run_extension.integrity, "check_seal", lambda pkg: ["changed: PROTOCOL.md"])
    with pytest.raises(SystemExit, match="seal broken"):
        run_extension.main(["--out", str(tmp_path)])
