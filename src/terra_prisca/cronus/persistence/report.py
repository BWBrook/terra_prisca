"""Unblind once, verify decisions, and tabulate error rates across independent studies."""

import csv
from dataclasses import asdict

import numpy as np
from scipy.special import expit
from scipy.stats import beta

from .design import (
    A_INPUT,
    BLOCK,
    CASES,
    COLUMNS,
    E_INPUT,
    GRID,
    MARGIN,
    PAIRS,
    SPLITS,
    SURVEYS,
)
from .score import INDEPENDENT, MATCHED, lower

# Conservative even though independent cohorts have no common-survivor control
# and fewer group sizes. Only the margin rule is eligible for certification.
BOUNDS = len(SPLITS) * len(CASES) * len(PAIRS) * len(COLUMNS)


def limits(n, alpha):
    """One-sided exact lower and upper limits indexed by number of positive studies."""
    x = np.arange(1, n + 1)
    l = np.r_[0.0, beta.ppf(alpha, x, n - x + 1)]
    return l, 1 - l[::-1]


def table(path, rows):
    with path.open("x", newline="") as f:
        stream = None
        for row in rows:
            if stream is None:
                stream = csv.DictWriter(f, fieldnames=row.keys(), lineterminator="\n")
                stream.writeheader()
            stream.writerow(
                {
                    k: format(v, ".10g") if isinstance(v, (float, np.floating)) else v
                    for k, v in row.items()
                }
            )


def identify(array, keys):
    """Restore the mechanism axis, always the final axis, within each block."""
    order = np.argsort(keys, axis=1).repeat(len(array) // len(keys), axis=0)
    shape = (len(array),) + (1,) * (array.ndim - 2) + (len(COLUMNS),)
    return np.take_along_axis(array, order.reshape(shape), axis=-1)


def orient(x, flip):
    r = x.copy()
    r[flip] = x[flip, ::-1]
    return r


def checks(records, key, size):
    keys, flip, ledger = (key[v] for v in ("keys", "flip", "ledger"))
    if not (np.sort(keys, axis=1) == np.arange(len(COLUMNS))).all():
        raise ArithmeticError("invalid keys")
    if not np.array_equal(flip[::2], flip[1::2]) or len(flip) != BLOCK * len(keys):
        raise ArithmeticError("invalid pair permutation")
    if np.any(size // 2 + ledger[..., 1] - ledger[..., 2] != ledger[..., 0]):
        raise ArithmeticError("event ledger")
    if np.any(ledger[:, :, 0, :3] != ledger[:, :, -1, :3]):
        raise ArithmeticError("replay")
    z = records["data"]
    prefix = np.r_[0, np.cumsum(z, dtype=np.int64)]
    hits = records["hits"]
    ix = records["offsets"]
    if not np.array_equal(np.diff(prefix[ix]), hits.ravel()):
        raise ArithmeticError("incidence ledger")
    p = np.r_[0, np.cumsum(np.arange(1, len(z) + 1) * z)]
    totals = np.diff(p[ix]).reshape(hits.shape) - ix[:-1].reshape(hits.shape) * hits
    h = orient(identify(hits, keys), flip)
    counts = orient(identify(totals, keys), flip)
    if not np.array_equal(h[:, :, -1, :-1], ledger[..., 3]):
        raise ArithmeticError("cohort survival")
    if np.any(np.ptp(h[:, :, -1, -1], axis=1) != 0):
        raise ArithmeticError("survival on the intersection")
    if np.any(h[..., -1] > h[..., 0]) or np.any(counts < h):
        raise ArithmeticError("control observations")
    for j, (survey, m) in enumerate(SURVEYS):
        if survey != "integrated" and np.any(h[:, :, j] > h[:, :, -1]):
            raise ArithmeticError("sighting after death")
        if (
            j
            and survey == SURVEYS[j - 1][0]
            and (
                np.any(h[:, :, j] < h[:, :, j - 1]) or np.any(counts[:, :, j] < counts[:, :, j - 1])
            )
        ):
            raise ArithmeticError("non-nested observations")
    return h, counts


def tally(pred, keys, total):
    for name, stride, ii in (("matched", 1, MATCHED), ("independent", 2, INDEPENDENT)):
        moments = pred[name]
        for n in PAIRS:
            if n * stride > BLOCK:
                continue
            mu, z = lower(moments, n)
            votes = pred[f"{name}_{n}"]
            if np.any((z > MARGIN) != (votes == 2)) or np.any((z > 0) != (votes > 0)):
                raise ArithmeticError("changed rule")
            counts, any_positive, sums, squares = total[n]
            counts[ii] += identify(votes == 2, keys).sum(axis=0)
            any_positive[ii] += identify(votes > 0, keys).sum(axis=0)
            means = identify(mu, keys)
            sums[ii] += means.sum(axis=0)
            squares[ii] += (means**2).sum(axis=0)


def results(n, roots, total):
    bounds = {}
    for stride in (1, 2):
        num = roots // (stride * n)
        bounds[stride] = (num, *limits(num, 0.025), *limits(num, 0.05 / BOUNDS))
    for j, case in enumerate(CASES):
        stride = 2 if case.layout == "independent" else 1
        if stride * n > BLOCK:
            continue
        num, lower95, upper95, low, up = bounds[stride]
        count, any_positive, sums, squares = (x[j] for x in total)
        valid = len(COLUMNS) - (stride - 1)
        false = count[1:valid].max()
        mean = sums / num
        var = (squares - num * mean**2) / (num - 1) if num > 1 else None
        row = dict(id=j, **asdict(case), studies=num)
        for prefix, vector in (("calls", count), ("zero", any_positive), ("mean", mean)):
            for k, column in enumerate(COLUMNS):
                row[prefix + "_" + column] = vector[k] if k < valid else ""
        row.update(
            sd_release=np.sqrt(max(0, var[0])) if num > 1 else "",
            lower95=lower95[count[0]],
            upper95=upper95[count[0]],
            worst_upper95=upper95[false],
            lower_simultaneous=low[count[0]],
            worst_upper_simultaneous=up[false],
            pointwise=int(lower95[count[0]] >= 0.8 and upper95[false] <= 0.10),
            joint=int(low[count[0]] >= 0.8 and up[false] <= 0.10),
            rectangle="",
        )
        yield row


def rectangles(rows):
    """For a claimed precision limit also require every tested tighter combination to pass."""
    for depth in GRID:
        panel = [r for r in rows if r["family"] == "precision" and r["depth"] == depth]
        for r in panel:
            r["rectangle"] = min(x["joint"] for x in panel if x["a"] <= r["a"] and x["e"] <= r["e"])


def calibration(a, e):
    """Instrument performance on the true matched arms. Effort is evaluated on its ratio scale."""
    for name, specs, arr in (("abundance", A_INPUT, a), ("effort", E_INPUT, e)):
        for j, (kind, level) in enumerate(specs):
            log_error = arr[:, :, j] - arr[:, :, 0]
            if name == "abundance":
                error = expit(arr[:, :, j]) - expit(arr[:, :, 0])
            else:
                error = np.expm1(log_error)
            yield {
                "instrument": name,
                "kind": kind,
                "level": level,
                "log_rms": np.mean(log_error**2) ** 0.5,
                "error_rms": np.mean(error**2) ** 0.5,
                "error_mae": np.abs(error).mean(),
                "p90_absolute": np.quantile(np.abs(error), 0.9),
                "bias_light": error[:, 0].mean(),
                "bias_heavy": error[:, 1].mean(),
                "higher_estimated": (arr[:, 1, j] > arr[:, 0, j]).mean(),
            }


def balance(a, e):
    """Differential log error remaining in the survey multiplier, before thinning."""
    delta = lambda x: x[:, 1] - x[:, 0]
    gain = np.logaddexp(0, a)
    for i, case in enumerate(CASES):
        if case.layout != "matched" or case.survey == "survival":
            continue
        _, ia, ie, exponent, _, raw = case.code()
        target = {"neutral": 0, "linear": 1}.get(case.survey, 0.5)
        real = delta(e[:, :, 0]) + target * delta(gain[:, :, 0])
        estimate = 0 if raw else delta(e[:, :, ie]) + exponent * delta(gain[:, :, ia])
        error = estimate - real
        yield {
            "id": i,
            "bias": error.mean(),
            "rms": np.mean(error**2) ** 0.5,
            "sign_right": (delta(a[:, :, ia]) > 0).mean(),
        }


def report(files, out, split, size, roots):
    totals = {
        n: [np.zeros((len(CASES), len(COLUMNS)), dtype=d) for d in (int, int, float, float)]
        for n in PAIRS
    }
    hits, counts = np.zeros((2, len(SURVEYS), len(COLUMNS)), np.int64), 0
    profiles, efforts = [], []
    extinct = 0
    peak = 0
    for records, pred, key in files:
        h, c = checks(records, key, size)
        hits += h.sum(axis=0)
        counts += c.sum(axis=0)
        profiles.append(orient(records["a"], key["flip"]))
        efforts.append(orient(records["e"], key["flip"]))
        extinct += int(np.sum(key["ledger"][..., 0] == 0))
        peak = max(peak, int(key["ledger"][..., 1].max()) + size)
        tally(pred, key["keys"], totals)
    a, e = np.concatenate(profiles), np.concatenate(efforts)
    if len(a) != roots:
        raise ArithmeticError("incomplete panels")
    prefix = f"{split}-{size}"
    for n in PAIRS:
        rows = list(results(n, roots, totals[n]))
        rectangles(rows)
        table(out / f"{prefix}-{n}.csv", rows)
    table(out / f"{prefix}-instruments.csv", calibration(a, e))
    table(out / f"{prefix}-balance.csv", balance(a, e))
    table(
        out / f"{prefix}-surveys.csv",
        (
            {
                "survey": survey,
                "depth": m,
                "mechanism": column,
                "arm": arm,
                "mean_finds": counts[i, j, k] / roots,
                "seen": hits[i, j, k] / roots / (size // 5),
                "coverage": hits[i, j, k] / hits[i, -1, k] if survey != "integrated" else "",
            }
            for i, arm in enumerate(("light", "heavy"))
            for j, (survey, m) in enumerate(SURVEYS)
            for k, column in enumerate(COLUMNS)
        ),
    )
    return {
        "roots": roots,
        "paths": roots * 2 * (len(COLUMNS) - 1),
        "extinct": extinct,
        "peak_ids": peak,
        "mean_fraction_freed": expit(a[:, :, 0]).mean(axis=0).tolist(),
        "cases": len(CASES),
        "simultaneous_bounds": BOUNDS,
    }
