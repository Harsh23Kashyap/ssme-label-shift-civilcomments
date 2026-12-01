"""Fresh implementation of the semi-supervised mixture estimator for binary classifiers, plus label-shift sampling.

Written from the method description in arXiv 2501.11866v3, Section 3. No code from the authors' repository.
"""
import os

import numpy as np
from scipy.special import softmax
from sklearn.neighbors import KernelDensity

CLASSIFIERS = ["alg_CORAL", "alg_ERM", "alg_IRM", "alg_ERM_seed1", "alg_ERM_seed2", "alg_IRM_seed1", "alg_IRM_seed2"]


def load_scores(score_dir, names=CLASSIFIERS):
    """Return (scores of shape n x M for the positive class, labels of shape n)."""
    cols = [np.load(os.path.join(score_dir, n, "preds.npy"))[:, 1] for n in names]
    labels = np.load(os.path.join(score_dir, names[0], "labels.npy"))
    return np.stack(cols, axis=1).astype(np.float64), labels.astype(int)


def logit(p, eps=1e-4):
    p = np.clip(p, eps, 1 - eps)
    return np.log(p / (1 - p))


def shared_bandwidth(x):
    """Smallest per-dimension Sheather-Jones bandwidth divided by 4 (the setting the paper's Section 3.1 describes)."""
    import statsmodels.api as sm
    bws = []
    for j in range(x.shape[1]):
        kde = sm.nonparametric.KDEUnivariate(x[:, j])
        kde.fit()
        bws.append(kde.bw / 4.0)
    return float(min(bws))


def fit_mixture(scores_l, y_l, scores_u, rng, epochs=20, labeled_weight=10.0):
    """Stochastic EM over a two-component KDE mixture. Returns (posterior P(y=1|s) for all points, learned prior)."""
    x = logit(np.concatenate([scores_l, scores_u]))
    n_l = len(y_l)
    bw = shared_bandwidth(x)
    mean_score = np.concatenate([scores_l, scores_u]).mean(axis=1)
    hard = (rng.random(len(x)) < mean_score).astype(int)
    hard[:n_l] = y_l
    post = None
    prior = np.array([1 - hard.mean(), hard.mean()])
    for epoch in range(epochs):
        loglik = np.zeros((len(x), 2))
        for k in (0, 1):
            if post is None:
                idx = np.where(hard == k)[0]
                kde = KernelDensity(bandwidth=bw).fit(x[idx])
            else:
                w = post[:, k].copy()
                w[:n_l] *= labeled_weight
                idx = np.where(w > 0)[0]
                kde = KernelDensity(bandwidth=bw).fit(x[idx], sample_weight=w[idx])
            loglik[:, k] = kde.score_samples(x)
        prior = np.array([np.mean(hard == 0), np.mean(hard == 1)])
        post = softmax(loglik + np.log(prior + 1e-12), axis=1)
        hard = (rng.random(len(x)) < post[:, 1]).astype(int)
        hard[:n_l] = y_l
    p1 = post[:, 1].copy()
    p1[:n_l] = y_l
    return p1, prior


def expected_accuracy(scores, p1, threshold=0.5):
    """Accuracy of each classifier averaged over labels drawn from p1 (closed form of the draw average)."""
    pred = (scores > threshold).astype(int)
    return np.where(pred == 1, p1[:, None], 1 - p1[:, None]).mean(axis=0)


def accuracy(scores, y, threshold=0.5):
    return ((scores > threshold).astype(int) == y[:, None]).mean(axis=0)


def target_accuracy(scores, y, target_prev, threshold=0.5):
    """Accuracy on a population with positive rate target_prev, from class-conditional rates on (scores, y)."""
    pred = (scores > threshold).astype(int)
    tpr = (pred[y == 1] == 1).mean(axis=0)
    tnr = (pred[y == 0] == 0).mean(axis=0)
    return target_prev * tpr + (1 - target_prev) * tnr


def bbse_accuracy(scores_l, y_l, scores_u, threshold=0.5):
    """Equally informed control: class-conditional rates from the labeled set, prevalence from the unlabeled set.

    Prevalence per classifier is solved from P(pred=1) = pi*TPR + (1-pi)*FPR (black-box shift estimation),
    clipped to [0, 1]; the median over classifiers is used. Falls back to the labeled accuracy when TPR equals FPR.
    """
    pred_l = (scores_l > threshold).astype(int)
    pred_u = (scores_u > threshold).astype(int)
    tpr = (pred_l[y_l == 1] == 1).mean(axis=0)
    fpr = (pred_l[y_l == 0] == 1).mean(axis=0)
    q = pred_u.mean(axis=0)
    denom = tpr - fpr
    with np.errstate(divide="ignore", invalid="ignore"):
        pis = np.where(np.abs(denom) > 1e-9, (q - fpr) / denom, np.nan)
    pis = np.clip(pis, 0, 1)
    if np.all(np.isnan(pis)):
        return accuracy(scores_l, y_l), float("nan")
    pi = float(np.nanmedian(pis))
    return pi * tpr + (1 - pi) * (1 - fpr), pi


def make_split(labels, split, n_l, n_u, target_prev):
    """Indices for one split: half the rows form the estimation pool, the other half the evaluation set.

    Labeled points are drawn uniformly from the pool (source prevalence), with at least one of each class.
    Unlabeled points are drawn from the rest of the pool with positive fraction target_prev.
    """
    rng = np.random.default_rng(10_000 + split)
    perm = rng.permutation(len(labels))
    pool, evaluation = perm[: len(labels) // 2], perm[len(labels) // 2:]
    pos = pool[labels[pool] == 1]
    neg = pool[labels[pool] == 0]
    lab = [rng.choice(pos), rng.choice(neg)]
    rest = np.setdiff1d(pool, lab)
    lab += list(rng.choice(rest, n_l - 2, replace=False))
    lab = np.array(lab)
    remain = np.setdiff1d(pool, lab)
    n_pos = int(round(target_prev * n_u))
    u_pos = rng.choice(remain[labels[remain] == 1], n_pos, replace=False)
    u_neg = rng.choice(remain[labels[remain] == 0], n_u - n_pos, replace=False)
    return lab, np.concatenate([u_pos, u_neg]), evaluation, rng


def run_split(scores, labels, split, n_l, n_u, target_prev, epochs=20, labeled_weight=10.0):
    lab, unl, ev, rng = make_split(labels, split, n_l, n_u, target_prev)
    truth = target_accuracy(scores[ev], labels[ev], target_prev)
    p1, prior = fit_mixture(scores[lab], labels[lab], scores[unl], rng, epochs, labeled_weight)
    pooled = np.concatenate([scores[lab], scores[unl]])
    ssme_pool = expected_accuracy(pooled, p1)
    # The estimand is the unlabeled (target) population, so score SSME on its unlabeled rows only.
    ssme = expected_accuracy(scores[unl], p1[n_l:])
    labeled = accuracy(scores[lab], labels[lab])
    bbse, pi_bbse = bbse_accuracy(scores[lab], labels[lab], scores[unl])
    return {
        "split": split,
        "truth": truth.tolist(),
        "ssme": ssme.tolist(),
        "ssme_pooled": ssme_pool.tolist(),
        "labeled": labeled.tolist(),
        "bbse": bbse.tolist(),
        "mae_ssme": float(np.mean(np.abs(ssme - truth)) * 100),
        "mae_labeled": float(np.mean(np.abs(labeled - truth)) * 100),
        "mae_bbse": float(np.mean(np.abs(bbse - truth)) * 100),
        "prior_learned": float(prior[1]),
        "prior_bbse": pi_bbse,
        "prior_labeled": float(labels[lab].mean()),
        "prior_pooled_true": float((labels[lab].sum() + labels[unl].sum()) / (n_l + n_u)),
        "unlabeled_posterior_mean": float(p1[n_l:].mean()),
    }
