"""Mean-field predictions, used to check the simulator and to say what it means.

Write x = ln(P / P*) for log diversity relative to equilibrium. If every
population held an equal share of the energy, speciation would run at
lam0 * exp(-c x) and extinction at lam0 * exp(+c x), so

    dx/dt = -2 lam0 sinh(c x)

Small departures decay at rate 2 c lam0. The background turnover rate therefore
sets the pace of recovery from mass extinction.

The environment obeys dz/dt = -kappa (1 + g B) z with B = P / K. With the
biosphere at capacity (B = 1) the unstressed state is stable only if g > -1.
Below that, life destabilises its own environment, and richness is held near
B = 1 / |g| by self-inflicted crises rather than by crowding.
"""
from __future__ import annotations

import numpy as np

G_CRIT = -1.0


def return_rate(c: float, lam0: float) -> float:
    """Rate at which log diversity returns to equilibrium, per Myr."""
    return 2.0 * c * lam0


def recovery_curve(x0: float, c: float, lam0: float, t: np.ndarray) -> np.ndarray:
    """Exact solution of dx/dt = -2 lam0 sinh(c x) from x(0) = x0."""
    if c == 0:
        return np.full_like(np.asarray(t, float), x0)
    return 2.0 / c * np.arctanh(np.tanh(c * x0 / 2.0) * np.exp(-2.0 * c * lam0 * np.asarray(t, float)))


def recovery_time(loss: float, c: float, lam0: float, frac: float = 0.9) -> float:
    """Myr to regain `frac` of equilibrium diversity after losing `loss` of it."""
    x0, x1 = np.log(1.0 - loss), np.log(frac)
    if c <= 0 or x0 >= x1:
        return np.inf if c <= 0 else 0.0
    return float(np.log(np.tanh(c * x0 / 2.0) / np.tanh(c * x1 / 2.0)) / (2.0 * c * lam0))
