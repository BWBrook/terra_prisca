"""COPSE Tier 3: the forcing table both later codes load as the 5_14 forcings, against Fig. 2 and the archive.

    uv run python -m terra_prisca.carbon_cycle.copse2004_forcing_table

``copse_forcings.mat`` is one git blob (8f3450ab..., 5,878 bytes) in PALEOcopse.jl (4d9b7a6, MIT) and in S. J.
Daines's COPSE (7cd08f4). Daines describes it as data from Bergman's COPSE run, modified to remove missing
entries. These rules were committed before the file was fetched (board thread 201). Since CP-R86 the table is the
reconstruction's default forcing (R11(c)), and Barry approved a public copy (1 December 2026): it is read from
``copse2004.TABLE``, and every case below stays pinned by value to what it meant at the freeze. The rows after the
frozen ones are review checks (CP-R87 to R101), labelled by their CP number.

* Reading. Both loaders read the variable ``copse_forcings`` as columns of age (yr before present), U, D, W and
  E. Reported: the row count, the first and last ages and the age spacing.
* Question 1, the table against Fig. 2 (R11). At the table's ages within 550-0 Ma, table minus the Fig. 2
  forcing the reconstruction uses (``copse2004.forcings``): RMS, mean, the largest absolute difference and its
  age, for each of U, D, W and E. For E and W also the same with the Fig. 2 forcing read k Myr older, k from -2 to
  +2, which places the table's timing against the drawing.
* Question 2, W's plateau (R12, CP-R69). Over 300-116 Ma, the whole Ma inside Fig. 2's flat segment
  (300.5-116.0 Ma): the table's least, greatest and mean W, and the oldest and youngest table ages where W is
  within 1e-4 of its value at 200 Ma, which date the table's own plateau. Declared: the plateau is 0.750 if
  every W over 300-116 Ma rounds to 0.750 at three decimals, 0.744 if every W rounds to 0.744, and neither
  otherwise.
* Question 3, E and W timing on the archive's own states (CP-R74), over 466-350 Ma. Uplift is eliminated
  through oxidative weathering, eq. (22), and silicate weathering predicted by eqs (12)-(16) with the table's
  W and E:
  (0) a control free of U, W, E and CO2: silicate weathering from carbonate weathering by f_T/g_T at each row's
      temperature, and with the temperature of the row one Myr older and one Myr younger;
  (i) the recorded V with W at the row's age; (ii) the V implied by land burial, V(a)E(a+1)/E(a), with W at the
      row's age; (iii) the recorded V with W one Myr older; (iv) both changes.
  For each: RMS against the archived silicate weathering, and the rows outside the bound found by moving each
  input by half its last printed unit. Declared: an E delay in weathering is supported if (ii) beats (i) and
  (iv) beats (iii), each by more than the rounding RMS of silicate weathering (0.0029); a W delay if (iii)
  beats (i) and (iv) beats (ii) by the same margin; otherwise neither is identified.
* Question 4, a code-informed forcing reading, R11(c): the reconstruction under today's defaults with U, D, W
  and E from the table, held through each Myr as R5(a) holds Fig. 2's, against the archive by Tier 2's
  Question 2 statistics, beside today's default. No default changes here.
"""

from __future__ import annotations

import csv
import hashlib
import math
from dataclasses import replace
from functools import cache
from pathlib import Path

import numpy as np

from terra_prisca.carbon_cycle import copse2004 as m
from terra_prisca.carbon_cycle import copse2004_archive as arc
from terra_prisca.carbon_cycle import copse2004_vector as vec

OUT = arc.OUT_DIR / "forcing_table.csv"
FORCINGS = m.TABLE_FORCINGS
# The defaults at the freeze (0f78294), by value: Fig. 2's forcings (R11(a)) and eq. (11) as printed
FREEZE = replace(m.FAITHFUL, anox="quotient", spinup_sun="evolving", isotopes="code", nfix_units="stocks",
                 t_amend="atm", forcing_source="fig2", ocdeg_taper=False, **m.R5A)
WINDOW = (550.0, 0.0)
PLATEAU = (300.0, 116.0)  # the whole Ma inside Fig. 2's flat W, 300.5-116.0 Ma
TIMING = (466.0, 350.0)
SHIFTS = (-2, -1, 0, 1, 2)
SILW_HALF = 0.005  # the archive's half-unit in silicate weathering (1e12 mol/yr); its RMS is 0.005/sqrt(3)


git_blob, columns, load = m.git_blob, m.table_columns, m.forcing_table


def at(t: dict, k: str, ages: np.ndarray) -> np.ndarray:
    return np.interp(ages, t["age"][::-1], t[k][::-1])


def fig2(k: str, ages: np.ndarray) -> np.ndarray:
    return np.array([m.forcings(float(a), FREEZE)[k] for a in ages])


def layout(t: dict) -> list[dict]:
    step = np.diff(t["age"])
    return [row("layout", "rows", "table", len(t["age"])),
            row("layout", "first and last ages", "table", f"{t['age'][0]:g} to {t['age'][-1]:g}", "Ma"),
            row("layout", "age spacing: least, greatest", "table", f"{-step.max():g}, {-step.min():g}", "Myr")]


def against_fig2(t: dict) -> list[dict]:
    sel = (t["age"] <= WINDOW[0]) & (t["age"] >= WINDOW[1])
    ages = t["age"][sel]
    out = []
    for k in FORCINGS:
        d = t[k][sel] - fig2(k, ages)
        i = int(np.argmax(np.abs(d)))
        out += [row("Q1", f"{k}: table minus Fig. 2, RMS", "table", rms(d)),
                row("Q1", f"{k}: table minus Fig. 2, mean", "table", float(d.mean())),
                row("Q1", f"{k}: table minus Fig. 2, largest", "table", float(abs(d[i])), "", f"at {ages[i]:g} Ma")]
    for k in ("E", "W"):
        for s in SHIFTS:
            inside = sel & (t["age"] + s <= 600.0) & (t["age"] + s >= 0.0)
            d = t[k][inside] - fig2(k, t["age"][inside] + s)
            out.append(row("Q1", f"{k}: table minus Fig. 2 read {s:+d} Myr older, RMS", "table", rms(d)))
    return out


def plateau(t: dict) -> list[dict]:
    sel = (t["age"] <= PLATEAU[0]) & (t["age"] >= PLATEAU[1])
    w = t["W"][sel]
    ref = float(at(t, "W", np.array([200.0]))[0])
    held = t["age"][np.abs(t["W"] - ref) <= 1e-4]
    verdict = ("0.750" if np.all(np.round(w, 3) == 0.750) else "0.744" if np.all(np.round(w, 3) == 0.744)
               else "neither")
    return [row("Q2", "W over 300-116 Ma: least, greatest, mean", "table",
                f"{w.min():.5f}, {w.max():.5f}, {w.mean():.5f}"),
            row("Q2", "W: oldest and youngest table ages within 1e-4 of its 200-Ma value", "table",
                f"{held.max():g} to {held.min():g}" if len(held) else "none", "Ma"),
            row("Q2", "W's plateau, by the declared rule", "table", verdict)]


def f_T(tc):
    return np.exp(0.090 * (tc - m.T0_C)) * (1.0 + 0.038 * (tc - m.T0_C)) ** 0.65


def g_T(tc):
    return 1.0 + 0.087 * (tc - m.T0_C)


def silicate(c: dict, v: np.ndarray, w: np.ndarray) -> np.ndarray:
    """Eqs (12)-(16) in the archive's units, uplift from oxidative weathering (eq. 22)."""
    u = c["oxdw"] / (m.K17 / 1e12 * (c["G"] / 1.25) * np.sqrt(c["O2"]))
    vw = np.minimum(v * w, 1.0)
    a = c["CO2"]
    co2 = np.sqrt(a) * (1.0 - vw) + (2.0 * a / (1.0 + a)) ** 0.4 * vw
    return m.K12 / 1e12 * u * f_T(c["T"]) * co2 * (m.K15 + (1.0 - m.K15) * w * v)


HALF = {"O2": 5e-4, "CO2": 5e-4, "T": 5e-3, "V": 5e-4, "G": 5e-3, "oxdw": 5e-3, "carbw": 5e-3}


def bound(fn, c: dict, keys) -> np.ndarray:
    """Half the last printed unit of each input, propagated one at a time and summed, plus silicate's own."""
    base = fn(c)
    total = np.full_like(base, SILW_HALF)
    for k in keys:
        total += np.abs(fn(c | {k: c[k] + HALF[k]}) - base)
    return total


def timing(t: dict, cols: dict[str, np.ndarray]) -> tuple[list[dict], dict[str, float]]:
    age = cols["time_My_"]
    sel = (age <= TIMING[0]) & (age >= TIMING[1])
    c = {k: cols[k][sel] for k in ("O2", "CO2", "T", "V", "G", "oxdw", "carbw", "silw")}
    a = age[sel]
    out = []
    for label, tc in (("same row", c["T"]), ("one Myr older", cols["T"][np.isin(age, a + 1)]),
                      ("one Myr younger", cols["T"][np.isin(age, a - 1)])):
        pred = c["carbw"] * (m.K12 / m.K14) * f_T(tc) / g_T(tc)
        out.append(row("Q3", f"(0) silicate from carbonate weathering, temperature at the {label}, RMS", "table",
                       rms(pred - c["silw"]), "1e12 mol/yr"))
    e0, e1 = at(t, "E", a), at(t, "E", a + 1)
    lag = np.divide(e1, e0, out=np.zeros_like(e0), where=e0 > 0)
    w0, w1 = at(t, "W", a), at(t, "W", a + 1)
    cases = {"(i)": ("recorded V, W at the row's age", 1.0, w0),
             "(ii)": ("V implied by land burial, W at the row's age", lag, w0),
             "(iii)": ("recorded V, W one Myr older", 1.0, w1),
             "(iv)": ("V implied by land burial, W one Myr older", lag, w1)}
    scores = {}
    for key, (label, factor, w) in cases.items():
        def fn(cc, factor=factor, w=w):
            return silicate(cc, cc["V"] * factor, w)
        d = fn(c) - c["silw"]
        scores[key] = rms(d)
        outside = int((np.abs(d) > bound(fn, c, ("O2", "CO2", "T", "V", "G", "oxdw"))).sum())
        out += [row("Q3", f"{key} {label}: RMS against archived silicate weathering", "table", scores[key],
                    "1e12 mol/yr"),
                row("Q3", f"{key} {label}: rows outside rounding", "table", outside, f"of {int(sel.sum())}")]
    return out, scores


def verdict(scores: dict[str, float]) -> str:
    """The declared E and W timing verdict from Question 3's four RMS values."""
    margin = SILW_HALF / math.sqrt(3)
    e = scores["(ii)"] < scores["(i)"] - margin and scores["(iv)"] < scores["(iii)"] - margin
    w = scores["(iii)"] < scores["(i)"] - margin and scores["(iv)"] < scores["(ii)"] - margin
    return {(True, True): "E and W delays both supported", (True, False): "an E delay in weathering is supported",
            (False, True): "a W delay is supported", (False, False): "neither delay identified"}[(e, w)]


def as_reading(r: m.Reading = FREEZE) -> m.Reading:
    """R11(c): U, D, W and E from the table, joined linearly between its whole-Ma rows, on reading r."""
    return replace(r, name=f"{r.name} R11(c)", forcing_source="table")


def against_archive(cols: dict[str, np.ndarray], decimals: dict[str, int], run=m.run) -> list[dict]:
    figs = vec.read_figures()
    rows = arc.agreement(cols, decimals, figs, {"today's default": FREEZE,
                                                "today's default R11(c)": as_reading(FREEZE)}, run=run)
    return [row("Q4", f"{r['column']}, reconstruction minus archive, {r['window']}: RMS", r["case"], r["rms"])
            for r in rows if r.get("column") in KEEP]


KEEP = ("O2", "CO2", "T", "d13C", "d34S", "locb", "mocb", "silw", "carbw", "V", "P", "N", "S", "CAL")  # Q4's columns


def row(item, quantity, case, value, unit="", note=""):
    return {"item": item, "quantity": quantity, "case": case,
            "value": f"{value:.6g}" if isinstance(value, float) else value, "unit": unit, "note": note}


def rms(x) -> float:
    return float(np.sqrt(np.mean(np.square(x))))


def score(t: dict, cols: dict, decimals: dict, run=m.run) -> list[dict]:
    q3, scores = timing(t, cols)
    return (layout(t) + against_fig2(t) + plateau(t) + q3
            + [row("Q3", "E and W timing, by the declared rule", "table", verdict(scores))]
            + against_archive(cols, decimals, run))


# --- Review checks after the scores (CP-R87 to R97), appended below the frozen rows. None is a frozen rule. ---

def r87_r88(t: dict) -> list[dict]:
    """CP-R87: the run of whole ages at which the table's W is exactly 0.750. CP-R88: U and D read at other ages."""
    i = j = int(np.where(t["age"] == 200.0)[0][0])
    while t["W"][i - 1] == 0.75:
        i -= 1
    while t["W"][j + 1] == 0.75:
        j += 1
    out = [row("CP-R87", "W exactly 0.750: whole ages in the run through 200 Ma", "table", j - i + 1, "",
               f"{t['age'][i]:g} to {t['age'][j]:g} Ma, spacing {-np.diff(t['age'][i:j + 1]).max():g} Myr"),
           row("CP-R87", "W at the next older and next younger rows", "table",
               f"{t['W'][i - 1]:g}, {t['W'][j + 1]:g}", "", f"at {t['age'][i - 1]:g} and {t['age'][j + 1]:g} Ma")]
    sel = (t["age"] <= WINDOW[0]) & (t["age"] >= WINDOW[1])
    for k in ("U", "D"):
        for s in SHIFTS:
            inside = sel & (t["age"] + s <= 600.0) & (t["age"] + s >= 0.0)
            d = t[k][inside] - fig2(k, t["age"][inside] + s)
            out.append(row("CP-R88", f"{k}: table minus Fig. 2 read {s:+d} Myr older, RMS", "table", rms(d)))
    return out


def r92(t: dict, cols: dict[str, np.ndarray]) -> list[dict]:
    """CP-R92: in Question 3's window E and W mostly change together; both read half a Myr older, by the frozen
    uplift calculation, as a post-hoc counterexample to reading the four integer cases as one delay."""
    age = cols["time_My_"]
    sel = (age <= TIMING[0]) & (age >= TIMING[1])
    c = {k: cols[k][sel] for k in ("O2", "CO2", "T", "V", "G", "oxdw", "carbw", "silw")}
    a = age[sel]
    both = (at(t, "E", a) != at(t, "E", a + 1)) & (at(t, "W", a) != at(t, "W", a + 1))
    e0, eh = at(t, "E", a), at(t, "E", a + 0.5)
    lag = np.divide(eh, e0, out=np.zeros_like(e0), where=e0 > 0)

    def fn(cc):
        return silicate(cc, cc["V"] * lag, at(t, "W", a + 0.5))
    d = fn(c) - c["silw"]
    outside = int((np.abs(d) > bound(fn, c, ("O2", "CO2", "T", "V", "G", "oxdw"))).sum())
    return [row("CP-R92", "rows where E and W both differ from one Myr older", "table", int(both.sum()), "",
                f"of {int(sel.sum())}"),
            row("CP-R92", "E and W both read half a Myr older: RMS against archived silicate weathering", "table",
                rms(d), "1e12 mol/yr"),
            row("CP-R92", "E and W both read half a Myr older: rows outside rounding", "table", outside,
                f"of {int(sel.sum())}")]


def r93(cols: dict[str, np.ndarray]) -> list[dict]:
    """CP-R93: Question 3's control counted as declared, each input and silicate within half its last digit.

    f_T/g_T rises with temperature, so the corners of the carbonate and temperature intervals bound the prediction.
    """
    age = cols["time_My_"]
    sel = (age <= TIMING[0]) & (age >= TIMING[1])
    carbw, silw = cols["carbw"][sel], cols["silw"][sel]
    out = []
    for label, k in (("same row", 0), ("one Myr older", 1), ("one Myr younger", -1)):
        tc = np.array([cols["T"][age == a + k][0] for a in age[sel]])
        corners = [(carbw + i * HALF["carbw"]) * (m.K12 / m.K14) * f_T(tc + j * HALF["T"]) / g_T(tc + j * HALF["T"])
                   for i in (-1, 1) for j in (-1, 1)]
        lo, hi = np.min(corners, axis=0), np.max(corners, axis=0)
        bad = int(((hi < silw - SILW_HALF) | (lo > silw + SILW_HALF)).sum())
        out.append(row("CP-R93", f"(0) silicate from carbonate weathering, temperature at the {label}: rows outside "
                       "rounding", "archive", bad, f"of {int(sel.sum())}"))
    return out


def forward(cols: dict[str, np.ndarray]) -> tuple[np.ndarray, dict[str, np.ndarray]]:
    age = cols["time_My_"]
    sel = (age <= arc.FORWARD[0]) & (age >= arc.FORWARD[1])
    return age[sel], {k: v[sel] for k, v in cols.items()}


def r94(t: dict, cols: dict[str, np.ndarray]) -> list[dict]:
    """CP-R94: oxidative and pyrite weathering, eq. (22) and its pyrite twin, from the table's U at three ages.

    Neither flux reads E or W. Both rise with the stock and O2, so the corners bound the prediction.
    """
    a, c = forward(cols)
    out = []
    for label, k in (("at the row's age", 0), ("one Myr older", 1), ("one Myr younger", -1)):
        u = at(t, "U", a + k)
        for flux, stock, const, scale in (("oxdw", "G", m.K17, 1e21 / m.G0), ("pyrw", "PYR", m.K21, 1e20 / m.PYR0)):
            def f(st, o, u=u, const=const, scale=scale):
                return const / 1e12 * u * st * scale * np.sqrt(o)
            lo, hi = f(c[stock] - 0.005, c["O2"] - HALF["O2"]), f(c[stock] + 0.005, c["O2"] + HALF["O2"])
            bad = int(((hi < c[flux] - 0.005) | (lo > c[flux] + 0.005)).sum())
            out += [row("CP-R94", f"{flux} from U {label}, the archive's {stock} and O2: RMS against the archive",
                        "table", rms(f(c[stock], c["O2"]) - c[flux]), "1e12 mol/yr"),
                    row("CP-R94", f"{flux} from U {label}: rows outside rounding", "table", bad, f"of {len(a)}")]
    return out


def veg(c: dict) -> np.ndarray:
    """H, the vegetation of eqs (2)-(9) per unit E, from the archive's temperature (C), CO2 and O2 (PAL)."""
    pco2 = m.PCO2_PAL * c["CO2"]
    v_t = np.maximum(1.0 - ((c["T"] - 25.0) / 25.0) ** 2, 0.0)
    v_c = np.maximum((pco2 - m.P_MIN) / (m.P_HALF + pco2 - m.P_MIN), 0.0)
    v_o = np.maximum(1.5 - 0.5 * c["O2"], 0.0)
    ignit = np.maximum(586.2 * c["O2"] / (c["O2"] + m.K16) - 122.102, 0.0)
    return 2.0 * v_o * v_t * v_c * m.KFIRE / (m.KFIRE - 1.0 + ignit)


def weathering(c: dict, u: np.ndarray, w: np.ndarray, v: np.ndarray) -> dict[str, np.ndarray]:
    """Eqs (12)-(16): silicate and carbonate weathering in the archive's units."""
    vw = np.minimum(v * w, 1.0)
    a = c["CO2"]
    co2 = np.sqrt(a) * (1.0 - vw) + (2.0 * a / (1.0 + a)) ** 0.4 * vw
    bio = m.K15 + (1.0 - m.K15) * w * v
    return {"silw": m.K12 / 1e12 * u * f_T(c["T"]) * co2 * bio, "carbw": m.K14 / 1e12 * u * g_T(c["T"]) * co2 * bio}


def misfit(fn, c: dict, keys, observed: np.ndarray, sel: np.ndarray) -> tuple[float, int]:
    """RMS over sel, and the rows outside the bound of each input moved by half its last digit, plus the output's."""
    base = fn(c)
    total = np.full_like(base, 0.005)
    for k in keys:
        total += np.abs(fn(c | {k: c[k] + HALF[k]}) - base)
    d = base - observed
    return rms(d[sel]), int((np.abs(d) > total)[sel].sum())


def r95_r96(t: dict, cols: dict[str, np.ndarray]) -> list[dict]:
    """CP-R95 and R96: weathering and land burial with W and E at other ages, on the archive's states.

    U from the table at the row's age (independently dated, CP-R94). V either as printed or rebuilt as E times H.
    """
    a, c = forward(cols)
    u, w0, w1, e0, e1 = (at(t, k, a + s) for k, s in (("U", 0), ("W", 0), ("W", 1), ("E", 0), ("E", 1)))
    out = []
    win = (a <= 114.0) & (a >= 100.0)
    out.append(row("CP-R95", "114-100 Ma: E least and greatest; rows where W differs from one Myr older", "table",
                   f"{e0[win].min():g}, {e0[win].max():g}; {int((w0 != w1)[win].sum())}", "", f"of {int(win.sum())}"))
    for vlab, keys, vfn in (("V rebuilt as E times H", ("T", "CO2", "O2"), lambda cc: e0 * veg(cc)),
                            ("V as printed", ("T", "CO2", "V"), lambda cc: cc["V"])):
        for wlab, w in (("W at the row's age", w0), ("W one Myr older", w1)):
            for flux in ("silw", "carbw"):
                def fn(cc, w=w, vfn=vfn, flux=flux):
                    return weathering(cc, u, w, vfn(cc))[flux]
                r, bad = misfit(fn, c, keys, c[flux], win)
                out += [row("CP-R95", f"114-100 Ma, {flux}: {vlab}, {wlab}, RMS", "table", r, "1e12 mol/yr"),
                        row("CP-R95", f"114-100 Ma, {flux}: {vlab}, {wlab}, rows outside rounding", "table", bad,
                            f"of {int(win.sum())}")]
    every = np.ones(len(a), bool)
    for elab, e in (("E at the row's age", e0), ("E one Myr older", e1)):
        for flux in ("silw", "carbw"):
            def fn(cc, e=e, flux=flux):
                return weathering(cc, u, w0, e * veg(cc))[flux]
            r, bad = misfit(fn, c, ("T", "CO2", "O2"), c[flux], every)
            out += [row("CP-R96", f"550-0 Ma, {flux}: U and W at the row's age, V = {elab} times H, RMS", "table", r,
                        "1e12 mol/yr"),
                    row("CP-R96", f"550-0 Ma, {flux}: U and W at the row's age, V = {elab} times H, rows outside "
                        "rounding", "table", bad, f"of {len(a)}")]
    h = veg(c)
    cp = np.array([m.cpland(float(x), FREEZE) for x in a])
    changes = e0 != e1
    for src, inferred in (("printed V divided by H", c["V"] / h),
                          ("land burial divided by (4.5/4.35) CP_land phsw H", c["locb"] / (4.5 / 4.35 * cp * c["phsw"] * h))):
        for elab, e in (("at the row's age", e0), ("one Myr older", e1)):
            out.append(row("CP-R96", f"E inferred from {src}, minus the table's E {elab}: RMS where E changes",
                           "table", rms((inferred - e)[changes]), "", f"{int(changes.sum())} rows"))
    v_older = np.array([cols["V"][cols["time_My_"] == x + 1][0] for x in a])
    for blab, v in (("the printed V of the row one Myr older", v_older), ("E one Myr older times H", e1 * h)):
        out.append(row("CP-R96", f"550-0 Ma, land burial from {blab}: RMS against the archive", "table",
                       rms(4.5 / 4.35 * cp * c["phsw"] * v - c["locb"]), "1e12 mol/yr"))
    return out


def r89_r97(cols: dict[str, np.ndarray], decimals: dict[str, int], run=m.run) -> list[dict]:
    """CP-R89: Question 4's two cases over every scored column. CP-R97: E read one Myr older in every rate of the
    integrated model, today's defaults with R3(b) and with R3(e)."""
    figs = vec.read_figures()
    rows = arc.agreement(cols, decimals, figs, {"today's default": FREEZE,
                                                "today's default R11(c)": as_reading(FREEZE)}, run=run)
    get = {(r["case"], r["column"], r["window"]): f"{r['rms']:.6g}" for r in rows if "column" in r}
    out = []
    for window in ("550-0 Ma", "600-551 Ma"):
        for label, columns in (("Q4's 14 columns", KEEP), ("every scored column", tuple(arc.COLUMNS))):
            new = [float(get[("today's default R11(c)", k, window)]) for k in columns]
            old = [float(get[("today's default", k, window)]) for k in columns]
            n = [sum(x < y for x, y in zip(new, old)), sum(x > y for x, y in zip(new, old)),
                 sum(x == y for x, y in zip(new, old))]
            out.append(row("CP-R89", f"R11(c) against the archive, {window}: columns closer, further, equal", label,
                           ", ".join(map(str, n)), "", f"of {len(columns)}"))
    for k in arc.COLUMNS:
        if k not in KEEP:
            for case in ("today's default", "today's default R11(c)"):
                out.append(row("CP-R89", f"{k}, reconstruction minus archive, 550-0 Ma: RMS", case,
                               float(get[(case, k, "550-0 Ma")])))
    sel = (cols["time_My_"] <= arc.FORWARD[0]) & (cols["time_My_"] >= arc.FORWARD[1])
    base = replace(FREEZE, forcing_source="table", ocdeg_taper=True)  # the defaults since CP-R90, by value
    for label, r in (("run 1, R11(c) R17(b), R3(b)", base),
                     ("run 1, R11(c) R17(b), R3(b), E one Myr older", replace(base, e_lag=1)),
                     ("run 1, R11(c) R17(b), R3(e)", replace(base, t_amend="code")),
                     ("run 1, R11(c) R17(b), R3(e), E one Myr older", replace(base, t_amend="code", e_lag=1))):
        o = run(r)
        for k, unit in (("locb", "1e12 mol/yr"), ("O2", "PAL"), ("CO2", "PAL"), ("d34S", "permil")):
            out.append(row("CP-R97", f"{k}, integrated run minus archive, 550-0 Ma: RMS", label,
                           rms((arc.in_archive_units(o, k) - cols[k])[sel]), unit))
    return out


def review(t: dict, cols: dict[str, np.ndarray], decimals: dict[str, int], run=m.run) -> list[dict]:
    return r87_r88(t) + r92(t, cols) + r93(cols) + r94(t, cols) + r95_r96(t, cols) + r89_r97(cols, decimals, run)


def write(rows: list[dict], path: Path = OUT) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, ("item", "quantity", "case", "value", "unit", "note"), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return path


if __name__ == "__main__":
    table, (archive, digits), cached = load(), arc.read(), cache(m.run)
    print(write(score(table, archive, digits, cached) + review(table, archive, digits, cached)))
    raw = m.TABLE.read_bytes()
    print("sha256", hashlib.sha256(raw).hexdigest(), "git blob", git_blob(raw))
