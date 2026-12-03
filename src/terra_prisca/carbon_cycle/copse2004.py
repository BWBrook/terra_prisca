"""COPSE: Bergman, Lenton & Watson (2004), Am. J. Sci. 304, 397-437.

Faithful (Tier 1) reconstruction from the paper alone, as proposed on board
thread 201 (message 4058):

* reservoirs and their equations, Table 1; constants, Table 4; the ocean
  fluxes taken from Lenton & Watson (2000a), Table 5; flux functions,
  eqs (1)-(51);
* forcings D, U, E and W from the 5_14 forcing table that both later
  implementations load (``TABLE``, reading R11(c)), or from the vector Fig. 2
  (``copse2004_vector``, the paper-only reading); B from eq. (1), insolation
  from Caldeira & Kasting (1992);
* temperature from the Caldeira & Kasting (1992) energy balance, as
  reconstructed in ``terra_prisca.biosphere_lifespan.ck1992``, amended to
  15.0 C today (reading R3; the default, R3(e), gives 14.99972 C);
* start at 600 Ma from the present reservoir sizes, 50 Myr on the 550-Ma
  forcings, then forward to the present with the tabulated forcings updated
  every Myr (p. 400), and the Sun, CP_land and B timed within each Myr as the
  archive shows (reading R5).

Interpretive choices are fields of ``Reading``; the defaults are the faithful
reconstruction, and each departure from print is named there. R1's anoxic
fraction is LW1's quotient, not Table 5's product, because only the quotient
reproduces the published runs (CP-R24); run 11 removes the O2 term on land as
well (R15(b), CP-R44); the Sun brightens through the spin-up (R4(b)), as the
archived baseline output shows (CP-R56); the rocks start from the isotope values
both later implementations use (R8(c), CP-R70); nitrogen fixation's deficit
is in moles (R9's units, CP-R82); U, D, W and E come from the 5_14 forcing
table (R11(c), CP-R86); organic carbon degassing tapers below 0.1 PAL of
O2 in every run (R17(b), CP-R90); and the climate takes the later codes' 0.194 K
inside the CK92 iteration, at the CO2 pressure scale the archive implies
(R3(e), CP-R105); and within each Myr the Sun and CP_land follow the solver's
age while B takes the Myr's younger end (R5(c), CP-R120). The R-numbers
are those of board thread 201 (R1-R13 in messages 4058-4060, R14-R16 added in
reply to Codex's review CP-R1 to CP-R23). Fluxes are in mol/yr; reservoirs are
integrated normalised to Table 1, with time in Myr. A run stops where a
reservoir is exhausted and says so (``run``), rather than continuing with
negative stocks.
"""

from __future__ import annotations

import hashlib
import io
import math
from dataclasses import dataclass, field, replace
from functools import cache
from pathlib import Path
from types import MappingProxyType

import numpy as np
from scipy.integrate import solve_ivp
from scipy.io import loadmat

from terra_prisca.biosphere_lifespan import ck1992
from terra_prisca.carbon_cycle import copse2004_vector as vec

# Table 1: present reservoir sizes (mol) and concentrations
P0, N0, O0, A0 = 3.10e15, 4.35e16, 3.70e19, 3.193e18
G0, C0, SO4_0, PYR0, GYP0, CAL0 = 1.25e21, 5.00e21, 4.0e19, 1.8e20, 2.0e20, 1.397e19
P_CONC0, N_CONC0 = 2.2, 30.9  # umol/kg
RESERVOIRS = ("P", "N", "O", "A", "G", "C", "S", "PYR", "GYP", "CAL")
SIZES = np.array([P0, N0, O0, A0, G0, C0, SO4_0, PYR0, GYP0, CAL0])
ISOTOPES = ("A", "G", "C", "S", "PYR", "GYP")
ISO_INDEX = tuple(RESERVOIRS.index(k) for k in ISOTOPES)

# Table 4
K1, K2, K3, K4, K5 = 0.86, 4.50e12, 8.72e12, 4.3e12, 4.50e12
K6, K7, K10, K11 = 0.6e10, 1.5e10, 4.35e10, 0.10345
K12, K13, K14, K15, K16, K17 = 6.65e12, 1.25e12, 13.35e12, 0.15, 3.762, 7.75e12
K21, K22 = 0.53e12, 1.0e12
KFIRE = 100.0

# text and Table 5
NEWP0 = 117.0 * min(N_CONC0 / 16.0, P_CONC0)  # 225.96, Table 5
CP_LAND0, CN_SEA, CP_SEA0 = 1000.0, 37.5, 250.0
K_OXIC, K_ANOXIC = 217.0, 4340.0
PCO2_PAL, P_MIN, P_HALF = 280.0, 10.0, 183.6  # ppm
T0_C = 15.0
PHI = 0.01614
DB0, DP0, J_O2, DS0 = 33.0, 19.0, 5.0, 35.0
ARAGONITE_SEAS = ((335.0, 180.0), (30.0, 0.0))  # run 10, Ma
START, SPINUP_END = 600, 550
DEPLETED = 1e-6  # a reservoir below this fraction of its present size counts as exhausted

# Appendix 2 and Table 6: the Friend feedback (runs 4-5); (c, Ea in J/mol) for eq. (55)
FRIEND = {"Kc": (39.63, 84200.0), "Ko": (19.11, 15200.0), "Vcmax": (33.30, 82000.0), "Vomax": (17.60, 44000.0)}
R_GAS = 8.314  # J mol-1 K-1; "the universal gas constant", value not printed
O2_PPM0 = 210000.0  # o'' today: 21 percent, as eq. (6) gives at o = 1


STEPS = ("older", "continuous", "younger")
# R5's modes that hold U, D, W and E through each Myr, and the timing of the Sun, CP_land and B within it
MODE_STEPS = {"held": ("older", "older", "older"), "staggered": ("continuous", "continuous", "younger")}


@dataclass(frozen=True)
class Reading:
    """One reading of the model; the defaults are the faithful reconstruction.

    The R-numbers refer to board thread 201 (messages 4058-4060 and the reply to Codex's review).
    """

    name: str = "faithful"
    # R1: (a) "printed" 1 - k1 o newp', as Table 5 prints it and p. 412 describes it ("anti-correlated with
    # both newp and atmospheric oxygen"); (b) "quotient" 1 - k1 o / newp' (LW1 eq. 2, LW2 Table 2 eq. 2,
    # COPSE Fig. 1A's signs). The default is (b), a departure from print: it reproduces the published runs
    # and (a) does not, and the paper's nitrogen budget on its own plotted states needs it (thread 201,
    # CP-R24). (a) stays the literal reading; the frozen Tier 1 cases are pinned to it.
    anox: str = "quotient"
    # R3: (a) "offset" +0.76 K, 15.0 less the printed 14.24 C, as declared; (a') "offset_exact", the offset
    # that gives 15.0 C today; (b) "atm", 280 ppm of a 1-atm atmosphere, then +0.754 K, the default at every
    # earlier freeze, where the frozen cases stay pinned to it; (c) "s0"; (d) "greenhouse"; (e) "code", the later
    # codes' 0.194 K inside the iteration, with CO2 at 280 x 1.013e-6 bar per PAL: the default since CP-R105. The
    # 0.194 K is the later codes'; the 1.013 is an effective pressure scale inferred from the archive (CP-R106),
    # which neither code applies. At the archive's CO2, (e) reaches all 601 archived temperatures (CP-R77).
    t_amend: str = "code"
    # R4: (a) "held" at 550 Ma, the literal reading of p. 400; (b) "evolving" from 600 Ma, the default since
    # CP-R56: archive-informed (Tier 2), the frozen Tier 1, Fig. 4 and Tier 2 cases are pinned to (a)
    spinup_sun: str = "evolving"
    # R5, the forcings within each Myr from a to a - 1: (a) "held", every forcing at the older end a, as p. 400
    # reads, the default at every earlier freeze, where the frozen cases stay pinned to it; (b) "linear" between
    # whole Ma; (c) "staggered", the default since CP-R120: U, D, W and E at the older end, the Sun and CP_land at
    # the solver's continuous age, and B at the younger end a - 1. Found on the archive (CP-R111), it transfers to
    # the numbered runs (CP-R121). B as a forcing keeps its labelled age; only the B a Myr applies is the younger.
    forcing_steps: str = "staggered"
    # Switches for review checks (CP-R116): None follows forcing_steps; "older", "continuous" or "younger" times the
    # Sun, CP_land or B otherwise, under (a) or (c)
    sun_step: str | None = None
    cpland_step: str | None = None
    b_step: str | None = None
    e_lag: int = 0  # CP-R97's countercheck: E read this many Myr older in every rate; 0 is R5(a)
    b_lag: float = 0.0  # CP-R116's countercheck: B read this many Myr older (-0.5: half a Myr younger)
    # R7: CP_land rises 1 -> 2 between the first two ages and falls back between the last two (Ma).
    # (a) ramps read from Fig. 7B's land burial; (b) a step over GTS 2004's Carboniferous-Permian.
    cpland_ages: tuple[float, float, float, float] = (355.0, 345.0, 290.0, 280.0)
    # R8: (a) "steady", rocks in isotopic steady state with present burial; (b) "sources"; (c) "code", the seeds
    # both later implementations initialise (PALEOcopse.jl 4d9b7a6, Daines COPSE 7cd08f4; Daines attributes them
    # to COPSE 5_14), the default since CP-R70. The frozen cases pin (a).
    isotopes: str = "code"
    # R9: (a) "printed" squared at any sign; (b) "cutoff", the square switched off in nitrate surplus
    # (LW1 Table 1, F1: fixation only while NO3/16 < PO4)
    nfix: str = "printed"
    # R9's deficit (P - N/16)/(P0 - N0/16): "stocks", P and N as moles (p. 400 defines them so; both later codes
    # compute it so), the default since CP-R82; or "concentrations", Table 1's 2.2 and 30.9 umol/kg, as the frozen
    # cases have it. Production uses concentrations under both.
    nfix_units: str = "stocks"
    db_cap: bool = False            # R10: cap Delta_B at 33 permil
    # R11, U, D, W and E: (c) "table", the 5_14 forcing table both later implementations load (TABLE), joined
    # linearly between its whole-Ma rows: the default since CP-R86; (a) "fig2", Fig. 2's vertices, the paper-only
    # reading and the default at every earlier freeze, where the frozen cases stay pinned to it
    forcing_source: str = "table"
    # R12, a correction to Fig. 2's drawing, so for forcing_source "fig2" only: (a) "drawn" (0.744 in Fig. 2);
    # (b) "text" (0.75, p. 404). The table's plateau is 0.750 as tabulated (CP-R87, R98).
    w_plateau: str = "drawn"
    b_today: str = "printed"        # R13: (a) "printed" eq. (1), B(0) = 0.997; (b) "rescaled" to 1 today
    # R14, run 2: (a) "lw2000" 1 / ((1 - anox)/217 + anox/4340), LW1 eq. (19), with the endmembers the prose of
    # p. 412 assigns and its C:P of about 250 today; (b) "printed" eq. (33), which reverses them
    cp_law: str = "lw2000"
    o2_ppm: str = "linear"          # R16, runs 4-5: o'' = (a) "linear" 210,000 o; (b) "mixing" 1e6 o/(o + k16)
    # Table 3 runs
    vci: bool = False               # run 2: eq. (33) under R14
    oxidw_o2: bool = True           # run 3 sets False: eq. (22) and pyrw without sqrt(o)
    # R17, low-O2 rules in the later code (Tier 3, CP-R78): (a) oxw_halfsat, Daines's run-3 weathering
    # o/(o + halfsat) in place of 1 when oxidw_o2 is False (his 1e-6), a named reading; (b) ocdeg_taper, organic C
    # degassing times min(1, 10 o) below 0.1 PAL, which Daines's code says COPSE 5_14 applies always: the default in
    # every run since CP-R90. False is eq. (11) as printed (p. 408), the default at every earlier freeze.
    oxw_halfsat: float = 0.0
    ocdeg_taper: bool = True
    vegetation: str = "oct"         # runs 4-5: "friend", eqs (52)-(55)
    friend_T: bool = True           # run 5 sets False: T0 (15 C) in eq. (55)
    fire: bool = True               # run 7 sets False: eq. (9)
    kfire: float = KFIRE            # run 6: 20
    pyrite_o2: bool = True          # run 8 sets False: eq. (34)
    sulfur: bool = True             # run 9 sets False
    aragonite: bool = False         # run 10: eq. (44) in aragonite seas
    # R15, run 11: (a) J = 0 in the marine fractionation, eq. (46), as Table 3 says; (b) also in the land
    # term, eq. (49), as the results text reads (p. 427) and the text under eq. (49) gives land plants the
    # marine O2 dependence. Run 11's default is (b) (CP-R31, CP-R44); the frozen cases pin (a).
    j_o2_marine: float = J_O2
    j_o2_land: float = J_O2
    ds_o2: bool = False             # run 12: eq. (51)
    forcing_override: tuple = field(default=())  # ((name, value), ...) holds a forcing constant

    def __post_init__(self):
        allowed = {"anox": ("printed", "quotient"),
                   "t_amend": ("offset", "offset_exact", "atm", "s0", "greenhouse", "code"),
                   "spinup_sun": ("held", "evolving"), "forcing_steps": ("held", "linear", "staggered"),
                   "sun_step": (None, *STEPS), "cpland_step": (None, *STEPS), "b_step": (None, *STEPS),
                   "forcing_source": ("table", "fig2"),
                   "isotopes": ("steady", "sources", "code"), "nfix": ("printed", "cutoff"),
                   "nfix_units": ("stocks", "concentrations"),
                   "w_plateau": ("drawn", "text"), "b_today": ("printed", "rescaled"),
                   "cp_law": ("lw2000", "printed"), "o2_ppm": ("linear", "mixing"),
                   "vegetation": ("oct", "friend")}
        for k, ok in allowed.items():
            if getattr(self, k) not in ok:
                raise ValueError(f"{k}={getattr(self, k)!r}; expected one of {ok}")
        if self.w_plateau == "text" and self.forcing_source == "table":
            raise ValueError("w_plateau='text' (R12(b)) corrects Fig. 2's drawn plateau; the table's is already 0.750")
        if self.forcing_steps == "linear" and {self.sun_step, self.cpland_step, self.b_step} != {None}:
            raise ValueError("R5's switches time the Sun, CP_land and B under R5(a) or R5(c); R5(b) interpolates them")


FAITHFUL = Reading()
# R5(a) and R5(c) by value, switches unset: the frozen and historical cases bind R5(a)
R5A = {"forcing_steps": "held", "sun_step": None, "cpland_step": None, "b_step": None}
R5C = R5A | {"forcing_steps": "staggered"}
RUNS = {
    "1": FAITHFUL,
    "2": replace(FAITHFUL, name="run 2", vci=True),
    "3": replace(FAITHFUL, name="run 3", oxidw_o2=False),
    "2+3": replace(FAITHFUL, name="runs 2+3", vci=True, oxidw_o2=False),  # p. 417, "not shown"
    "4": replace(FAITHFUL, name="run 4", vegetation="friend"),
    "5": replace(FAITHFUL, name="run 5", vegetation="friend", friend_T=False),
    "6": replace(FAITHFUL, name="run 6", kfire=20.0),
    "7": replace(FAITHFUL, name="run 7", fire=False),
    "8": replace(FAITHFUL, name="run 8", pyrite_o2=False),
    "9": replace(FAITHFUL, name="run 9", sulfur=False),
    "10": replace(FAITHFUL, name="run 10", aragonite=True),
    "11": replace(FAITHFUL, name="run 11", j_o2_marine=0.0, j_o2_land=0.0),  # R15(b)
    "12": replace(FAITHFUL, name="run 12", ds_o2=True),
}


def steps(r: Reading) -> dict[str, str] | None:
    """The timing of the Sun, CP_land and B within each Myr: R5's mode, then any switch. None under R5(b)."""
    if r.forcing_steps not in MODE_STEPS:
        return None
    mode = dict(zip(("I", "CPland", "B"), MODE_STEPS[r.forcing_steps]))
    return {k: s if s is not None else mode[k] for k, s in (("I", r.sun_step), ("CPland", r.cpland_step),
                                                            ("B", r.b_step))}


# --- temperature: Caldeira & Kasting (1992), amended to 15.0 C today (R3) ---

def solar(age_ma: float) -> float:
    """CK92 eq. (1) at an age in Ma, W m-2."""
    return ck1992.S0 / (1.0 + ck1992.SUN_COEFF * (age_ma / 1000.0) / ck1992.TAU0_GYR)


def _ck_T(s: float, p_bar: float, gh: float = 0.0, guess: float = 288.0) -> float:
    """CK92 eqs (2)-(5) solved for surface temperature (K) by Newton's method.

    Scalar transcription of ck1992.climate_residual for speed; a test holds the two equal.
    """
    psi = math.log10(p_bar)
    T = guess
    for _ in range(50):
        alb = 1.4891 - 0.0065979 * T + 8.567e-6 * T * T
        teff = ((1.0 - alb) * s / (4.0 * ck1992.SIGMA)) ** 0.25
        dT = (815.17 + 4.895e7 / T ** 2 - 3.9787e5 / T - 6.7084 / psi ** 2 + 73.221 / psi
              - 30882.0 / (T * psi) + gh)
        f = teff + dT - T
        dalb = -0.0065979 + 2 * 8.567e-6 * T
        df = (0.25 * teff * (-dalb) / (1.0 - alb) - 2 * 4.895e7 / T ** 3 + 3.9787e5 / T ** 2
              + 30882.0 / (T * T * psi) - 1.0)
        step = f / df
        T -= step
        if abs(step) < 1e-10:
            return T
    raise RuntimeError(f"CK92 temperature did not converge: s={s}, p={p_bar}")


ATM = 1.01325  # bar per atm
OFFSET_PRINTED = 15.0 - 14.24  # R3(a): 15.0 C less CK92's printed 14.24 C (p. 405)
# R3(e): the later codes' correction (K), and the effective CO2 pressure scale the archive implies (CP-R106)
CODE_TEMPCORRECT, ARCHIVE_P_SCALE = 0.194, 1.013


@cache
def _amendment(kind: str) -> float:
    """The constant of each R3 reading; all but (a) and (e) bring today's temperature to exactly 15.0 C."""
    from scipy.optimize import brentq
    target = T0_C + 273.15
    p = PCO2_PAL * 1e-6
    if kind == "offset":
        return OFFSET_PRINTED
    if kind == "offset_exact":
        return target - _ck_T(ck1992.S0, p)
    if kind == "atm":
        return target - _ck_T(ck1992.S0, p * ATM)
    if kind == "s0":
        return brentq(lambda k: _ck_T(ck1992.S0 * k, p) - target, 0.99, 1.02, xtol=1e-14)
    if kind == "greenhouse":
        return brentq(lambda g: _ck_T(ck1992.S0, p, g) - target, -5.0, 5.0, xtol=1e-12)
    if kind == "code":
        return CODE_TEMPCORRECT
    raise ValueError(kind)


def temperature(s: float, a: float, r: Reading = FAITHFUL, guess: float = 288.0) -> float:
    """Global mean surface temperature (K) for insolation s and normalised CO2 a."""
    p = PCO2_PAL * 1e-6 * a
    k = _amendment(r.t_amend)
    if r.t_amend in ("offset", "offset_exact"):
        return _ck_T(s, p, guess=guess - k) + k
    if r.t_amend == "atm":
        return _ck_T(s, p * ATM, guess=guess - k) + k
    if r.t_amend == "s0":
        return _ck_T(s * k, p, guess=guess)
    if r.t_amend == "code":
        return _ck_T(s, p * ARCHIVE_P_SCALE, k, guess=guess)
    return _ck_T(s, p, k, guess=guess)


# --- forcings ---

MODERN_ANCHOR = (0.0, 1.0)  # p. 401: every forcing is normalised to 1 at the present


@cache
def _fig2() -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Fig. 2's observed points (the CSV) plus the modern anchor, with E and W held to 0-1 (Table 2).

    The curves' last observed points lie at 0.054 Ma (value 1.0005), so the anchor adds the
    normalisation without overriding an observation.
    """
    pts = vec.read_fig2()
    out = {}
    for k in ("D", "U", "E", "W"):
        p = pts[k]
        if p[:, 0].min() <= MODERN_ANCHOR[0]:
            raise ValueError(f"Fig. 2 {k}: an observed point at or after the modern anchor")
        p = np.vstack([p, [MODERN_ANCHOR]])
        a, inv = np.unique(np.round(p[:, 0], 6), return_inverse=True)
        v = np.bincount(inv, weights=p[:, 1]) / np.bincount(inv)
        if k in ("E", "W"):
            v = np.clip(v, 0.0, 1.0)
        out[k] = (a, v)
    return out


def forcing_value(name: str, age: float) -> float:
    a, v = _fig2()[name]
    return float(np.interp(age, a, v))


# R11(c): the forcing table both later implementations load as COPSE 5_14's, copied unmodified from PALEOcopse.jl
# 4d9b7a6 (MIT), with its provenance in models/carbon_cycle/upstream/README.md
TABLE = Path("models/carbon_cycle/upstream/copse_forcings.mat")
TABLE_BLOB = "8f3450ab7602b0334321e6df630decabd34bf56f"
TABLE_FORCINGS = ("U", "D", "W", "E")


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()


def table_columns(a: np.ndarray) -> dict[str, np.ndarray]:
    """Rows of (age in yr before present, U, D, W, E), as ages in Ma, descending, and the four forcings."""
    a = np.asarray(a, dtype=float)
    order = np.argsort(-a[:, 0])
    t = {"age": a[order, 0] / 1e6}
    for i, k in enumerate(TABLE_FORCINGS, start=1):
        t[k] = a[order, i]
    return t


@cache
def _table() -> MappingProxyType:
    """The verified table every run reads, read-only, so no caller can change a later run's forcings (CP-R109)."""
    raw = TABLE.read_bytes()
    if git_blob(raw) != TABLE_BLOB:
        raise ValueError(f"{TABLE}: not the pinned 5_14 forcing table")
    t = table_columns(loadmat(io.BytesIO(raw))["copse_forcings"])
    for v in t.values():
        v.flags.writeable = False
    return MappingProxyType(t)


def forcing_table() -> dict[str, np.ndarray]:
    """The table read as both later loaders read it, after checking its git blob: a copy, free to change."""
    return {k: v.copy() for k, v in _table().items()}


def b_forcing(age: float) -> float:
    return float(vec.b_formula(age))


def b_value(age: float, r: Reading = FAITHFUL) -> float:
    """B under reading R13, read r.b_lag Myr older."""
    return b_forcing(age + r.b_lag) / (b_forcing(0.0) if r.b_today == "rescaled" else 1.0)


def cpland(age: float, r: Reading = FAITHFUL) -> float:
    """CP_land / 1000: doubled over the Permo-Carboniferous (p. 411), with the dates of reading R7."""
    up0, up1, dn0, dn1 = r.cpland_ages
    if age >= up0 or age <= dn1:
        return 1.0
    if age > up1:
        return 1.0 + (up0 - age) / (up0 - up1)
    if age >= dn0:
        return 2.0
    return 1.0 + (age - dn1) / (dn0 - dn1)


R7_STEP = (359.2, 359.2 - 1e-9, 251.0 + 1e-9, 251.0)
W_PLATEAU = 0.744  # Fig. 2, W from 300 to 110 Ma as drawn (R12)


def forcings(age: float, r: Reading = FAITHFUL, sun_age: float | None = None) -> dict[str, float]:
    lag = {"E": r.e_lag}
    if r.forcing_source == "table":
        t = _table()
        f = {k: float(np.interp(age + lag.get(k, 0), t["age"][::-1], t[k][::-1])) for k in TABLE_FORCINGS}
    else:
        f = {k: forcing_value(k, age + lag.get(k, 0)) for k in ("D", "U", "E", "W")}
    if r.w_plateau == "text":
        w = f["W"]
        f["W"] = w * 0.75 / W_PLATEAU if w <= W_PLATEAU else 0.75 + (w - W_PLATEAU) * 0.25 / (1.0 - W_PLATEAU)
    f["B"] = b_value(age, r)
    f["I"] = solar(age if sun_age is None else sun_age)
    f["CPland"] = cpland(age, r)
    f.update(r.forcing_override)
    return f


def controls(r: Reading = FAITHFUL) -> dict[str, Reading]:
    """The nulls of message 4058 (section 3) and CP-R7, each a forcing override on reading r.

    "Held at present" means the reading's own value today: 1 for D, U, E, W and CP_land, B(0) for B
    (0.997 under R13(a)), and I(0) = 1368 W m-2 for insolation, which enters the climate in its own units.
    """
    f550 = forcings(SPINUP_END, r, sun_age=SPINUP_END)
    f0 = forcings(0.0, r)
    base = r.forcing_override

    def held(label, items):
        return replace(r, name=f"{r.name}: {label}", forcing_override=base + tuple(items))

    out = {"held550": held("all forcings held at 550 Ma", f550.items()),
           "unforced": held("all forcings held at present", f0.items()),
           "no_land_biota": held("E = W = 0", (("E", 0.0), ("W", 0.0))),
           "cpland1": held("CP_land = 1", (("CPland", 1.0),))}
    for k in ("D", "U", "E", "W", "B", "I"):
        out[f"present_{k}"] = held(f"{k} held at present", ((k, f0[k]),))
    return out


# --- fluxes ---

def present_isotopes(r: Reading = FAITHFUL) -> dict[str, float]:
    """Starting isotope ratios (permil) under reading R8."""
    dA, dS = 0.0, 20.0
    if r.isotopes == "sources":
        return {"A": dA, "C": 1.5, "G": -23.5, "S": dS, "GYP": 18.5, "PYR": -15.7}
    if r.isotopes == "code":
        return {"A": dA, "C": 1.0, "G": -26.0, "S": dS, "GYP": dS, "PYR": -15.0}
    Tk = T0_C + 273.15
    eq = 9483.0 / Tk - 23.89
    d_mccb = dA + PHI * eq + 15.10 - 4232.0 / Tk
    d_mocb = d_mccb - (DB0 - 9.0)
    d_locb = dA + (PHI - 1.0) * eq - DP0
    return {"A": dA, "C": d_mccb, "G": (K2 * d_mocb + K5 * d_locb) / (K2 + K5),
            "S": dS, "GYP": dS, "PYR": dS - DS0}


def initial_state(r: Reading = FAITHFUL) -> np.ndarray:
    x = np.ones(10)
    if not r.sulfur:
        x[[6, 7, 8]] = 0.0
    d = present_isotopes(r)
    iso = np.array([x[i] * d[k] for i, k in zip(ISO_INDEX, ISOTOPES)])
    return np.concatenate([x, iso])


def anoxic_fraction(o: float, newp_n: float, r: Reading = FAITHFUL) -> float:
    """Table 5's anox under reading R1, held to 0-1."""
    if r.anox == "printed":
        anox = 1.0 - K1 * o * newp_n
    else:
        anox = 1.0 - K1 * o / newp_n if newp_n > 0 else 0.0
    return min(max(anox, 0.0), 1.0)


def nutrient_excess(p: float, n: float, r: Reading = FAITHFUL) -> float:
    """(P - N/16) / (P0 - N0/16) of Table 5's nfix, in the units of reading R9: negative in nitrate surplus."""
    if r.nfix_units == "stocks":
        return (p * P0 - n * N0 / 16.0) / (P0 - N0 / 16.0)
    return (p * P_CONC0 - n * N_CONC0 / 16.0) / (P_CONC0 - N_CONC0 / 16.0)


def nitrogen_fixation(p: float, n: float, r: Reading = FAITHFUL) -> float:
    """Table 5's nfix (mol N/yr) under reading R9."""
    e = nutrient_excess(p, n, r)
    return K3 * (max(e, 0.0) if r.nfix == "cutoff" else e) ** 2


def cp_sea(anox: float, r: Reading = FAITHFUL) -> float:
    """Marine organic C:P burial ratio: constant in the baseline, eq. (33) under reading R14 when r.vci."""
    if not r.vci:
        return CP_SEA0
    if r.cp_law == "lw2000":
        return 1.0 / ((1.0 - anox) / K_OXIC + anox / K_ANOXIC)
    return K_OXIC * K_ANOXIC / ((1.0 - anox) * K_OXIC + anox * K_ANOXIC)


def _friend_raw(Tk: float, a: float, o: float, r: Reading) -> float:
    """Eqs (52), (54) and (55): V'npp at temperature Tk (K), normalised CO2 a and O2 o."""
    k = {name: math.exp(c - ea / (R_GAS * Tk)) for name, (c, ea) in FRIEND.items()}
    a2 = PCO2_PAL * a
    o2 = O2_PPM0 * o if r.o2_ppm == "linear" else 1e6 * o / (o + K16)
    gamma = k["Kc"] / (2.0 * k["Ko"]) * k["Vomax"] / k["Vcmax"] * o2
    return max(k["Vcmax"] * (a2 - gamma) / (a2 + k["Kc"] * (1.0 + o2 / k["Ko"])), 0.0)


def friend_npp(Tk: float, a: float, o: float, r: Reading = FAITHFUL) -> float:
    """Eq. (53) without E: k_normal V'npp, which is 1 at present O2, CO2 and temperature (15 C)."""
    t0 = T0_C + 273.15
    return _friend_raw(Tk if r.friend_T else t0, a, o, r) / _friend_raw(t0, 1.0, 1.0, r)


def fluxes(x: np.ndarray, f: dict, r: Reading = FAITHFUL, age: float = 0.0, T_guess: float = 288.0) -> dict:
    """All fluxes (mol/yr) and diagnostics for normalised state x."""
    p, n, o, a, g, c, s, pyr, gyp, cal = x[:10]
    T = temperature(f["I"], a, r, T_guess)
    Tc = T - 273.15
    # land biota, eqs (2)-(9), or the Friend feedback, eqs (52)-(55)
    if r.vegetation == "friend":
        vnpp = friend_npp(T, a, o, r) * f["E"]
    else:
        pco2 = PCO2_PAL * a
        v_T = max(1.0 - ((Tc - 25.0) / 25.0) ** 2, 0.0)
        v_C = max((pco2 - P_MIN) / (P_HALF + pco2 - P_MIN), 0.0)
        v_O = max(1.5 - 0.5 * o, 0.0)
        vnpp = 2.0 * f["E"] * v_O * v_T * v_C
    o_mix = o / (o + K16)
    ignit = max(586.2 * o_mix - 122.102, 0.0)
    V = vnpp * r.kfire / (r.kfire - 1.0 + ignit) if r.fire else vnpp
    VW = min(V * f["W"], 1.0)
    # weathering, eqs (12)-(25)
    dT = Tc - T0_C
    f_T = math.exp(0.090 * dT) * (1.0 + 0.038 * dT) ** 0.65
    g_T = 1.0 + 0.087 * dT
    co2_resp = math.sqrt(a) * (1.0 - VW) + (2.0 * a / (1.0 + a)) ** 0.4 * VW
    bio = K15 + (1.0 - K15) * f["W"] * V
    silw = K12 * f["U"] * f_T * co2_resp * bio
    carbw = K14 * f["U"] * g_T * co2_resp * bio
    mccb = silw + carbw
    ccdeg = K12 * f["D"] * f["B"] * c
    ocdeg = K13 * f["D"] * g * (min(max(10.0 * o, 0.0), 1.0) if r.ocdeg_taper else 1.0)
    root_o = math.sqrt(o) if r.oxidw_o2 else (o / (o + r.oxw_halfsat) if r.oxw_halfsat > 0 else 1.0)
    oxidw = K17 * f["U"] * g * root_o
    gypw = K22 * gyp * carbw / K14
    pyrw = K21 * f["U"] * pyr * root_o
    phosw = K10 * (2.0 / 12.0 * silw / K12 + 5.0 / 12.0 * carbw / K14 + 5.0 / 12.0 * oxidw / K17)
    # phosphorus to land and sea, land burial, eqs (26)-(29)
    pland = K11 * V * phosw
    psea = (1.0 - K11 * V) * phosw
    locb = K5 * f["CPland"] * pland / (K11 * K10)
    # ocean, Table 5 and eqs (30)-(33)
    newp = 117.0 * min(n * N_CONC0 / 16.0, p * P_CONC0)  # umol C/kg (LW1 eq. 1); Table 5 prints mol/kg/yr
    newp_n = newp / NEWP0
    anox = anoxic_fraction(o, newp_n, r)
    mocb = K2 * newp_n ** 2
    cp = cp_sea(anox, r)
    mopb = mocb / cp
    monb = mocb / CN_SEA
    excess = nutrient_excess(p, n, r)
    nfix = nitrogen_fixation(p, n, r)
    denit = K4 * (1.0 + anox / (1.0 - K1))
    fepb = K6 * (1.0 - anox) / K1
    capb = K7 * newp_n ** 2
    # sulfur burial, eqs (35)-(36)
    mpsb = K21 * s * mocb / K2 * (1.0 / o if r.pyrite_o2 else 1.0)
    mgsb = K22 * s * cal
    return {"T": T, "V": V, "vnpp": vnpp, "anox": anox, "newp": newp, "silw": silw, "carbw": carbw,
            "mccb": mccb, "ccdeg": ccdeg, "ocdeg": ocdeg, "oxidw": oxidw, "gypw": gypw, "pyrw": pyrw,
            "phosw": phosw, "pland": pland, "psea": psea, "locb": locb, "mocb": mocb, "mopb": mopb,
            "monb": monb, "nfix": nfix, "denit": denit, "fepb": fepb, "capb": capb, "mpsb": mpsb,
            "mgsb": mgsb, "cp_sea": cp, "excess": excess, "age": age}


def isotope_terms(x: np.ndarray, F: dict, r: Reading = FAITHFUL) -> dict:
    """Isotope ratios of the reservoirs and the fractionated fluxes, eqs (37)-(51)."""
    def ratio(i):
        return x[10 + i] / x[ISO_INDEX[i]] if x[ISO_INDEX[i]] > 0 else 0.0
    dA, dG, dC, dS, dPYR, dGYP = (ratio(i) for i in range(6))
    o, a = x[2], x[3]
    Tk = F["T"]
    eq = 9483.0 / Tk - 23.89
    d_o = dA + PHI * eq
    d_a = dA + (PHI - 1.0) * eq
    arag = r.aragonite and any(young <= F["age"] <= old for old, young in ARAGONITE_SEAS)
    d_mccb = d_o + (16.90 if arag else 15.10) - 4232.0 / Tk
    DB = DB0 - 9.0 / math.sqrt(a) + r.j_o2_marine * (o - 1.0)
    if r.db_cap:
        DB = min(DB, DB0)
    d_mocb = d_mccb - DB
    d_locb = d_a - (DP0 + r.j_o2_land * (o - 1.0))
    DS = DS0 * o if r.ds_o2 else DS0
    return {"dA": dA, "dG": dG, "dC": dC, "dS": dS, "dPYR": dPYR, "dGYP": dGYP, "d_o": d_o, "d_a": d_a,
            "d_mccb": d_mccb, "d_mocb": d_mocb, "d_locb": d_locb, "DB": DB, "d_mpsb": dS - DS}


def derivatives(x: np.ndarray, f: dict, r: Reading = FAITHFUL, age: float = 0.0, T_guess: float = 288.0):
    """d(state)/dt in normalised units per Myr, with the fluxes."""
    F = fluxes(x, f, r, age, T_guess)
    q = isotope_terms(x, F, r)
    dP = F["psea"] - F["mopb"] - F["fepb"] - F["capb"]
    dN = F["nfix"] - F["denit"] - F["monb"]
    dO = F["locb"] + F["mocb"] - F["oxidw"] - F["ocdeg"] + 2.0 * F["mpsb"] - 2.0 * F["pyrw"]
    dA = F["oxidw"] + F["ocdeg"] + F["carbw"] + F["ccdeg"] - F["locb"] - F["mocb"] - F["mccb"]
    dG = F["locb"] + F["mocb"] - F["oxidw"] - F["ocdeg"]
    dC = F["mccb"] - F["carbw"] - F["ccdeg"]
    dS = F["gypw"] + F["pyrw"] - F["mgsb"] - F["mpsb"]
    dPYR = F["mpsb"] - F["pyrw"]
    dGYP = F["mgsb"] - F["gypw"]
    dCAL = F["silw"] + F["carbw"] + F["gypw"] - F["mccb"] - F["mgsb"]
    iA = ((F["oxidw"] + F["ocdeg"]) * q["dG"] + (F["carbw"] + F["ccdeg"]) * q["dC"]
          - F["locb"] * q["d_locb"] - F["mocb"] * q["d_mocb"] - F["mccb"] * q["d_mccb"])
    iG = F["locb"] * q["d_locb"] + F["mocb"] * q["d_mocb"] - (F["oxidw"] + F["ocdeg"]) * q["dG"]
    iC = F["mccb"] * q["d_mccb"] - (F["carbw"] + F["ccdeg"]) * q["dC"]
    iS = F["gypw"] * q["dGYP"] + F["pyrw"] * q["dPYR"] - F["mgsb"] * q["dS"] - F["mpsb"] * q["d_mpsb"]
    iPYR = F["mpsb"] * q["d_mpsb"] - F["pyrw"] * q["dPYR"]
    iGYP = F["mgsb"] * q["dS"] - F["gypw"] * q["dGYP"]
    raw = np.array([dP, dN, dO, dA, dG, dC, dS, dPYR, dGYP, dCAL, iA, iG, iC, iS, iPYR, iGYP])
    scale = np.concatenate([SIZES, SIZES[list(ISO_INDEX)]])
    return raw * 1e6 / scale, F, q


def _segment_forcings(age_hi: int, r: Reading, spinup: bool):
    """Forcings for the Myr from age_hi to age_hi - 1: a function of age (Ma).

    Under R5(a) the whole Myr takes the forcings of its older end, age_hi; under R5(c) the Sun and CP_land follow
    the solver's age and B takes the younger end, age_hi - 1 (``steps``). Overrides apply last, after the
    within-step selection, so a held forcing is what the integrator actually uses (CP-R6).
    """
    if spinup:
        base = forcings(SPINUP_END, r, sun_age=SPINUP_END)
        fn = (lambda age: {**base, "I": solar(age)}) if r.spinup_sun == "evolving" else (lambda age: base)
    elif r.forcing_steps in MODE_STEPS:
        f = forcings(age_hi, r)
        formula = {"I": solar, "CPland": lambda a: cpland(a, r), "B": lambda a: b_value(a, r)}
        when = {"continuous": lambda age: age, "younger": lambda age: age_hi - 1}
        timed = [(k, when[step]) for k, step in steps(r).items() if step != "older"]

        def fn(age):
            return {**f, **{k: formula[k](at(age)) for k, at in timed}} if timed else f
    else:
        f_hi, f_lo = forcings(age_hi, r), forcings(age_hi - 1, r)

        def fn(age):
            w = age_hi - age
            out = {k: (1 - w) * f_hi[k] + w * f_lo[k] for k in f_hi if k != "I"}
            out["I"] = solar(age)
            return out
    if not r.forcing_override:
        return fn
    held = dict(r.forcing_override)
    return lambda age: {**fn(age), **held}


def run(r: Reading = FAITHFUL, rtol: float = 1e-8, atol: float = 1e-11, method: str = "Radau") -> dict:
    """Integrate 600 -> 0 Ma; returns the state, fluxes and isotopes at each whole Ma.

    ``out["depleted"]`` is None for a completed run. If a reservoir that started positive falls to
    DEPLETED of its present size, the run stops there (CP-R1): the arrays end at the last whole Ma
    before it, and ``out["depleted"]`` gives the age, the reservoir and the state at that point.
    Every later age is missing from the run, not scored.
    """
    x = initial_state(r)
    live = [i for i in range(10) if x[i] > 0]
    ages = np.arange(START, -1, -1)
    rows = []
    T_last = [288.0]

    def record(age, x, f):
        _, F, q = derivatives(x, f, r, age, T_last[0])
        T_last[0] = F["T"]
        rows.append({"age": age, **{k: x[i] for i, k in enumerate(RESERVOIRS)}, **F, **q})

    def exhausted(tau, y):
        return min(y[i] for i in live) - DEPLETED
    exhausted.terminal, exhausted.direction = True, -1

    depleted = None
    for age_hi in ages[:-1]:
        fseg = _segment_forcings(int(age_hi), r, spinup=age_hi > SPINUP_END)
        record(float(age_hi), x, fseg(float(age_hi)))

        def rhs(tau, y, fseg=fseg, age_hi=age_hi):
            age = age_hi - tau
            return derivatives(y, fseg(age), r, age, T_last[0])[0]

        sol = solve_ivp(rhs, (0.0, 1.0), x, method=method, rtol=rtol, atol=atol, events=exhausted)
        if not sol.success:
            raise RuntimeError(f"{r.name}: integration failed at {age_hi} Ma: {sol.message}")
        if sol.status == 1:
            y = sol.y_events[0][0]
            i = min(live, key=lambda j: y[j])
            depleted = {"age": float(age_hi - sol.t_events[0][0]), "reservoir": RESERVOIRS[i],
                        "state": {k: float(y[j]) for j, k in enumerate(RESERVOIRS)}}
            break
        x = sol.y[:, -1]
    else:
        record(0.0, x, _record_forcings(0.0, r))
    keys = rows[0].keys()
    out = {k: np.array([row[k] for row in rows]) for k in keys}
    out["depleted"] = depleted
    return out


def drift(out: dict, r: Reading, age: int = SPINUP_END) -> dict[str, float]:
    """Relative rate of change (per Myr) of each reservoir at a recorded whole-Ma age (CP-R10).

    At 550 Ma this measures how far the 50-Myr spin-up is from a steady state on the 550-Ma forcings. ``r`` must be
    the reading the run was made with: the rates are recomputed from its equations (CP-R137).
    """
    i = int(np.where(out["age"] == age)[0][0])
    x = np.array([out[k][i] for k in RESERVOIRS])
    iso = np.array([x[RESERVOIRS.index(k)] * out[f"d{k}"][i] for k in ISOTOPES])
    f = _record_forcings(float(age), r)
    d, _, _ = derivatives(np.concatenate([x, iso]), f, r, float(age), float(out["T"][i]))
    return {k: float(d[j] / x[j]) for j, k in enumerate(RESERVOIRS) if x[j] > 0}


def _record_forcings(age: float, r: Reading) -> dict[str, float]:
    """The forcings a recorded whole Ma is reported with, by ``run``, ``drift`` and ``archived_fluxes`` alike: those
    of the Myr it starts, so under R5(c) B(age - 1); and at 0 Ma, which starts no Myr, those of its own age (CP-R128).
    Only for the whole Ma a run records: an age between them belongs to a Myr this rule does not describe (CP-R143)."""
    if age != round(age) or not 0 <= age <= START:
        raise ValueError(f"{age} Ma is not a recorded whole Ma")
    if age > 0:
        return _segment_forcings(int(age), r, spinup=age > SPINUP_END)(float(age))
    return _segment_forcings(1, r, spinup=False)(0.0) if r.forcing_steps == "linear" else forcings(0.0, r)


def archived_fluxes(out: dict, r: Reading) -> dict:
    """A run read out as the archived output reports it (CP-R96, R113): at each whole Ma the fluxes from the recorded
    state with plant evolution E one Myr older, and the vegetation column V with E of its own age. A readout only:
    the rates that advanced the reservoirs are unchanged.

    ``r`` must be the reading the run was made with: the fluxes are recomputed from its equations (CP-R126). The E
    one Myr older is the run's own forcing history read at the row's age + 1: the 5_14 table by default, Fig. 2 under
    R11(a) (CP-R142). That is the archive's convention, so a run integrated with ``e_lag`` is refused rather than
    shifted twice (CP-R127)."""
    if r.e_lag:
        raise ValueError("archived_fluxes reads E at the row's age + 1, as the archive reports it; e_lag shifts E already")
    keep = ("V", "vnpp", "T", "age")
    rows = []
    for i, age in enumerate(out["age"]):
        x = np.array([out[k][i] for k in RESERVOIRS])
        f = _record_forcings(float(age), r)
        if "E" not in dict(r.forcing_override):
            f = {**f, "E": forcings(float(age) + 1.0, r)["E"]}
        rows.append(fluxes(x, f, r, float(age), float(out["T"][i])))
    read = {k: np.array([row[k] for row in rows]) for k in rows[0] if k not in keep}
    return {**out, **read}


def steady_state_residuals(r: Reading = FAITHFUL) -> dict[str, float]:
    """Relative d(reservoir)/dt at the present state with present forcings: zero if Tables 1, 4, 5 close."""
    x = initial_state(r)
    f = forcings(0.0, r)
    f.update({"D": 1.0, "U": 1.0, "E": 1.0, "W": 1.0, "B": 1.0, "I": ck1992.S0, "CPland": 1.0})
    d, _, _ = derivatives(x, f, r)
    return {k: float(d[i]) for i, k in enumerate(RESERVOIRS)} | {
        f"d{k}": float(d[10 + i] - x[10 + i] / x[ISO_INDEX[i]] * d[ISO_INDEX[i]]) if x[ISO_INDEX[i]] else 0.0
        for i, k in enumerate(ISOTOPES)}


if __name__ == "__main__":
    import time
    t0 = time.time()
    out = run()
    print(f"{time.time() - t0:.1f} s")
    for age in (600, 550, 500, 400, 300, 200, 100, 0):
        i = int(np.where(out["age"] == age)[0][0])
        print(age, {k: round(float(out[k][i]), 3) for k in ("O", "A", "T", "d_mccb", "dS", "anox", "V")})
