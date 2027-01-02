"""Locked discriminators and conservative decisions. No access to simulator states."""

import warnings

import numpy as np
from scipy.stats import norm
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

METHODS = ("linear", "tree")
REPLICATES = (1, 8)
ALPHA = 0.05
Z = norm.ppf(0.975)


def train(fit, method):
    """Two equally weighted generators. Release is the positive class."""
    if np.array_equal(fit[:, 0], fit[:, 1]):
        return None  # observational equivalence on the fitting controls
    x = np.vstack((fit[:, 0], fit[:, 1]))
    y = np.repeat([1, 0], len(fit))
    if method == "linear":
        penalty = {"alpha": 100.0} if "alpha" in LogisticRegression().get_params() else {"C": 0.01}
        estimator = make_pipeline(
            StandardScaler(), LogisticRegression(**penalty, max_iter=1000, tol=1e-7)
        )
    elif method == "tree":
        estimator = HistGradientBoostingClassifier(
            max_iter=90,
            max_leaf_nodes=7,
            min_samples_leaf=60,
            l2_regularization=5.0,
            learning_rate=0.085,
            early_stopping=False,
            random_state=61,
        )
    else:
        raise ValueError("unknown classifier")
    with warnings.catch_warnings():
        warnings.filterwarnings("error", category=ConvergenceWarning)
        return estimator.fit(x, y)


def predict(estimator, records):
    """One decision score per anonymous observation. No cross-record comparisons."""
    if estimator is None:
        return np.zeros(records.shape[:-1])
    s = estimator.decision_function(records.reshape(-1, records.shape[-1]))
    if not np.isfinite(s).all():
        raise ArithmeticError("nonfinite decision")
    return s.reshape(records.shape[:-1])


def group(values, size):
    """Average scores from distinct communities in the same sampling regime."""
    return values.reshape(len(values) // size, size, *values.shape[1:]).mean(axis=1)


def cutoffs(calibration):
    """One-sided empirical 5% tests. A tied score never rejects that class."""
    n = len(calibration)
    k = int(np.floor(ALPHA * (n + 1)))
    if k == 0:
        raise ValueError("calibration set is too small")
    lower = np.sort(calibration[:, 0])[k - 1]
    upper = np.sort(calibration[:, 1])[-k]
    return lower, upper


def decide(scores, lower, upper):
    """+1 release, -1 rival, 0 both plausible, 2 both rejected."""
    reject_release = scores < lower
    reject_rival = scores > upper
    return np.select((reject_release & reject_rival, reject_rival, reject_release), (2, 1, -1), 0)


def proportion(indicator):
    """Marginal Wilson interval for a fixed rule on independent test units."""
    n = len(indicator)
    p = np.mean(indicator)
    a = Z**2 / n
    halfwidth = Z * np.sqrt(p * (1 - p) / n + a / (4 * n))
    return p, max(0, (p + a / 2 - halfwidth) / (1 + a)), min(1, (p + a / 2 + halfwidth) / (1 + a))


def ranking(positive, negative):
    """Tie-corrected AUC and matched-root influence interval, including covariance."""
    n = len(positive)
    p, q = np.sort(positive), np.sort(negative)

    def fraction_below(sample, at):
        return (np.searchsorted(sample, at) + np.searchsorted(sample, at, side="right")) / (2 * n)

    a = fraction_below(q, positive)
    b = 1 - fraction_below(p, negative)
    auc = a.mean()
    se = (a + b).std(ddof=1) / np.sqrt(n)
    return auc, max(0, auc - Z * se), min(1, auc + Z * se)


def rates(positive, negative):
    tpr, lo, hi = proportion(positive)
    fpr, flo, fhi = proportion(negative)
    return {
        "sensitivity": tpr,
        "sens_low": lo,
        "sens_high": hi,
        "false_positive": fpr,
        "fp_low": flo,
        "fp_high": fhi,
        "passed": int(lo >= 0.80 and fhi <= 0.10),
    }


def evaluate(scores, lower, upper):
    """Pairwise score diagnostics for release (column 0) vs one named rival."""
    calls = decide(scores, lower, upper)
    auc, lo, hi = ranking(*scores.T)
    # Descriptive log score for a balanced pair. For replicated panels the
    # input is the mean margin, not an independence-based posterior product.
    loss = (np.logaddexp(0, -scores[:, 0]) + np.logaddexp(0, scores[:, 1])) / 2
    return dict(
        n=len(scores),
        auc=auc,
        auc_low=lo,
        auc_high=hi,
        log_gain=np.log(2) - loss.mean(),
        **rates(calls[:, 0] == 1, calls[:, 1] == 1),
        rival_correct=np.mean(calls[:, 1] == -1),
        ambiguous=np.mean(calls == 0),
        neither=np.mean(calls == 2),
    )
