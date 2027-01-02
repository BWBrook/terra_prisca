"""Fresh validation after the main study. Does time mixing defeat a precision target?"""

import argparse
import json
import multiprocessing as mp
from itertools import product
from pathlib import Path

import numpy as np
from numba import njit
from scipy.stats import t

from .design import CHUNK, COLUMNS, MARGIN
from .dynamics import census
from .experiment import digest, load, save, sources, write
from .records import hazards_and_survival, histogram
from .report import limits, table
from .score import unseen

BASE = 27010279
PRACTICE = 53779
SIZE, FOCAL, PAIRS = 3840, 768, 8
INTENSITY = 8
PARTS = 64
FRACTIONS = (0, 0.005, 0.01, 0.025, 0.05, 0.075, 0.1, 0.15, 0.2, 0.3, 0.5, 1.0)
ACCURACY = ((0, 0), (0.20, 0.05), (0.30, 0.10), (0.40, 0.10))
BIAS = (-0.05, 0.0, 0.05)
NAMES = (*COLUMNS, "concordant")
NC = len(NAMES)
NF = len(FRACTIONS)
NA = len(ACCURACY) * len(BIAS)
BOUNDS = NC * NF * NA


def mix(rng, end, avg, effort, p):
    """Increase historical opportunity while removing endpoint opportunity.

    Endpoint and pooled surveys use independent Poisson processes. Each is
    nested across mixture levels. The two expected weights always sum to one.
    """
    rates = INTENSITY * effort[:, None, None] * p
    shape = (NF, 2, NC, end.shape[-1])
    counts = np.zeros(shape, np.int32)
    for i in range(1, NF):
        span = FRACTIONS[i] - FRACTIONS[i - 1]
        counts[i, :, :6] = counts[i - 1, :, :6] + rng.poisson(span * rates * avg)
    extra = np.zeros(end.shape, np.int32)
    intensity = rates * np.sqrt(end)
    for j in range(NF - 2, -1, -1):
        extra += rng.poisson((FRACTIONS[j + 1] - FRACTIONS[j]) * intensity)
        counts[j, :, :6] += extra
    alive = end[:, 0] > 0
    counts[:, :, 6] = counts[:, :, 0] * (alive[0] & alive[1])
    counts[:, :, 7] = counts[:, :, 0] * (alive[0] == alive[1])
    # Only the key stores the relation between occurrences and true vital status.
    dead = ~alive
    early = ((counts[:, :, 0] > 0) & dead).sum(axis=-1)
    detected = (counts[:, :, 0] > 0).sum(axis=-1)
    if np.any(early[0] != 0) or np.any(counts < 0):
        raise ArithmeticError("invalid mixture")
    return counts, dead.sum(axis=1), early, detected


def scenarios(a_rng, weight, killed, effort):
    lost = killed @ weight
    log_r = np.log(lost / (weight.sum() - lost))
    za, ze = a_rng.normal(size=(2, 2))
    return np.array(
        [
            (log_r + a * za, np.log(effort) + e * ze + b * np.array([-0.5, 0.5]))
            for (a, e), b in product(ACCURACY, BIAS)
        ]
    )


@njit(cache=True)
def differences(measured, data, edge, hits):
    """No key or biological ledger. Return the signed balanced fraction per pair."""
    result = np.empty((len(measured), NF, NA, NC))
    for i in range(len(measured)):
        for j in range(NA):
            log_r, log_e = measured[i, j]
            direction = np.sign(log_r[1] - log_r[0])
            u = np.exp(log_e) * np.sqrt(1 + np.exp(log_r))
            high = int(u[1] > u[0])
            discard = 1 - min(u[0], u[1]) / max(u[0], u[1])
            for v in range(NF):
                for c in range(NC):
                    row = ((i * NF + v) * 2 + high) * NC + c
                    lost = unseen(data, edge[row], edge[row + 1], discard)
                    diff = hits[i, v, 1, c] - hits[i, v, 0, c]
                    result[i, v, j, c] = direction * (diff + (1 - 2 * high) * lost) / FOCAL
    return result


def anonymous(base, part, roots=CHUNK):
    seq = np.random.SeedSequence([base, part])
    start, biology, survey, calibration, finds, blind = map(np.random.default_rng, seq.spawn(6))
    keys = np.array([blind.permutation(NC) for _ in range(roots // PAIRS)])
    flip = blind.integers(2, size=roots)
    measured = np.empty((roots, NA, 2, 2))
    hits = np.empty((roots, NF, 2, NC), np.int64)
    widths = np.empty_like(hits)
    deceased = np.zeros(2, np.int64)
    early, detected = np.zeros((NF, 2), np.int64), np.zeros((NF, 2), np.int64)
    values = []
    extinct = 0
    for i in range(roots):
        w, r, kill = census(start, SIZE)
        end, avg, ledger = hazards_and_survival(biology, w, r, kill)
        extinct += int((ledger[:, :, 0] == 0).sum())
        p = survey.lognormal(-0.18, 0.6, FOCAL)
        effort = survey.lognormal(-0.125, 0.5, 2)
        y, dead, false, seen = mix(finds, end, avg, effort, p)
        deceased += dead
        early += false
        detected += seen
        step = -1 if flip[i] else 1
        measured[i] = scenarios(calibration, w, kill, effort)[:, :, ::step]
        obs = np.take(y[:, ::step], keys[i // PAIRS], axis=2)
        z, l, h = histogram(obs.reshape(-1, FOCAL))
        widths[i] = l.reshape(widths[i].shape)
        hits[i] = h.reshape(hits[i].shape)
        values.append(z)
    records = {
        "measured": measured,
        "data": np.concatenate(values),
        "edge": np.r_[0, np.cumsum(widths)],
        "hits": hits,
    }
    sealed = {
        "keys": keys,
        "deceased": deceased,
        "early": early,
        "detected": detected,
        "extinct": extinct,
    }
    return records, sealed


def score(records):
    change = differences(**records)
    if not np.isfinite(change).all() or np.any(abs(change) > 1):
        raise ArithmeticError("invalid contrast")
    groups = change.reshape(-1, PAIRS, NF, NA, NC)
    means = groups.mean(axis=1)
    sigma = groups.std(axis=1, ddof=1) / np.sqrt(PAIRS)
    votes = means - t.ppf(0.95, PAIRS - 1) * sigma > MARGIN
    return {"votes": votes, "means": means}


def _worker(args):
    where, seed, part = args
    records, sealed = anonymous(seed, part)
    anonymous_scores = score(records)
    return {
        folder: save(where / folder / f"{part:03d}.npz", vals)
        for folder, vals in (("records", records), ("sealed", sealed), ("scores", anonymous_scores))
    }


def identity():
    return {**sources(), "persistence/mixing.py": digest(Path(__file__))}


def run(where, workers, practice=False):
    where.mkdir(parents=True)
    for folder in ("records", "sealed", "scores"):
        (where / folder).mkdir()
    seed, n = (PRACTICE, 1) if practice else (BASE, PARTS)
    score(anonymous(PRACTICE, 100, PAIRS)[0])
    receipt = {"seed": seed, "source": identity(), "parts": []}
    with mp.get_context("spawn").Pool(workers) as pool:
        tasks = ((where, seed, i) for i in range(n))
        for i, value in enumerate(pool.imap(_worker, tasks), 1):
            receipt["parts"].append(value)
            if i % 8 == 0 or i == n:
                print(f"Scored {i * CHUNK}/{n * CHUNK} starts", flush=True)
    write(where / "anonymous.json", receipt)


def summarise(where):
    raw = json.loads((where / "anonymous.json").read_text())
    if raw["source"] != identity():
        raise ValueError("wrong code version")
    n = len(raw["parts"]) * CHUNK // PAIRS
    total = np.zeros((NF, NA, NC), np.int64)
    aggregate = np.zeros_like(total, float)
    deceased = early = detected = extinct = 0
    for part, hashes in enumerate(raw["parts"]):
        name = f"{part:03d}.npz"
        if digest(where / "records" / name) != hashes["records"]:
            raise ValueError("input checksum")
        results = load(where / "scores" / name, hashes["scores"])
        truth = load(where / "sealed" / name, hashes["sealed"])
        keys = truth["keys"]
        if not (np.sort(keys, axis=1) == np.arange(NC)).all():
            raise ArithmeticError("bad key")
        order = np.argsort(keys, axis=1)[:, None, None, :]
        total += np.take_along_axis(results["votes"], order, axis=3).sum(axis=0)
        aggregate += np.take_along_axis(results["means"], order, axis=3).sum(axis=0)
        deceased += truth["deceased"]
        early += truth["early"]
        detected += truth["detected"]
        extinct += int(truth["extinct"])
    if (early > deceased).any() or (early > detected).any():
        raise ArithmeticError("invalid early detection")
    out = where / "results"
    out.mkdir()
    lo, hi = limits(n, 0.05 / BOUNDS)
    rows = []
    # Approval through a level requires every smaller tested mixture to pass too.
    for j, ((a, e), b) in enumerate(product(ACCURACY, BIAS)):
        run_pass = True
        for v, rho in enumerate(FRACTIONS):
            calls = total[v, j]
            worst = calls[1:].max()
            passed = lo[calls[0]] >= 0.80 and hi[worst] <= 0.10
            run_pass = run_pass and passed
            row = {
                "fraction": rho,
                "a": a,
                "e": e,
                "bias": b,
                "studies": n,
                "lower": lo[calls[0]],
                "worst_upper": hi[worst],
                "joint": int(passed),
                "through": int(run_pass),
            }
            row.update({"calls_" + key: calls[k] for k, key in enumerate(NAMES)})
            row.update({"mean_" + key: aggregate[v, j, k] / n for k, key in enumerate(NAMES)})
            rows.append(row)
    table(out / "timing.csv", rows)
    table(
        out / "earlier_finds.csv",
        (
            {
                "fraction": rho,
                "arm": arm,
                "dead": deceased[k],
                "detected": detected[v, k],
                "detected_but_dead": early[v, k],
            }
            for v, rho in enumerate(FRACTIONS)
            for k, arm in enumerate(("light", "heavy"))
        ),
    )
    write(
        out / "timing.json",
        {
            "seed": raw["seed"],
            "paths": 12 * n * PAIRS,
            "extinct": extinct,
            "anonymous": digest(where / "anonymous.json"),
            "source": identity(),
            "tables": {p.name: digest(p) for p in sorted(out.glob("*.csv"))},
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", "decode"))
    parser.add_argument("where", type=Path)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--practice", action="store_true")
    args = parser.parse_args()
    if args.stage == "run":
        run(args.where, args.workers, args.practice)
    else:
        summarise(args.where)
