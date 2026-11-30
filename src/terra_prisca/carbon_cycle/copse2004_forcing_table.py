"""COPSE Tier 3: the forcing table both later codes load as the 5_14 forcings, against Fig. 2 and the archive.

    uv run python -m terra_prisca.carbon_cycle.copse2004_forcing_table

``copse_forcings.mat`` is one git blob (8f3450ab..., 5,878 bytes) in PALEOcopse.jl (4d9b7a6, MIT) and in S. J.
Daines's COPSE (7cd08f4). Daines describes it as data from Bergman's COPSE run, modified to remove missing
entries. It stays in ``local/``. These rules were committed before the file was fetched (board thread 201).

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
from pathlib import Path

import numpy as np

from terra_prisca.carbon_cycle import copse2004 as m
from terra_prisca.carbon_cycle import copse2004_archive as arc
from terra_prisca.carbon_cycle import copse2004_vector as vec

TABLE = Path("local/sources/copse/copse_forcings.mat")
GIT_BLOB = "8f3450ab7602b0334321e6df630decabd34bf56f"
OUT = arc.OUT_DIR / "forcing_table.csv"
FORCINGS = ("U", "D", "W", "E")
WINDOW = (550.0, 0.0)
PLATEAU = (300.0, 116.0)  # the whole Ma inside Fig. 2's flat W, 300.5-116.0 Ma
TIMING = (466.0, 350.0)
SHIFTS = (-2, -1, 0, 1, 2)
SILW_HALF = 0.005  # the archive's half-unit in silicate weathering (1e12 mol/yr); its RMS is 0.005/sqrt(3)


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()


def load(path: Path = TABLE) -> dict[str, np.ndarray]:
    """The table as ages (Ma, descending) and the four forcings, after checking its git blob hash."""
    from scipy.io import loadmat
    raw = path.read_bytes()
    if git_blob(raw) != GIT_BLOB:
        raise ValueError(f"{path}: not the pinned table")
    return columns(loadmat(path)["copse_forcings"])


def columns(a: np.ndarray) -> dict[str, np.ndarray]:
    a = np.asarray(a, dtype=float)
    order = np.argsort(-a[:, 0])
    t = {"age": a[order, 0] / 1e6}
    for i, k in enumerate(FORCINGS, start=1):
        t[k] = a[order, i]
    return t


def at(t: dict, k: str, ages: np.ndarray) -> np.ndarray:
    return np.interp(ages, t["age"][::-1], t[k][::-1])


def fig2(k: str, ages: np.ndarray) -> np.ndarray:
    return np.array([m.forcings(float(a))[k] for a in ages])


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


def as_reading(t: dict, r: m.Reading = m.FAITHFUL) -> m.Reading:
    """R11(c): U, D, W and E from the table at every whole Ma the model asks for, as a forcing override per age."""
    return replace(r, name=f"{r.name} R11(c)", forcing_table=tuple(
        (float(a), *(float(t[k][i]) for k in FORCINGS)) for i, a in enumerate(t["age"])))


def against_archive(t: dict, cols: dict[str, np.ndarray], decimals: dict[str, int], run=m.run) -> list[dict]:
    figs = vec.read_figures()
    today = replace(m.FAITHFUL, anox="quotient", spinup_sun="evolving", isotopes="code", nfix_units="stocks", t_amend="atm")  # the defaults at the freeze, by value
    rows = arc.agreement(cols, decimals, figs, {"today's default": today,
                                                "today's default R11(c)": as_reading(t, today)}, run=run)
    keep = ("O2", "CO2", "T", "d13C", "d34S", "locb", "mocb", "silw", "carbw", "V", "P", "N", "S", "CAL")
    return [row("Q4", f"{r['column']}, reconstruction minus archive, {r['window']}: RMS", r["case"], r["rms"])
            for r in rows if r.get("column") in keep]


def row(item, quantity, case, value, unit="", note=""):
    return {"item": item, "quantity": quantity, "case": case,
            "value": f"{value:.6g}" if isinstance(value, float) else value, "unit": unit, "note": note}


def rms(x) -> float:
    return float(np.sqrt(np.mean(np.square(x))))


def score(t: dict, cols: dict, decimals: dict, run=m.run) -> list[dict]:
    q3, scores = timing(t, cols)
    return (layout(t) + against_fig2(t) + plateau(t) + q3
            + [row("Q3", "E and W timing, by the declared rule", "table", verdict(scores))]
            + against_archive(t, cols, decimals, run))


def write(rows: list[dict], path: Path = OUT) -> Path:
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, ("item", "quantity", "case", "value", "unit", "note"), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return path


if __name__ == "__main__":
    print(write(score(load(), *arc.read())))
    raw = TABLE.read_bytes()
    print("sha256", hashlib.sha256(raw).hexdigest(), "git blob", git_blob(raw))
