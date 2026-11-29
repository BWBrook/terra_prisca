"""COPSE: Bergman, Lenton & Watson (2004), Am. J. Sci. 304, 397-437.

Faithful (Tier 1) reconstruction from the paper alone, as proposed on board
thread 201 (message 4058):

* reservoirs and their equations, Table 1; constants, Table 4; the ocean
  fluxes taken from Lenton & Watson (2000a), Table 5; flux functions,
  eqs (1)-(51);
* forcings D, U, E and W from the vector Fig. 2 (``copse2004_vector``), B
  from eq. (1), insolation from Caldeira & Kasting (1992);
* temperature from the Caldeira & Kasting (1992) energy balance, as
  reconstructed in ``terra_prisca.biosphere_lifespan.ck1992``, amended to
  15.0 C today (reading R3);
* start at 600 Ma from the present reservoir sizes, 50 Myr on the 550-Ma
  forcings, then forward to the present with forcings updated every Myr
  (p. 400).

Interpretive choices are fields of ``Reading``; the defaults are the faithful
reconstruction, and each departure from print is named there. Fluxes are in
mol/yr; reservoirs are integrated normalised to Table 1, with time in Myr.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field, replace
from functools import cache

import numpy as np
from scipy.integrate import solve_ivp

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


@dataclass(frozen=True)
class Reading:
    """One reading of the model; the defaults are the faithful reconstruction.

    The R-numbers refer to board message 4058.
    """

    name: str = "faithful"
    anox: str = "printed"           # R1: "printed" 1 - k1 o newp' (Table 5 and p. 412); "quotient" 1 - k1 o / newp'
    t_amend: str = "atm"            # R3: "offset", "atm", "s0" or "greenhouse"
    spinup_sun: str = "held"        # R4: "held" at 550 Ma or "evolving"
    forcing_steps: str = "held"     # R5: "held" within each Myr or "linear"
    # R7: CP_land rises 1 -> 2 between the first two ages and falls back between the last two (Ma).
    # (a) ramps read from Fig. 7B's land burial; (b) a step over GTS 2004's Carboniferous-Permian.
    cpland_ages: tuple[float, float, float, float] = (355.0, 345.0, 290.0, 280.0)
    isotopes: str = "steady"        # R8: "steady" or "sources"
    nfix: str = "printed"           # R9: "printed" squared at any sign, or "clipped"
    db_cap: bool = False            # R10: cap Delta_B at 33 permil
    w_plateau: str = "drawn"        # R12: "drawn" (0.744 in Fig. 2) or "text" (0.75, p. 404)
    b_today: str = "printed"        # R13: "printed" eq. (1), B(0) = 0.997, or "rescaled" to 1 today
    # Table 3 runs
    vci: bool = False               # run 2: eq. (33)
    oxidw_o2: bool = True           # run 3 sets False: eq. (22) and pyrw without sqrt(o)
    fire: bool = True               # run 7 sets False: eq. (9)
    kfire: float = KFIRE            # run 6: 20
    pyrite_o2: bool = True          # run 8 sets False: eq. (34)
    sulfur: bool = True             # run 9 sets False
    aragonite: bool = False         # run 10: eq. (44) in aragonite seas
    j_o2: float = J_O2              # run 11: 0
    ds_o2: bool = False             # run 12: eq. (51)
    forcing_override: tuple = field(default=())  # ((name, value), ...) holds a forcing constant

    def __post_init__(self):
        allowed = {"anox": ("printed", "quotient"), "t_amend": ("offset", "atm", "s0", "greenhouse"),
                   "spinup_sun": ("held", "evolving"), "forcing_steps": ("held", "linear"),
                   "isotopes": ("steady", "sources"), "nfix": ("printed", "clipped"),
                   "w_plateau": ("drawn", "text"), "b_today": ("printed", "rescaled")}
        for k, ok in allowed.items():
            if getattr(self, k) not in ok:
                raise ValueError(f"{k}={getattr(self, k)!r}; expected one of {ok}")


FAITHFUL = Reading()
RUNS = {
    1: FAITHFUL,
    2: replace(FAITHFUL, name="run 2", vci=True),
    3: replace(FAITHFUL, name="run 3", oxidw_o2=False),
    6: replace(FAITHFUL, name="run 6", kfire=20.0),
    7: replace(FAITHFUL, name="run 7", fire=False),
    8: replace(FAITHFUL, name="run 8", pyrite_o2=False),
    9: replace(FAITHFUL, name="run 9", sulfur=False),
    10: replace(FAITHFUL, name="run 10", aragonite=True),
    11: replace(FAITHFUL, name="run 11", j_o2=0.0),
    12: replace(FAITHFUL, name="run 12", ds_o2=True),
}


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


@cache
def _amendment(kind: str) -> float:
    """The constant that brings today's CK92 temperature to 15.0 C under each R3 reading."""
    from scipy.optimize import brentq
    target = T0_C + 273.15
    p = PCO2_PAL * 1e-6
    if kind == "offset":
        return target - _ck_T(ck1992.S0, p)
    if kind == "atm":
        return target - _ck_T(ck1992.S0, p * ATM)
    if kind == "s0":
        return brentq(lambda k: _ck_T(ck1992.S0 * k, p) - target, 0.99, 1.02, xtol=1e-14)
    if kind == "greenhouse":
        return brentq(lambda g: _ck_T(ck1992.S0, p, g) - target, -5.0, 5.0, xtol=1e-12)
    raise ValueError(kind)


def temperature(s: float, a: float, r: Reading = FAITHFUL, guess: float = 288.0) -> float:
    """Global mean surface temperature (K) for insolation s and normalised CO2 a."""
    p = PCO2_PAL * 1e-6 * a
    k = _amendment(r.t_amend)
    if r.t_amend == "offset":
        return _ck_T(s, p, guess=guess - k) + k
    if r.t_amend == "atm":
        return _ck_T(s, p * ATM, guess=guess - k) + k
    if r.t_amend == "s0":
        return _ck_T(s * k, p, guess=guess)
    return _ck_T(s, p, k, guess=guess)


# --- forcings ---

@cache
def _fig2() -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Fig. 2's extracted points, anchored at 1 today (p. 401) and with E and W held to 0-1 (Table 2)."""
    pts = vec.read_fig2()
    out = {}
    for k in ("D", "U", "E", "W"):
        p = pts[k]
        p = np.vstack([p[p[:, 0] > 0.5], [[0.0, 1.0]]])
        a, inv = np.unique(np.round(p[:, 0], 6), return_inverse=True)
        v = np.bincount(inv, weights=p[:, 1]) / np.bincount(inv)
        if k in ("E", "W"):
            v = np.clip(v, 0.0, 1.0)
        out[k] = (a, v)
    return out


def forcing_value(name: str, age: float) -> float:
    a, v = _fig2()[name]
    return float(np.interp(age, a, v))


def b_forcing(age: float) -> float:
    return float(vec.b_formula(age))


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
    f = {k: forcing_value(k, age) for k in ("D", "U", "E", "W")}
    if r.w_plateau == "text":
        w = f["W"]
        f["W"] = w * 0.75 / W_PLATEAU if w <= W_PLATEAU else 0.75 + (w - W_PLATEAU) * 0.25 / (1.0 - W_PLATEAU)
    f["B"] = b_forcing(age) / (b_forcing(0.0) if r.b_today == "rescaled" else 1.0)
    f["I"] = solar(age if sun_age is None else sun_age)
    f["CPland"] = cpland(age, r)
    for k, v in r.forcing_override:
        f[k] = v
    return f


# --- fluxes ---

def present_isotopes(r: Reading = FAITHFUL) -> dict[str, float]:
    """Starting isotope ratios (permil) under reading R8."""
    dA, dS = 0.0, 20.0
    if r.isotopes == "sources":
        return {"A": dA, "C": 1.5, "G": -23.5, "S": dS, "GYP": 18.5, "PYR": -15.7}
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


def fluxes(x: np.ndarray, f: dict, r: Reading = FAITHFUL, age: float = 0.0, T_guess: float = 288.0) -> dict:
    """All fluxes (mol/yr) and diagnostics for normalised state x."""
    p, n, o, a, g, c, s, pyr, gyp, cal = x[:10]
    T = temperature(f["I"], a, r, T_guess)
    Tc = T - 273.15
    # land biota, eqs (2)-(9)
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
    ocdeg = K13 * f["D"] * g
    root_o = math.sqrt(o) if r.oxidw_o2 else 1.0
    oxidw = K17 * f["U"] * g * root_o
    gypw = K22 * gyp * carbw / K14
    pyrw = K21 * f["U"] * pyr * root_o
    phosw = K10 * (2.0 / 12.0 * silw / K12 + 5.0 / 12.0 * carbw / K14 + 5.0 / 12.0 * oxidw / K17)
    # phosphorus to land and sea, land burial, eqs (26)-(29)
    pland = K11 * V * phosw
    psea = (1.0 - K11 * V) * phosw
    locb = K5 * f["CPland"] * pland / (K11 * K10)
    # ocean, Table 5 and eqs (30)-(33)
    newp = 117.0 * min(n * N_CONC0 / 16.0, p * P_CONC0)
    newp_n = newp / NEWP0
    if r.anox == "printed":
        anox = 1.0 - K1 * o * newp_n
    else:
        anox = 1.0 - K1 * o / newp_n if newp_n > 0 else 0.0
    anox = min(max(anox, 0.0), 1.0)
    mocb = K2 * newp_n ** 2
    cp_sea = K_OXIC * K_ANOXIC / ((1.0 - anox) * K_OXIC + anox * K_ANOXIC) if r.vci else CP_SEA0
    mopb = mocb / cp_sea
    monb = mocb / CN_SEA
    excess = (p * P_CONC0 - n * N_CONC0 / 16.0) / (P_CONC0 - N_CONC0 / 16.0)
    nfix = K3 * (max(excess, 0.0) if r.nfix == "clipped" else excess) ** 2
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
            "mgsb": mgsb, "cp_sea": cp_sea, "age": age}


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
    e_o2 = r.j_o2 * (o - 1.0)
    DB = DB0 - 9.0 / math.sqrt(a) + e_o2
    if r.db_cap:
        DB = min(DB, DB0)
    d_mocb = d_mccb - DB
    d_locb = d_a - (DP0 + e_o2)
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
    """Forcings for the Myr from age_hi to age_hi - 1: a function of age (Ma)."""
    if spinup:
        base = forcings(SPINUP_END, r, sun_age=SPINUP_END)
        if r.spinup_sun == "evolving":
            return lambda age: {**base, "I": solar(age)}
        return lambda age: base
    if r.forcing_steps == "held":
        f = forcings(age_hi, r)
        return lambda age: f
    f_hi, f_lo = forcings(age_hi, r), forcings(age_hi - 1, r)
    def interp(age):
        w = age_hi - age
        out = {k: (1 - w) * f_hi[k] + w * f_lo[k] for k in f_hi if k != "I"}
        out["I"] = solar(age)
        return out
    return interp


def run(r: Reading = FAITHFUL, rtol: float = 1e-8, atol: float = 1e-11, method: str = "Radau") -> dict:
    """Integrate 600 -> 0 Ma; returns the state, fluxes and isotopes at each whole Ma."""
    x = initial_state(r)
    ages = np.arange(START, -1, -1)
    rows = []
    T_last = [288.0]

    def record(age, x, f):
        _, F, q = derivatives(x, f, r, age, T_last[0])
        T_last[0] = F["T"]
        rows.append({"age": age, **{k: x[i] for i, k in enumerate(RESERVOIRS)}, **F, **q})

    for age_hi in ages[:-1]:
        fseg = _segment_forcings(int(age_hi), r, spinup=age_hi > SPINUP_END)
        record(float(age_hi), x, fseg(float(age_hi)))

        def rhs(tau, y, fseg=fseg, age_hi=age_hi):
            age = age_hi - tau
            return derivatives(y, fseg(age), r, age, T_last[0])[0]

        sol = solve_ivp(rhs, (0.0, 1.0), x, method=method, rtol=rtol, atol=atol)
        if not sol.success:
            raise RuntimeError(f"{r.name}: integration failed at {age_hi} Ma: {sol.message}")
        x = sol.y[:, -1]
    record(0.0, x, _segment_forcings(1, r, spinup=False)(0.0) if r.forcing_steps == "linear" else forcings(0.0, r))
    keys = rows[0].keys()
    return {k: np.array([row[k] for row in rows]) for k in keys}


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
