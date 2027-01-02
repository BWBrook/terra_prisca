"""Continuous time, one realm. The lineage index never enters the analyst's data."""

from dataclasses import dataclass

import numpy as np
from numba import njit

N = 240
FOCAL = 48
LOSS = N // 2
BEFORE = 8
AFTER = 16
WINDOW = 2
TARGET = N - LOSS // 2
ARMS = ("rare", "random", "dominant")
MODELS = ("release", "count", "quality", "habitat", "delay", "replay")
RELEASE, COUNT, QUALITY, HABITAT, DELAY, REPLAY = range(len(MODELS))
LIMIT = 4096  # abort the run on overflow, never discard a difficult panel


@dataclass(frozen=True)
class Census:
    """Condition on the pre-crisis census. Older occupants turn over within fixed slots."""

    weight: np.ndarray
    rate: float
    phi: float
    before: np.ndarray  # integrated exposure per lineage and Myr
    victims: np.ndarray  # treatment x killed lineage index
    equal: bool = False


def census(rng, phi, *, shift=False, equal=False, weak=False):
    rate = np.exp(rng.uniform(np.log(0.06), np.log(0.14)))
    sigma = rng.uniform(0.55, 1.05)
    raw = rng.exponential(size=N) if shift else rng.lognormal(0, sigma, N)
    weight = np.ones(N) if equal else raw * (N / raw.sum())

    # First FOCAL slots are an exchangeable sample protected only at t=0.
    choices = np.arange(FOCAL, N)
    priority = np.log(weight[FOCAL:])
    if weak:
        priority += rng.normal(0, 1.75, size=len(choices))
    ordered = choices[np.argsort(priority, kind="stable")]
    victims = np.array([ordered[:LOSS], rng.permutation(choices)[:LOSS], ordered[-LOSS:]])

    # Backwards Poisson replacement. Older occupants get fresh IDs, the same
    # slot exposure and their own preservation random effects. No age cue.
    slots = rng.integers(0, N, rng.poisson(N * BEFORE * rate))
    times = np.sort(rng.uniform(0, BEFORE, len(slots)))
    edges = np.arange(BEFORE + 1)
    occupants = np.arange(N)
    duration = np.zeros((N + len(slots), BEFORE))
    duration[:N] = 1
    for old_id, (slot, time) in enumerate(zip(slots, times, strict=True), N):
        past = np.clip(BEFORE - time - edges[:-1], 0, 1)
        duration[occupants[slot]] -= past
        duration[old_id] = past
        occupants[slot] = old_id
    return Census(
        weight, rate, phi, duration * np.r_[weight, weight[slots]][:, None] ** phi, victims, equal
    )


@dataclass(frozen=True)
class History:
    exposure: np.ndarray  # integral n**phi dt, zero outside each life
    birth: np.ndarray  # time zero for survivors and victims, excludes historical occupants
    death: np.ndarray  # infinity means right censored
    times: np.ndarray  # all post-shock events
    signs: np.ndarray  # +1 bud, -1 death
    actor: np.ndarray  # parent or victim
    immediate: np.ndarray  # initial birth/death hazards for each survivor in ID order


@njit(cache=True)
def _rates(model, rate, n, abundance, mark, mp, mm, freed, year):
    if model == COUNT:
        x = np.sqrt(N / n)
        return rate * x, rate / x
    if model == HABITAT:
        # External, piecewise constant clock following the equal-share fluid path.
        x = np.tanh(np.arctanh(np.sqrt(1 - LOSS / N)) + rate * (year + 0.5) / 2)
        return rate / x, rate * x
    if model == QUALITY:
        abundance = mark * N / n
    if model == DELAY and year < 4:
        # Cancel the unequal dose at the shock, retaining subsequent dynamics.
        abundance *= (1 - freed) / (1 - LOSS / N)
    x = np.sqrt(abundance)
    return rate * x / mp, rate / (mm * x)


@njit(cache=True)
def _evolve(rng, w, rate, phi, killed, model, equal, clock, signs, limit):
    if limit <= N:
        raise ValueError("insufficient event capacity")
    weight = np.empty(limit)
    mark = np.empty(limit)
    weight[:N] = w
    mark[:N] = w
    mp = np.mean(np.sqrt(w))
    mm = np.mean(1 / np.sqrt(w))
    freed = w[killed].sum() / N
    born = np.zeros(limit)
    dead = np.full(limit, np.inf)
    dead[killed] = 0
    alive = np.empty(limit, np.int64)
    ids = np.where(dead[:N] > 0)[0]
    n = len(ids)
    alive[:n] = ids
    initial = np.full((n, 2), np.nan)
    intensity = np.zeros((limit, AFTER))
    times = np.empty(2 * limit)
    events = np.empty(2 * limit, np.int8)
    actors = np.empty(2 * limit, np.int64)
    total_ids, e = N, 0
    exposure = np.empty(limit)
    cumulative = np.empty(2 * limit)
    for year in range(AFTER):
        t = float(year)
        while t < year + 1 and n > 0:
            # Direct method. No tau leap. Only the calendar-dependent rivals
            # change hazards at bin edges. Resampling there is memoryless.
            scale = 0.0
            for j in range(n):
                scale += weight[alive[j]]
            scale = N / scale
            total = 0.0
            for j in range(n):
                i = alive[j]
                a = weight[i] * scale
                exposure[j] = a if phi == 1 else (1.0 if phi == 0 else np.sqrt(a))
                if model == REPLAY:
                    continue
                b, d = _rates(model, rate, n, a, mark[i], mp, mm, freed, year)
                if t == 0:
                    initial[j, 0] = b
                    initial[j, 1] = d
                total += b
                cumulative[2 * j] = total
                total += d
                cumulative[2 * j + 1] = total
            if model == REPLAY:
                next_time = clock[e] if e < len(clock) else np.inf
            else:
                if not (0 < total < np.inf):
                    raise ArithmeticError("nonfinite hazards")
                next_time = t + rng.exponential(1 / total)
            until = min(next_time, year + 1.0)
            if until <= t:
                raise ArithmeticError("event time failed to advance")
            for j in range(n):
                intensity[alive[j], year] += (until - t) * exposure[j]
            t = until
            if next_time >= year + 1:
                break

            if model == REPLAY:
                j = rng.integers(0, n)
                sign = signs[e]
            else:
                k = np.searchsorted(cumulative[: 2 * n], rng.random() * total, side="right")
                if k == 2 * n:
                    raise ArithmeticError("invalid hazard draw")
                j = k // 2
                sign = 1 if k % 2 == 0 else -1
            i = alive[j]
            times[e], events[e], actors[e] = t, sign, i
            e += 1
            if sign == 1:
                if total_ids == limit:
                    raise OverflowError("increase capacity and replay all panels")
                child = total_ids
                born[child] = t
                if equal:
                    weight[child] = 1.0
                else:
                    split = rng.uniform(0.2, 0.8)
                    weight[child] = weight[i] * split
                    weight[i] *= 1 - split
                mark[child] = w[rng.integers(0, N)] if model == QUALITY else 1.0
                alive[n] = child
                n += 1
                total_ids += 1
            else:
                dead[i] = t
                n -= 1
                alive[j] = alive[n]
    # Includes the final death even if the process has gone extinct.
    if n != total_ids - np.isfinite(dead[:total_ids]).sum():
        raise ArithmeticError("lineage ledger mismatch")
    if model == REPLAY and e != len(clock):
        raise ArithmeticError("incomplete replay")
    return (
        intensity[:total_ids].copy(),
        born[:total_ids].copy(),
        dead[:total_ids].copy(),
        times[:e].copy(),
        events[:e].copy(),
        actors[:e].copy(),
        initial,
    )


def evolve(c, arm, model, rng, *, donor=None, limit=LIMIT):
    """Generate a complete history, or reassign events from a specified donor."""
    if c.phi not in (0, 0.5, 1) or model not in range(len(MODELS)):
        raise ValueError("unknown model or detection response")
    if (model == REPLAY) != (donor is not None):
        raise ValueError("only replay requires an event schedule")
    clock = np.empty(0) if donor is None else donor.times
    signs = np.empty(0, np.int8) if donor is None else donor.signs
    return History(
        *_evolve(
            rng, c.weight, c.rate, float(c.phi), c.victims[arm], model, c.equal, clock, signs, limit
        )
    )
