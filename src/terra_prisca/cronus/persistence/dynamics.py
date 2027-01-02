"""The first 2 Myr of the one-realm experiment with scalable exact event sampling."""

import numpy as np
from numba import njit

from ..release.process import COUNT, DELAY, HABITAT, MODELS, QUALITY, REPLAY

HORIZON = 2


def census(rng, size, weak=False):
    """Same shock rule as in the first study. Masks are in low, high dose order."""
    if size % 10 or size <= 0:
        raise ValueError("size must be a positive multiple of ten")
    rate = np.exp(rng.uniform(np.log(0.06), np.log(0.14)))
    weight = rng.lognormal(0, rng.uniform(0.55, 1.05), size)
    weight *= size / weight.sum()
    focal = size // 5
    score = np.log(weight[focal:])
    if weak:
        score += rng.normal(0, 1.75, len(score))
    indices = focal + np.argsort(score, kind="stable")
    victims = np.zeros((2, size), bool)
    victims[0, indices[: size // 2]] = True
    victims[1, indices[-size // 2 :]] = True
    return weight, rate, victims


@njit(cache=True)
def _write(tree, j, w, q, model):
    """Each active slot contributes to three sums. Empty slots have all-zero leaves."""
    tree[0, j] = w
    if w == 0:
        tree[1, j] = tree[2, j] = 0.0
    elif model == COUNT or model == HABITAT or model == REPLAY:
        tree[1, j] = tree[2, j] = 1.0
    else:
        x = np.sqrt(q if model == QUALITY else w)
        tree[1, j], tree[2, j] = x, 1 / x


@njit(cache=True)
def _add_children(tree, j):
    for k in range(3):
        tree[k, j] = tree[k, j * 2] + tree[k, j * 2 + 1]


@njit(cache=True)
def _repair(tree, j):
    while j > 1:
        j //= 2
        _add_children(tree, j)


@njit(cache=True)
def _draw(row, x):
    """Index of a leaf sampled in proportion to its nonnegative contribution."""
    j = 1
    while 2 * j < len(row):
        j *= 2
        if x >= row[j] and row[j + 1] > 0:
            x -= row[j]
            j += 1
    if row[j] <= 0:
        raise ArithmeticError("sampled an empty slot")
    return j


@njit(cache=True)
def totals(model, r, size, n, mass, initial_mass, mp, mm, b, d, year):
    """Factor out the community-wide multipliers of the two sums of hazards."""
    if model == COUNT or model == HABITAT:
        u = np.sqrt(n / size)
        if model == HABITAT:
            u = np.tanh(np.arctanh(np.sqrt(0.5)) + r * (year + 0.5) / 2)
        return b * r / u, d * r * u
    if model == QUALITY:
        x = np.sqrt(size / n)
    elif model == DELAY:  # throughout this 2 Myr experiment
        x = np.sqrt(2 * initial_mass / mass)
    else:
        x = np.sqrt(size / mass)
    return b * r * x / mp, d * r / (x * mm)


@njit(cache=True)
def path(rng, w, rate, killed, model, donor_t, donor_s, capacity):
    """Return focal endpoint abundances and time averages of sqrt(abundance).

    Budding retains the parent's identity. Replay uses the exact event times and
    signs of release but samples the actor uniformly from the living lineages.
    """
    size = len(w)
    focal = size // 5
    if capacity < size or model < 0 or model >= len(MODELS):
        raise ValueError("invalid capacity or mechanism")
    base = 1
    while base < capacity:
        base *= 2
    tree = np.zeros((3, 2 * base))
    marks = np.empty(capacity)
    n = 0
    for i in range(size):
        marks[i] = w[i]
        if not killed[i]:
            _write(tree, base + i, w[i], marks[i], model)
            n += 1
        elif i < focal:
            raise ValueError("focal lineage killed at the boundary")
    if 2 * n != size:
        raise ValueError("not a half-loss")
    for j in range(base - 1, 0, -1):
        _add_children(tree, j)

    start = tree[0, 1]
    mp, mm = np.mean(np.sqrt(w)), np.mean(1 / np.sqrt(w))
    ids, e = size, 0
    times, signs = np.empty(2 * capacity), np.empty(2 * capacity, np.int8)
    # The same clock runs for all surviving founders between two of their own events.
    exposure = np.zeros(focal)
    last = np.zeros(focal)
    clock = 0.0
    for year in range(HORIZON):
        t = float(year)
        while t < year + 1 and n:
            mass = tree[0, 1]
            if not 0 < mass < np.inf:
                raise ArithmeticError("invalid mass")
            if model == REPLAY:
                event = donor_t[e] if e < len(donor_t) else np.inf
            else:
                birth, death = totals(
                    model, rate, size, n, mass, start, mp, mm, tree[1, 1], tree[2, 1], year
                )
                if not 0 < birth + death < np.inf:
                    raise ArithmeticError("invalid hazard")
                event = t + rng.exponential(1 / (birth + death))
            until = min(event, year + 1.0)
            if until <= t:
                raise ArithmeticError("event failed to advance time")
            clock += (until - t) * np.sqrt(size / mass)
            t = until
            if event >= year + 1:
                break
            if model == REPLAY:
                sign = donor_s[e]
            else:
                sign = 1 if rng.random() * (birth + death) < birth else -1
            row = tree[1 if sign == 1 else 2]
            leaf = _draw(row, rng.random() * row[1])
            i = leaf - base
            old = tree[0, leaf]
            if i < focal:
                exposure[i] += np.sqrt(old) * (clock - last[i])
                last[i] = clock
            if sign == 1:
                if ids == capacity:
                    raise OverflowError("increase capacity and regenerate")
                split = rng.uniform(0.2, 0.8)
                marks[ids] = w[rng.integers(0, size)] if model == QUALITY else 1.0
                _write(tree, base + ids, old * split, marks[ids], model)
                _repair(tree, base + ids)
                _write(tree, leaf, old * (1 - split), marks[i], model)
                n += 1
                ids += 1
            elif sign == -1:
                _write(tree, leaf, 0.0, 1.0, model)
                n -= 1
            else:
                raise ValueError("invalid event sign")
            _repair(tree, leaf)
            times[e], signs[e] = t, sign
            e += 1

    leaves = tree[0, base : base + ids]
    if model == REPLAY and e != len(donor_t):
        raise ArithmeticError("incomplete replay")
    if n != np.count_nonzero(leaves) or n != size // 2 + signs[:e].sum():
        raise ArithmeticError("failed population ledger")
    if abs(leaves.sum() - tree[0, 1]) > 1e-9 * size:
        raise ArithmeticError("failed budget ledger")
    exposure += np.sqrt(leaves[:focal]) * (clock - last)
    endpoint = np.zeros(focal)
    if n:
        endpoint[:] = leaves[:focal] * (size / tree[0, 1])
    return endpoint, exposure / HORIZON, times[:e].copy(), signs[:e].copy(), n
