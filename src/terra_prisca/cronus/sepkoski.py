"""Sepkoski's (2002) marine genus compendium as a binned range table.

Source: the CRAN package `sepkoski` 0.0.1 (Jones 2022, GPL >= 3), a port of the
compendium with ages updated to the 2022 International Chronostratigraphic Chart.
`fetch` downloads it to the gitignored local/; the raw compendium is not redistributed here.
"""
from __future__ import annotations

import hashlib
import io
import tarfile
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

URL = "https://cran.r-project.org/src/contrib/sepkoski_0.0.1.tar.gz"
SHA256 = "5a502e39f298296d3d9efca2601b7a7922ae579974ee324000a5d5f3178da1cb"
START, END = 485.4, 2.58  # base Ordovician to base Pleistocene
# Stage bases inside units the compendium mostly reports whole (Guadalupian, Upper Miocene).
UNRESOLVED_BASES = (266.9, 264.28, 7.246)


def fetch(dest="local/sources/cronus") -> Path:
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    out = dest / "sepkoski_0.0.1.tar.gz"
    if not out.exists():
        out.write_bytes(urllib.request.urlopen(URL, timeout=60).read())
    if hashlib.sha256(out.read_bytes()).hexdigest() != SHA256:
        raise ValueError(f"{out} does not match the expected checksum")
    return out


def _read(tar_path, name):
    import rdata

    with tarfile.open(tar_path) as tar:
        blob = tar.extractfile(f"sepkoski/data/{name}.rda").read()
    return rdata.conversion.convert(rdata.parser.parse_data(blob))[name]


def load(tar_path):
    """Return (raw compendium, interval table, stage ages)."""
    raw = _read(tar_path, "sepkoski_raw")
    iv = _read(tar_path, "interval_table")
    upd = _read(tar_path, "sepkoski")
    top = upd.groupby("interval_max").max_ma.first()     # base age of each stage
    bot = upd.groupby("interval_min").min_ma.first()     # top age of each stage
    return raw, iv, top.astype(float), bot.astype(float)


def bin_edges(base_ages, min_dur=4.0):
    """Merge successive stages, oldest first, until each bin lasts at least `min_dur` Myr."""
    ages = np.sort(np.unique(np.asarray(base_ages, float)))[::-1]
    ages = ages[(ages <= START) & (ages >= END)]
    ages = ages[~np.isin(ages.round(3), UNRESOLVED_BASES)]
    edges = [ages[0]]
    for a in ages[1:]:
        if edges[-1] - a >= min_dur:
            edges.append(a)
    if edges[-1] != ages[-1]:
        edges[-1] = ages[-1]
    return np.array(edges)


def range_table(tar_path, min_dur=4.0):
    """Genera whose first and last appearances each resolve to a single bin.

    Returns first, last (bin indices; last = n_bins for genera that reach the
    Pleistocene or Recent), edges in Myr since START, edges in Ma, and a tally.
    """
    raw, iv, top, bot = load(tar_path)
    ma = bin_edges(top.values, min_dur)
    nb = len(ma) - 1
    stage_top, stage_bot = top.to_dict(), bot.to_dict()

    # Age span of every interval code. Some rows list the two stages in reverse, so sort.
    span = {}
    for r in iv.itertuples():
        a = [stage_top.get(r.interval_max), stage_top.get(r.interval_min)]
        b = [stage_bot.get(r.interval_max), stage_bot.get(r.interval_min)]
        a, b = [x for x in a if x is not None], [x for x in b if x is not None]
        if a and b:
            span[r.code] = (max(a), min(b))

    def interval(period, stage):
        """Age span of an appearance; '?' or a missing stage falls back to the period."""
        code = stage if isinstance(stage, str) and stage not in ("", "?", "NA") else None
        if code in ("u", "m", "l"):
            code = f"{period}-{code}"
        elif code is None:
            code = period
        return span.get(code)

    eps = 1e-6
    first, last = [], []
    tally = dict(total=len(raw), unmatched=0, outside=0, unresolved=0, kept=0)
    for r in raw.itertuples():
        a, z = interval(r.FOP, r.FOS), interval(r.LOP, r.LOS)
        if a is None or z is None:
            tally["unmatched"] += 1
            continue
        if z[1] >= START - eps or a[0] <= END + eps:   # died before the window or arose after it
            tally["outside"] += 1
            continue
        fi = [np.searchsorted(-ma, -a[0] + eps, "right") - 1, np.searchsorted(-ma, -a[1] - eps, "right") - 1]
        li = [np.searchsorted(-ma, -z[0] + eps, "right") - 1, np.searchsorted(-ma, -z[1] - eps, "right") - 1]
        fi = [max(x, 0) for x in fi]                   # older than the window: present at its base
        li = [min(max(x, 0), nb) for x in li]
        if fi[0] != fi[1] or li[0] != li[1]:
            tally["unresolved"] += 1
            continue
        first.append(-1 if a[0] > START + eps else fi[0])
        last.append(li[0])
        tally["kept"] += 1
    first = np.array(first)
    last = np.array(last)
    # Genera inherited from the Cambrian count as present from the first bin.
    first = np.maximum(first, 0)
    return first, last, START - ma, ma, tally
