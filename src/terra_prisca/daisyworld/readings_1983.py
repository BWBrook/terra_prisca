"""Readings, nulls and numerical hypotheses scored against Watson & Lovelock (1983).

Declared on board thread 203 before any was scored. Each function returns the
up and down sweeps in the form of `wl1983.hysteresis_sweep`: dicts of arrays
keyed lum, a_w, a_b, t_e. The faithful build in `wl1983.py` is not changed.

- faithful: the equilibrium build.
- lifeless (N1): no daisies; area 0, temperature the bare-planet T_e.
- no_contrast (N2): every daisy at the bare-ground albedo 0.5.
- shifted (N3): the faithful curves moved by +-0.05 in L.
- Fig. 2 only: no_cloud (Fig. 1d's parameters) and cloud_local (cloud albedo
  0.8 also in the black daisies' local temperature, eq. 7).
- Fig. 1a hypotheses, each run on every panel:
  - fixed_time: a fixed integration time tau per luminosity step of 0.01;
  - loose: steady state declared when max |da/dt| < eps, steps of 0.01;
  - ramp: luminosity rising continuously at dL/dt = r from the sweep start,
    with no reseeding (and falling at the same rate for the down sweep).
    The rate is fitted to Fig. 1a, so its scores are post hoc.
  - floored ramp, added after Gemini's review (board thread 203, #4437), so post
    hoc as well: the same ramp with each species held at the seed abundance 0.01
    wherever it would otherwise fall below it, the continuous counterpart of the
    paper's reseeding. Without the floor a seed planted at L = 0.6 decays through
    the cold interval and regains the seed abundance only when the per-capita
    growth accumulated after its minimum offsets the loss before it. While the
    population is rare that growth depends almost entirely on L, so the ramp rate
    nearly cancels from the balance and even slow ramps establish late (review
    #4448).
"""

from __future__ import annotations

from dataclasses import replace

import numpy as np
from scipy.integrate import solve_ivp

from .wl1983 import (
    EXPERIMENTS,
    Params,
    derivatives,
    growth_rate,
    hysteresis_sweep,
    lifeless_temperature,
    state,
)

LUM_MIN, LUM_MAX, STEP = 0.5, 1.8, 0.002
SWEEP_START = 0.6  # the faithful build's sweep start; the published axes start at 0.5
SHIFT = 0.05
TAUS = (1.0, 2.0, 5.0, 10.0, 20.0, 50.0, 100.0)
EPSILONS = (1e-2, 3e-3, 1e-3, 3e-4, 1e-4)
RATES = tuple(float(r) for r in np.round(np.geomspace(0.001, 0.05, 15), 6))
COARSE = 0.01
RAMP_STEP = 0.0005  # the ramps are continuous, so they are reported on a finer grid


def _pack(lum, a_w, a_b, p: Params) -> dict:
    lum, a_w, a_b = (np.asarray(v, dtype=float) for v in (lum, a_w, a_b))
    t_e = np.array([state(w, b, L, p)["t_e"] for w, b, L in zip(a_w, a_b, lum)])
    return {"lum": lum, "a_w": a_w, "a_b": a_b, "t_e": t_e}


def faithful(name: str) -> tuple[dict, dict]:
    p = EXPERIMENTS[name]
    up, down = hysteresis_sweep(SWEEP_START, LUM_MAX, STEP, p)
    return _pack(up["lum"], up["a_w"], up["a_b"], p), _pack(down["lum"], down["a_w"], down["a_b"], p)


def lifeless(name: str) -> tuple[dict, dict]:
    p = EXPERIMENTS[name]
    lum = np.round(np.arange(LUM_MIN, LUM_MAX + STEP / 2, STEP), 6)
    zero = np.zeros_like(lum)
    r = {"lum": lum, "a_w": zero, "a_b": zero, "t_e": lifeless_temperature(lum, p)}
    return r, {k: v[::-1] for k, v in r.items()}


def no_contrast(name: str) -> tuple[dict, dict]:
    p = replace(EXPERIMENTS[name], albedo_white=0.5, albedo_black=0.5, cloud_over_black=None)
    up, down = hysteresis_sweep(SWEEP_START, LUM_MAX, STEP, p)
    return _pack(up["lum"], up["a_w"], up["a_b"], p), _pack(down["lum"], down["a_w"], down["a_b"], p)


def shifted(curves: tuple[dict, dict], delta: float) -> tuple[dict, dict]:
    return tuple({**r, "lum": r["lum"] + delta} for r in curves)


def no_cloud(_: str = "fig2_cloud") -> tuple[dict, dict]:
    return faithful("fig1d_both")


def cloud_local(_: str = "fig2_cloud") -> tuple[dict, dict]:
    p = replace(EXPERIMENTS["fig2_cloud"], albedo_black=0.8, cloud_over_black=None)
    up, down = hysteresis_sweep(SWEEP_START, LUM_MAX, STEP, p)
    return _pack(up["lum"], up["a_w"], up["a_b"], p), _pack(down["lum"], down["a_w"], down["a_b"], p)


def _integrate(a: np.ndarray, lum: float, p: Params, t: float) -> np.ndarray:
    sol = solve_ivp(lambda _t, y: derivatives(y, lum, p), (0.0, t), a, method="LSODA", rtol=1e-10, atol=1e-13)
    return np.clip(sol.y[:, -1], 0.0, None)


def _stepped(p: Params, lums: np.ndarray, start: np.ndarray, settle) -> dict:
    present = np.array([p.white, p.black])
    a = start.copy()
    out = []
    for lum in lums:
        a = np.where(present & (a == 0.0), p.seed, a)
        a = settle(a, lum)
        a[a < 1e-6] = 0.0
        out.append(a.copy())
    out = np.array(out)
    return _pack(lums, out[:, 0], out[:, 1], p)


def _stepped_sweeps(name: str, settle) -> tuple[dict, dict]:
    p = EXPERIMENTS[name]
    lums = np.round(np.arange(SWEEP_START, LUM_MAX + COARSE / 2, COARSE), 6)
    up = _stepped(p, lums, np.zeros(2), lambda a, L: settle(a, L, p))
    down = _stepped(p, lums[::-1], np.array([up["a_w"][-1], up["a_b"][-1]]), lambda a, L: settle(a, L, p))
    return up, down


def fixed_time(name: str, tau: float) -> tuple[dict, dict]:
    return _stepped_sweeps(name, lambda a, L, p: _integrate(a, L, p, tau))


def loose(name: str, eps: float, chunk: float = 0.5, t_max: float = 1e4) -> tuple[dict, dict]:
    def settle(a, L, p):
        t = 0.0
        while t < t_max:
            a = _integrate(a, L, p, chunk)
            t += chunk
            if np.max(np.abs(derivatives(a, L, p))) < eps:
                break
        return a
    return _stepped_sweeps(name, settle)


def _ramp(p: Params, y0: np.ndarray, lum0: float, lum1: float, rate: float,
          floor: bool = False) -> tuple[dict, np.ndarray]:
    """Integrate eq. (1) while L moves at `rate`, in log abundance, so that a population
    decaying through a cold interval stays resolved however small it gets and recovers as
    the equations say (review DWP-1, board thread 203). With `floor`, a species at the
    seed abundance does not decline below it. Returns the sweep and the final log
    abundances."""
    present = np.array([p.white, p.black])
    log_seed = np.log(p.seed)
    sign = 1.0 if lum1 > lum0 else -1.0
    lums = np.round(np.arange(lum0, lum1 + sign * RAMP_STEP / 2, sign * RAMP_STEP), 7)
    t_eval = (lums - lum0) / (sign * rate)

    def rhs(t, y):
        a = np.where(present, np.exp(np.minimum(y, 0.0)), 0.0)  # trial stages only ever exceed a = 1
        s = state(a[0], a[1], lum0 + sign * rate * t, p)
        g = s["x"] * growth_rate(np.array([s["t_w"], s["t_b"]]), p) - p.death_rate
        if floor:
            g = np.where((y <= log_seed) & (g < 0.0), 0.0, g)
        return np.where(present, g, 0.0)

    sol = solve_ivp(rhs, (0.0, t_eval[-1]), y0, t_eval=t_eval, method="DOP853", rtol=1e-10, atol=1e-10,
                    max_step=STEP / rate)
    y = np.maximum(sol.y, log_seed) if floor else sol.y
    a = np.where(present[:, None], np.exp(y), 0.0).T
    return _pack(lums, a[:, 0], a[:, 1], p), y[:, -1]


def ramp(name: str, rate: float, floor: bool = False) -> tuple[dict, dict]:
    p = EXPERIMENTS[name]
    y0 = np.full(2, np.log(p.seed))
    up, y_end = _ramp(p, y0, SWEEP_START, LUM_MAX, rate, floor)
    down, _ = _ramp(p, y_end, LUM_MAX, SWEEP_START, rate, floor)
    return up, down


def readings(name: str) -> dict[str, tuple[dict, dict, str]]:
    """Every reading that applies to a panel: name -> (up, down, role)."""
    f = faithful(name)
    out = {"faithful": (*f, "faithful"), "null: lifeless": (*lifeless(name), "null")}
    if name != "fig1a_neutral":
        out["null: no albedo contrast"] = (*no_contrast(name), "null")
    out[f"null: shifted +{SHIFT}"] = (*shifted(f, SHIFT), "null")
    out[f"null: shifted -{SHIFT}"] = (*shifted(f, -SHIFT), "null")
    if name == "fig2_cloud":
        out["reading: no cloud"] = (*no_cloud(), "alternative")
        out["reading: cloud in local temperature"] = (*cloud_local(), "alternative")
    for tau in TAUS:
        out[f"1a hypothesis: fixed time {tau:g}"] = (*fixed_time(name, tau), "hypothesis")
    for eps in EPSILONS:
        out[f"1a hypothesis: loose {eps:g}"] = (*loose(name, eps), "hypothesis")
    for r in RATES:
        out[f"1a hypothesis: ramp {r:g}"] = (*ramp(name, r), "post hoc")
    for r in RATES:
        out[f"1a hypothesis: floored ramp {r:g}"] = (*ramp(name, r, floor=True), "post hoc")
    return out
