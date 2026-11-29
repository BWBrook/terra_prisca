"""GEOCARB I: Berner (1991), Am. J. Sci. 291, 339-376, doi:10.2475/ajs.291.4.339.

An isotope mass balance of carbonate (C) and organic (G) carbon in rocks,
stepped forward from 570 Ma in 1-Myr steps. At each age the weathering
feedback f_B(CO2) is solved from eqs (1)-(6) and (11) before the rocks are
advanced by eqs (7)-(10) (p. 344; Berner 1990, p. 1384). RCO2 then follows
from the Table 2 relation between f_B and RCO2.

Ages ``a`` are positive, in Myr before present. Masses are in 1e18 mol,
fluxes in 1e18 mol/Myr, isotope ratios in permil. Readings that the source
leaves open are named in ``Readings``; the defaults are the primary readings
declared on board thread 199 (messages 3904, 3907 and 3924). A run always starts
from an explicit state: the standard start shot once under the primary
readings, a start re-shot under the run's own readings, or Table 1 (GC-R22).
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Callable

import numpy as np
from scipy.optimize import brentq, fsolve

K_WC = 0.00267
K_MC = 0.00133
K_WG = 0.0030
K_MG = 0.0010
C0 = 5000.0
G0 = 1250.0
F_BG0 = 5.0
F_BC0 = 20.0
F_WS0 = 6.7
DELTA_C0 = 1.5
DELTA_G0 = -23.5
ALPHA_OLD = 25.0
ALPHA_RECENT_RANGE = (21.8, 30.0)
DELTA_O0 = 1.0
START_AGE = 570

TABLE3 = {
    570: 5.28, 560: 6.52, 550: 7.24, 540: 10.60, 530: 13.96, 520: 17.82,
    510: 16.16, 500: 14.37, 490: 14.11, 480: 14.00, 470: 14.53, 460: 15.04,
    450: 14.24, 440: 13.43, 430: 12.78, 420: 11.83, 410: 10.68, 400: 9.09,
    390: 8.10, 380: 9.14, 370: 10.11, 360: 9.85, 350: 8.51, 340: 3.54,
    330: 1.78, 320: 1.25, 310: 1.01, 300: 0.90, 290: 0.94, 280: 0.91,
    270: 1.07, 260: 1.26, 250: 1.34, 240: 1.49, 230: 1.66, 220: 2.11,
    210: 2.15, 200: 2.06, 190: 2.02, 180: 2.10, 170: 2.18, 160: 2.25,
    150: 2.15, 140: 1.82, 130: 2.19, 120: 2.20, 110: 2.07, 100: 1.78,
    90: 1.63, 80: 1.58, 70: 1.41, 60: 1.26, 50: 1.27, 40: 1.19,
    30: 1.13, 20: 1.12, 10: 1.02, 0: 0.97,
}

TIME_SCALE_RONOV1976 = (0, 2, 9, 25, 37, 58, 66, 100, 132, 185, 210, 220, 235,
                        255, 280, 320, 345, 360, 376, 400, 435, 490, 515, 545, 570)


def _ramp(a: float, old: float, young: float) -> float:
    """Weight of the younger regime: 0 at age ``old``, 1 at age ``young``."""
    return float(np.clip((old - a) / (old - young), 0.0, 1.0))


def f_E(a: float, pre_plant: float = 0.15, plant: float = 0.75) -> float:
    """Table 2: plant weathering factor; ``plant`` is the 300-130 Ma plateau."""
    if a >= 350:
        return pre_plant
    if a > 300:
        w = _ramp(a, 350, 300)
        return (1 - w) * pre_plant + w * plant
    if a >= 130:
        return plant
    if a > 80:
        w = _ramp(a, 130, 80)
        return (1 - w) * plant + w * 1.0
    return 1.0


def f_C_eq14(a: float, c: float = 0.75) -> float:
    """Eq. (14), literal: C before 150 Ma, rising towards 1 afterwards."""
    if a >= 150:
        return c
    return c + (1 - c) * (1 - np.exp(-0.03 * (150 - a)))


def f_C_table2(a: float, c: float = 0.75) -> float:
    """Table 2(b) as printed: 0.75 + 0.25 exp[-0.03(150 - t)] after 150 Ma."""
    if a >= 150:
        return c
    return c + (1 - c) * np.exp(-0.03 * (150 - a))


def f_R(f_A: float) -> float:
    """Eq. (12)."""
    return 1 + np.log10(f_A)


def law_linear(r):
    return r


def law_root(r):
    return np.sqrt(r)


def law_angiosperm(r, fert: float = 0.4):
    return (2 * r / (1 + r)) ** fert * r ** 0.22


def law_blag(r):
    """BLAG feedback as printed on p. 352, the rejected alternative."""
    lr = np.log(r)
    return 1 + 0.251 * lr + 0.0154 * lr ** 2


def feedback(a: float, r, fert: float = 0.4):
    """Table 2 f_B(CO2) at age ``a``: laws mixed at fixed RCO2 (reading R3a)."""
    if a >= 350:
        return law_linear(r)
    if a > 300:
        w = _ramp(a, 350, 300)
        return (1 - w) * law_linear(r) + w * law_root(r)
    if a >= 130:
        return law_root(r)
    if a > 80:
        w = _ramp(a, 130, 80)
        return (1 - w) * law_root(r) + w * law_angiosperm(r, fert)
    return law_angiosperm(r, fert)


def _invert(law: Callable, fb: float) -> float:
    return brentq(lambda x: law(x) - fb, 1e-8, 1e8, xtol=1e-14, rtol=1e-13)


def rco2(a: float, fb: float, mix: str = "fixed_r", fert: float = 0.4) -> float:
    """RCO2 from f_B. ``mix='fixed_r'`` is R3a; ``'blend_inverse'`` is R3b."""
    if mix == "fixed_r":
        return _invert(lambda x: feedback(a, x, fert), fb)
    if mix != "blend_inverse":
        raise ValueError(mix)
    if a >= 350:
        return fb
    if a > 300:
        w = _ramp(a, 350, 300)
        return (1 - w) * fb + w * fb ** 2
    if a >= 130:
        return fb ** 2
    ang = _invert(lambda x: law_angiosperm(x, fert), fb)
    if a > 80:
        w = _ramp(a, 130, 80)
        return (1 - w) * fb ** 2 + w * ang
    return ang


@dataclass(frozen=True)
class Forcings:
    """Histories supplied by figures: callables of age in Ma."""

    f_A: Callable[[float], float]
    f_D: Callable[[float], float]
    f_G: Callable[[float], float]
    delta_o: Callable[[float], float]


def unit_forcings(delta_o: float = DELTA_O0) -> Forcings:
    one = lambda a: 1.0  # noqa: E731
    return Forcings(one, one, one, lambda a: delta_o)


CHOICES = {
    "alpha": ("R1a", "R1b", "R1c", "R1d", "R1e"),
    "f_C": ("eq14", "table2", "unit"),
    "solve": ("converged", "lagged", "two_pass"),
    "mix": ("fixed_r", "blend_inverse"),
    "forcing_point": ("start", "midpoint"),
}


@dataclass(frozen=True)
class Readings:
    alpha: str = "R1a"            # R1a 25 continued; R1b 21.8; R1c 30.0; R1d ramp 25->21.8; R1e knots
    alpha_knots: tuple[float, ...] | None = None  # R1e: alpha_c at R1E_KNOT_AGES[1:], 120..0 Ma
    f_C: str = "eq14"             # R4a eq14; R4b table2
    pre_plant_f_E: float = 0.15   # R5
    plant_f_E: float = 0.75       # 300-130 Ma plateau; 0.63 is Berner (1990)'s alternative
    f_C_old: float = 0.75
    solve: str = "converged"      # R9a converged; R9b lagged; R9c two_pass
    first_seed: float | None = None  # GC-R30: None starts the finite passes from the exact root
    mix: str = "fixed_r"          # R3a fixed_r; R3b blend_inverse
    fert: float = 0.4
    forcing_point: str = "start"  # R7a start of step; R7b midpoint, converged solver only
    dt: float = 1.0               # R7c 0.1; must divide 570 Myr

    def __post_init__(self):
        for name, allowed in CHOICES.items():
            if getattr(self, name) not in allowed:
                raise ValueError(f"{name}={getattr(self, name)!r} is not one of {allowed}")
        if self.forcing_point == "midpoint" and self.solve != "converged":
            raise ValueError("midpoint forcing is defined only with the converged solver")
        if (self.alpha == "R1e") != (self.alpha_knots is not None):
            raise ValueError("alpha_knots are given with alpha='R1e' and only then")
        if self.alpha_knots is not None and (
                len(self.alpha_knots) != len(R1E_KNOT_AGES) - 1
                or not all(ALPHA_RECENT_RANGE[0] <= k <= ALPHA_RECENT_RANGE[1] for k in self.alpha_knots)):
            raise ValueError(f"alpha_knots must be {len(R1E_KNOT_AGES) - 1} values in {ALPHA_RECENT_RANGE}")
        if self.first_seed is not None and self.solve == "converged":
            raise ValueError("first_seed applies only to the finite-pass solvers")
        n = round(START_AGE / self.dt) if self.dt > 0 else 0
        if n < 1 or abs(n * self.dt - START_AGE) > 1e-9:
            raise ValueError(f"dt={self.dt} does not divide {START_AGE} Myr")

    @property
    def steps(self) -> int:
        return round(START_AGE / self.dt)


R1E_KNOT_AGES = (140, 120, 100, 80, 60, 40, 20, 0)  # R1e (message 3994); 140 Ma fixed at 25.0


def alpha_c(a: float, reading: str = "R1a", knots: tuple[float, ...] | None = None) -> float:
    if a >= 140 or reading == "R1a":
        return ALPHA_OLD
    if reading == "R1e":
        return float(np.interp(a, R1E_KNOT_AGES[::-1], (*knots[::-1], ALPHA_OLD)))
    if reading == "R1b":
        return ALPHA_RECENT_RANGE[0]
    if reading == "R1c":
        return ALPHA_RECENT_RANGE[1]
    if reading == "R1d":
        return ALPHA_RECENT_RANGE[0] + (ALPHA_OLD - ALPHA_RECENT_RANGE[0]) * a / 140
    raise ValueError(reading)


@dataclass(frozen=True)
class State:
    C: float
    G: float
    dC: float
    dG: float


IDENTITY_START = State(C0, G0, DELTA_C0, DELTA_G0)


@dataclass(frozen=True)
class Factors:
    """Every dimensionless factor at one age."""

    f_A: float
    f_D: float
    f_R: float
    f_E: float
    f_G: float
    f_C: float
    delta_o: float
    alpha: float


F_C_RULES = {"eq14": f_C_eq14, "table2": f_C_table2, "unit": lambda a, c: 1.0}


def factors(a: float, forcings: Forcings, readings: Readings) -> Factors:
    fa = forcings.f_A(a)
    return Factors(
        f_A=fa, f_D=forcings.f_D(a), f_R=f_R(fa),
        f_E=f_E(a, readings.pre_plant_f_E, readings.plant_f_E), f_G=forcings.f_G(a),
        f_C=F_C_RULES[readings.f_C](a, readings.f_C_old), delta_o=forcings.delta_o(a),
        alpha=alpha_c(a, readings.alpha, readings.alpha_knots),
    )


@dataclass(frozen=True)
class Fluxes:
    f_B: float
    F_wc: float
    F_mc: float
    F_wg: float
    F_mg: float
    F_bc: float
    F_bg: float
    F_ws: float


def _coefficients(s: State, x: Factors):
    A = x.f_A * x.f_D * x.f_E * K_WC * s.C
    S = x.f_A * x.f_D * x.f_R * x.f_E * F_WS0
    M = x.f_G * x.f_C * K_MC * s.C
    H = x.f_A * x.f_D * x.f_R * K_WG * s.G + x.f_G * K_MG * s.G
    u = (x.delta_o - s.dC) / x.alpha
    v = (x.delta_o - s.dG) / x.alpha
    return A, S, M, H, u, v


def burial(s: State, x: Factors, f_B: float):
    """Eqs (1)-(6) at a given f_B: return (F_wc, F_mc, F_wg, F_mg, F_bc, F_bg)."""
    A, _, M, _, _, _ = _coefficients(s, x)
    F_wc = A * f_B
    F_mc = M
    F_wg = x.f_A * x.f_D * x.f_R * K_WG * s.G
    F_mg = x.f_G * K_MG * s.G
    total = F_wc + F_mc + F_wg + F_mg
    F_bg = (x.delta_o * total - s.dC * (F_wc + F_mc) - s.dG * (F_wg + F_mg)) / x.alpha
    return F_wc, F_mc, F_wg, F_mg, total - F_bg, F_bg


def f_B_closed(s: State, x: Factors) -> float:
    """Eqs (1)-(6) and (11) solved simultaneously for f_B (GC-R2)."""
    A, S, M, H, u, v = _coefficients(s, x)
    return ((1 - u) * M + (1 - v) * H) / (S + u * A)


def f_B_update(s: State, x: Factors, f_B_seed: float) -> float:
    """One pass of Berner's iteration: fluxes at the seed, then eq. (11)."""
    _, S, _, _, _, _ = _coefficients(s, x)
    F_wc, _, _, _, F_bc, _ = burial(s, x, f_B_seed)
    return (F_bc - F_wc) / S


def fluxes(s: State, x: Factors, f_B: float) -> Fluxes:
    F_wc, F_mc, F_wg, F_mg, F_bc, F_bg = burial(s, x, f_B)
    _, S, _, _, _, _ = _coefficients(s, x)
    return Fluxes(f_B, F_wc, F_mc, F_wg, F_mg, F_bc, F_bg, S * f_B)


def advance(s: State, fl: Fluxes, x: Factors, dt: float) -> State:
    """Eqs (7)-(10), forward Euler over ``dt`` Myr of forward time."""
    C = s.C + dt * (fl.F_bc - fl.F_wc - fl.F_mc)
    G = s.G + dt * (fl.F_bg - fl.F_wg - fl.F_mg)
    IC = s.C * s.dC + dt * (x.delta_o * fl.F_bc - s.dC * (fl.F_wc + fl.F_mc))
    IG = s.G * s.dG + dt * ((x.delta_o - x.alpha) * fl.F_bg - s.dG * (fl.F_wg + fl.F_mg))
    return State(C, G, IC / C, IG / G)


@dataclass
class Run:
    ages: np.ndarray
    states: list[State]
    factors: list[Factors]
    fluxes: list[Fluxes]
    rco2: np.ndarray | None

    def series(self, name: str) -> np.ndarray:
        for src in (self.states, self.fluxes, self.factors):
            if name in type(src[0]).__dataclass_fields__:
                return np.array([getattr(o, name) for o in src])
        raise KeyError(name)

    def residuals(self) -> dict[str, float]:
        """GC-R28: the largest |residual| of eqs (1), (2) and (11) at the nodes."""
        e1 = e2 = e11 = 0.0
        for s, x, fl in zip(self.states, self.factors, self.fluxes):
            e1 = max(e1, abs(fl.F_wc + fl.F_mc + fl.F_wg + fl.F_mg - fl.F_bc - fl.F_bg))
            e2 = max(e2, abs(s.dC * (fl.F_wc + fl.F_mc) + s.dG * (fl.F_wg + fl.F_mg)
                             - x.delta_o * fl.F_bc - (x.delta_o - x.alpha) * fl.F_bg))
            e11 = max(e11, abs(fl.F_ws - (fl.F_bc - fl.F_wc)))
        return {"eq1": e1, "eq2": e2, "eq11": e11}

    def failures(self) -> dict[str, np.ndarray]:
        """GC-R21: the ages failing each admissibility condition; empty if admissible."""
        tests = {
            "C<=0": self.series("C") <= 0,
            "G<=0": self.series("G") <= 0,
            "F_bc<0": self.series("F_bc") < 0,
            "F_bg<0": self.series("F_bg") < 0,
            "f_B<=0": ~(self.series("f_B") > 0),
        }
        if self.rco2 is not None:
            tests["RCO2 not invertible"] = ~np.isfinite(self.rco2)
        return {k: self.ages[v] for k, v in tests.items() if v.any()}

    @property
    def admissible(self) -> bool:
        return not self.failures()


@dataclass(frozen=True)
class FactorTable:
    """The prescribed factors at every node (and step midpoint), which no state alters."""

    ages: np.ndarray
    node: list[Factors]
    mid: list[Factors] | None


def factor_table(forcings: Forcings, readings: Readings) -> FactorTable:
    ages = START_AGE - readings.dt * np.arange(readings.steps + 1)
    node = [factors(a, forcings, readings) for a in ages]
    mid = None
    if readings.forcing_point == "midpoint":
        mid = [factors(a - readings.dt / 2, forcings, readings) for a in ages[:-1]]
    return FactorTable(ages, node, mid)


def _rco2_or_nan(a: float, fb: float, readings: Readings) -> float:
    if not fb > 0:
        return np.nan
    try:
        return rco2(a, fb, readings.mix, readings.fert)
    except ValueError:
        return np.nan


def _trajectory(table: FactorTable, readings: Readings, start: State,
                advance_rocks: bool = True, with_rco2: bool = True) -> Run:
    """Berner's loop (p. 344): solve f_B at each node, then advance the rocks.

    The finite-pass controls (R9b, R9c) carry their own unconverged f_B into the
    advance and seed the next node with it. At 570 Ma they start from the exact
    root unless ``first_seed`` is given.
    """
    passes = {"converged": 0, "lagged": 1, "two_pass": 2}[readings.solve]
    n = len(table.ages) - 1
    s, seed = start, readings.first_seed
    states, fls, rs = [], [], []
    for i, (a, x) in enumerate(zip(table.ages, table.node)):
        if passes == 0 or seed is None:
            fb = f_B_closed(s, x)
        else:
            fb = seed
            for _ in range(passes):
                fb = f_B_update(s, x, fb)
        fl = fluxes(s, x, fb)
        states.append(s)
        fls.append(fl)
        if with_rco2:
            rs.append(_rco2_or_nan(a, fb, readings))
        seed = fb
        if i == n or not advance_rocks:
            continue
        if table.mid is not None:
            x = table.mid[i]
            fl = fluxes(s, x, f_B_closed(s, x))
        s = advance(s, fl, x, readings.dt)
    return Run(table.ages, states, list(table.node), fls,
               np.array(rs) if with_rco2 else None)


def run(forcings: Forcings, readings: Readings, start: State) -> Run:
    """Step from 570 Ma to 0 Ma from an explicit start (GC-R22)."""
    return _trajectory(factor_table(forcings, readings), readings, start)


def table1_control(forcings: Forcings, readings: Readings = Readings()) -> Run:
    """GC-R9 control: C, G, delta_c and delta_g held at Table 1 at every age (GC-R23)."""
    return _trajectory(factor_table(forcings, readings), readings, IDENTITY_START,
                       advance_rocks=False)


SHOOT_SEEDS = ((5000.0, 1.5), (3000.0, 1.5), (5800.0, 1.5),
               (5000.0, -3.0), (5000.0, 5.0), (2000.0, 0.0))
SHOOT_TOL = (1e-6, 1e-8)  # |C(0) - C0| in 1e18 mol, |delta_c(0) - delta_c0| in permil


@dataclass(frozen=True)
class Shot:
    """A 570 Ma start adjusted so the run ends on Table 1 (R2a; pp. 344, 351)."""

    start: State
    miss: tuple[float, float]
    failures: dict
    roots: int

    @property
    def ok(self) -> bool:
        return (not self.failures and abs(self.miss[0]) <= SHOOT_TOL[0]
                and abs(self.miss[1]) <= SHOOT_TOL[1])


def shoot(forcings: Forcings, readings: Readings = Readings(),
          target: State = IDENTITY_START) -> Shot:
    """Solve for C(570) and delta_c(570) so the run ends on ``target`` (GC-R21).

    C+G and C*dC+G*dG are conserved, so G and dG at 570 Ma follow from them.
    Roots are sought from ``SHOOT_SEEDS``, stepping rocks and f_B only. A root
    outside the search box, C(570) in (0, C+G) and delta_c(570) in [-10, 10]
    permil, is kept and flagged. Of the exact roots, the admissible one nearest
    Table 1 is returned; if none is admissible, the nearest root comes back
    with its failures, and if there is no root the best attempt comes back
    flagged "no exact root".
    """
    total = target.C + target.G
    iso = target.C * target.dC + target.G * target.dG
    table = factor_table(forcings, readings)

    def start_of(p):
        C, dC = p
        return State(C, total - C, dC, (iso - C * dC) / (total - C))

    def rocks(p):
        return _trajectory(table, readings, start_of(p), with_rco2=False)

    def residual(p):
        e = rocks(p).states[-1]
        return [(e.C - target.C) / target.C, e.dC - target.dC]

    found, attempts = [], []
    for p0 in SHOOT_SEEDS:
        with np.errstate(all="ignore"):
            sol, info, ier, _ = fsolve(residual, p0, full_output=True, xtol=1e-14)
        if not (np.all(np.isfinite(sol)) and sol[0] != total):
            continue
        attempts.append((float(np.sum(np.square(info["fvec"]))), tuple(sol)))
        with np.errstate(all="ignore"):
            tr = rocks(sol)
        e = tr.states[-1]
        miss = (e.C - target.C, e.dC - target.dC)
        if not (abs(miss[0]) <= SHOOT_TOL[0] and abs(miss[1]) <= SHOOT_TOL[1]):
            continue
        if any(abs(sol[0] - f[0][0]) < 1e-3 and abs(sol[1] - f[0][1]) < 1e-6 for f in found):
            continue
        fails = tr.failures()
        if not (0 < sol[0] < total and -10 <= sol[1] <= 10):
            fails["outside search box"] = np.array([START_AGE])
        found.append((tuple(sol), miss, fails))
    if not found:
        if not attempts:
            return Shot(start_of(SHOOT_SEEDS[0]), (np.nan, np.nan),
                        {"no exact root": np.array([])}, 0)
        best = start_of(min(attempts)[1])
        e = rocks((best.C, best.dC)).states[-1]
        return Shot(best, (e.C - target.C, e.dC - target.dC), {"no exact root": np.array([])}, 0)

    def distance(f):
        return ((f[0][0] - target.C) / target.C) ** 2 + (f[0][1] - target.dC) ** 2

    admissible = [f for f in found if not f[2]]
    p, miss, fails = min(admissible or found, key=distance)
    return Shot(start_of(p), miss, fails, len(found))


def forcing_ratio(a: float, forcings: Forcings, readings: Readings = Readings()) -> float:
    """GC-R9 comparator: f_G f_C / (f_A f_D f_R f_E), normalised to today."""
    def raw(age):
        x = factors(age, forcings, readings)
        return x.f_G * x.f_C / (x.f_A * x.f_D * x.f_R * x.f_E)
    return raw(a) / raw(0.0)


def present_day_f_B(alpha: float, f_C: float = 1.0, delta_o: float = DELTA_O0) -> float:
    """Closed-form f_B with Table 1 present values and unit geographic factors."""
    x = Factors(1, 1, 1, 1, 1, f_C, delta_o, alpha)
    return f_B_closed(IDENTITY_START, x)


def table3_rco2(mix: str = "fixed_r", fert: float = 0.4) -> dict[int, float]:
    """RCO2 implied by Table 3 through Table 2, with no model run (GC-R8 score 2)."""
    return {a: rco2(a, fb, mix, fert) for a, fb in TABLE3.items()}


def with_readings(**kw) -> Readings:
    return replace(Readings(), **kw)


def write_table_outputs(out_dir) -> None:
    """Byte-reproducible CSVs that need no digitised forcing."""
    from pathlib import Path

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    rows = ["age_Ma,f_B_table3,f_E,rco2_fixed_r,rco2_blend_inverse"]
    for a in sorted(TABLE3, reverse=True):
        fb = TABLE3[a]
        rows.append(f"{a},{fb:.2f},{f_E(a):.4f},{rco2(a, fb):.4f},"
                    f"{rco2(a, fb, 'blend_inverse'):.4f}")
    (out / "table3_rco2.csv").write_text("\n".join(rows) + "\n", newline="\n")
    rows = ["alpha_c_permil,f_C_today,f_B_today"]
    for alpha in (21.8, 22.5, 25.0, 30.0):
        for fc in (1.0, f_C_eq14(0.0), f_C_table2(0.0)):
            rows.append(f"{alpha:.1f},{fc:.5f},{present_day_f_B(alpha, fc):.4f}")
    (out / "present_day_closure.csv").write_text("\n".join(rows) + "\n", newline="\n")


if __name__ == "__main__":
    write_table_outputs("models/carbon_cycle/fidelity")
