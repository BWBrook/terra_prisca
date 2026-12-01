"""COPSE CP-R16: the uplift (U) and degassing (D) forcings against their sources, frozen before any curve is traced.

    uv run python -m terra_prisca.carbon_cycle.copse2004_upstream pages   # extract and check the page images

Declared on board thread 201 (message 4253) and amended for Codex's CP-R146 to R158. These rules, the page
manifest (PAGES), the curve list (CURVES), the trace format and the strontium integration below were committed
before either reader took a coordinate. A rule changed after that is a new, dated rule, reported apart. The
scores will go to ``copse2004_scores/upstream.csv``. No default changes on this check.

* The claim (COPSE p. 401). D "is modeled after" GEOCARB II's tectonic degassing factor f_G, which takes
  Engebretson et al. (1992) for the past 150 Myr and Gaffin (1987) before. U "is calculated as" GEOCARB II's
  uplift factor f_R, from McArthur et al.'s (2001) LOWESS fit for the past 509 Myr and Burke et al. (1982) for the
  earlier Cambrian. The check asks how far each link can be followed from the printed sources, not whether the
  1-Myr arrays are identical (CP-R157).

* GEOCARB II's construction (Berner 1994, pp. 59, 62-63, 70-71 and 79).
  - eq. 14: dR_oc/dt = {[R_bas - R_oc]F_bas + [R_riv - R_oc]F_riv}/M_Sr, integrated from old to young.
  - eq. 15: F_bas = f_SR(t)F_bas(0), with f_SR = spreading(t)/spreading(0) = f_G; (0) is the present, the
    average over the past 1 Myr (p. 59).
  - Printed constants (p. 62): F_riv = 3.3e16 mol/Myr, R_riv = 0.711, F_bas(0) = 0.92e16 mol/Myr, R_bas = 0.703,
    M_Sr = 12.5e16 mol. At f = 1 the equilibrium is 0.709255924 and the response time 2.962 Myr.
  - eq. 16: f_R = 1 - L[(R_ocb - R_ocm)/(R_ocb - 0.7000)], with L = 2 the standard (p. 79). R_ocb is the
    basalt-exchange curve, R_ocm the measured one.
  - The anchor is open: the integration "is set up so as to arrive at the measured value" at present (p. 62).
  - Fig. 2's upper curve is R_ocb; its lower curve is "actual measured data (Burke and others, 1982)".

* What has been seen. Neither reader is blind to COPSE's U and D, which both have seen throughout. Each is blind
  to the other's coordinates and to every residual until the reveal (below).
  - Claude: GEOCARB II's text on pp. 59, 62-63, 70-71 and 79, with Fig. 2 seen while reading eq. 16 (message
    4253); since then, all seven page images in PAGES, viewed whole at reduced size for their structure only:
    axes, panels, which curve is which, where each starts and stops, and legibility. No coordinate was taken and
    nothing was compared. No rule here was chosen from what the pages show beyond that structure.
  - Codex: the same pages, for curve identity, axis coverage and legibility (CP-R146).

* Sources. The PDFs stay in ``local/`` and are cited by DOI:
  - Berner, R. A. (1994), GEOCARB II, Am. J. Sci. 294, 56-91, doi:10.2475/ajs.294.1.56: Fig. 2 (p. 63) and
    Fig. 3 (p. 71);
  - Engebretson, D. C., Kelley, K. P., Cashman, H. J. & Richards, M. A. (1992), GSA Today 2, 93-95 and 100, no
    DOI: Fig. 5 (p. 95);
  - Gaffin, S. (1987), Am. J. Sci. 287, 596-611, doi:10.2475/ajs.287.6.596: Fig. 4, bottom panel (p. 606);
  - McArthur, J. M., Howarth, R. J. & Bailey, T. R. (2001), J. Geol. 109, 155-170, doi:10.1086/319243: Fig. 1
    (p. 156) and Fig. 2a (p. 159), from the 300-dpi copy in UCL Discovery record 8838, whose artwork has twice
    the resolution of the 150-dpi copy held before (CP-R153);
  - Burke, W. H. et al. (1982), Geology 10, 516-519, doi:10.1130/0091-7613(1982)10<516:VOSSTP>2.0.CO;2: Fig. 1
    (p. 517).

* Page images. Each reader traces only from the seven native images in PAGES. ``extract`` runs Poppler's
  pdfimages and checks the SHA-256 of the decoded 8-bit grey pixels, row by row. Engebretson et al.'s page is
  taken from its 300-ppi line-art layer, which holds all of Fig. 5; the 150-ppi colour layer holds only Fig. 4's
  globes. Its ink decodes as 255, everywhere else as 0.

* The curves (CURVES). Markers are read at their centres and carry the node of the 10-Myr grid nearest them
  (570, 560, ..., 0 Ma). Lines are read at every pixel column the stroke occupies, or along rows where it is
  steeper than 45 degrees. Not traced: the segments joining Berner's markers, Gaffin's rows of dots (his glacial
  intervals), Engebretson's eustatic curve and dashed lag line, McArthur's data symbols, and Burke's grey band
  (an envelope holding 93% of his samples, not a confidence interval).

* Calibration and coverage.
  - Each axis is calibrated by least squares from all its legible labelled ticks, at least two; a reader may
    model rotation and shear. McArthur's eight Fig. 1 panels are calibrated separately.
  - Coverage: for each curve and panel, intervals of age with status read, merged, clipped, obscured or undrawn
    tile the plotted age range. A reader never fills a gap. Missing Berner markers are recorded as obscured.
  - Each point is flagged clear or obstructed (by the frame, a label, other ink or another marker).

* The trace files, three per reader:
  - ``points.csv`` with POINT_COLUMNS: pixel coordinates are zero-based pixel centres in the extracted image, x
    to the right and y down; age_Ma is positive into the past; value is in the figure's printed units; node_Ma is
    blank for lines and panel is "-" outside McArthur's Fig. 1;
  - ``coverage.csv`` with COVERAGE_COLUMNS;
  - ``calibration.json``: per page and panel, the ticks used (label and pixel position), the mapping, the median
    stroke or marker width in pixels, and the decoded-pixel SHA-256 the reader checked.

* Sealing (CP-R146).
  1. Each reader writes its three files outside every checkout and posts their SHA-256 on thread 201. Posts and
     relay summaries carry hashes only, no readings, until both readers have posted.
  2. Until then, neither reader opens the other's files or computes any residual: against U, against D, or
     between readers. The tracer imports nothing from ``copse2004``.
  3. Claude commits the scoring code before the reveal, tested only on synthetic traces.
  4. The reveal: Claude commits both sealed sets unchanged in ``models/carbon_cycle/digitised/cp_r16/<reader>/``
     and records the posted hashes in SEALS; a test checks the files against them.
  5. A re-pick after the reveal goes in a ``repick/`` folder beside the sealed files, never over them. The scores
     use the sealed traces; re-picks are reported apart.

* Normalisations and references, fixed here. A printed number outranks a traced one; the traced equivalent is a
  sensitivity.
  - Gaffin: rate / 3.0 km^2/yr, his printed present rate (p. 606). Sensitivity: rate / his curve's youngest
    traced value. His solution is in 10-Myr intervals to 550 Ma, then one of 70 Myr; his curve ends at 550 Ma.
  - Engebretson: rate / its youngest drawn rate, a proxy, because the curve stops short of the present. Its
    reading error moves the whole segment. No extrapolation to 0 Ma, no second smoothing (the curve already has
    a 10-Myr running window on 5-Myr intervals) and no 30-Myr lag.
  - The 150-Ma join: the native normalised values of both sources at 150 Ma, and their step, are reported first.
    Sensitivity D1(b): Gaffin scaled to meet Engebretson at 150 Ma, with the join excluded as evidence.
  - Strontium standards and time scales (CP-R152). Native, the primary: every series as printed, on its own
    normalisation and time scale (McArthur et al.: NIST 987 = 0.710248, p. 157, with 206-509 Ma on Young and
    Laurie 1996; Burke et al.: SRM 987 = 0.71014, p. 517, with pre-Cenozoic ages on van Eysinga 1975). Common
    reference, a sensitivity: Burke's ratios + 0.000108 (SRM987_SHIFT), with McArthur's and every age fixed. No
    fitted offset and no age shift; either would be a different hypothesis.
  - The present measured ratio m0: for GEOCARB II's baseline (Q3), Burke et al.'s modern mean 0.70907 (p. 517),
    the data GEOCARB II plots; for COPSE's U (Q4), McArthur et al.'s 0.709175 for EN-1 (p. 157). Sensitivities:
    Berner's 0-Ma circle and McArthur's 0-Ma centre, as traced.

* The measured curve R_ocm (CP-R151, R153).
  - McArthur's centre line over 509-0 Ma, each whole Ma from its owning panel: a 0-30, b 31-70, c 71-130,
    d 131-210, e 211-280, f 281-350, g 351-430 and h 431-509 Ma. Each panel owns its oldest age, and the younger
    panel owns the 60-70 and 200-210 Ma overlaps. The other panel's trace of an overlap is a repeat drawing: the
    RMS of its difference from the owner's, per reader, is that reader's repeat spread.
  - Burke's best-estimate line from 510 Ma to the oldest whole Ma that both readers' coverage marks as read.
    Older ages are unscorable, never filled by carrying a value back; their count is reported. The 509-Ma splice
    is reported only if Burke's line is read at 509 Ma.
  - Berner's Fig. 2 circles are Berner's rendering attributed to Burke, used only in comparisons labelled
    "Berner-only", never as Burke.
  - McArthur's 95% band: both bounds where they are read apart; otherwise the centre +- Fig. 2a's half-width
    where the centre is read and the half-width is read below the clip at 50e-6; otherwise indeterminate. A
    clipped width is never set to 50e-6 and an obscured bound never to the centre.

* The basalt-exchange curve B (CP-R149, R150).
  - eq. 14 is integrated from the oldest supported forcing toward the present, with f linear between its nodes,
    in exact exponential steps of 0.01 Myr with f at each step's midpoint (``basalt_ratio``).
  - The spreading history, U2: (b) Fig. 3's f_G markers at their nodes, 570-0 Ma; (a) COPSE's forcing-table D at
    whole Ma, 550-0 Ma. The table's 600-Ma row, the held spin-up value, is not used.
  - Start: equilibrium with the oldest forcing, at 570 Ma under U2(b) and 550 Ma under U2(a). An initial offset
    keeps at most 0.51% of itself after 20 Myr, so the 20 Myr after a start are excluded as evidence: 570-551 Ma
    and 550-531 Ma. Sensitivity: B(570) set to Berner's oldest triangle as traced.
  - The anchor, U1, given m0: (a) the printed constants, unanchored, a reference and not a candidate; (b) R_riv
    making the present equilibrium at f = 1 equal m0; (c) (a) shifted by the constant making B(0) = m0, an
    empirical alignment that no longer satisfies eq. 14; (d) R_riv making the integrated B(0) equal m0, solved
    from two runs because B is affine in R_riv. Each adjusted R_riv is reported. An anchored present is imposed,
    so 0 Ma is never evidence under (b), (c) or (d).

* Precision and grades (CP-R155, R156).
  - A comparison is a residual series, target minus prediction, on its graded ages. Each reader runs the whole
    chain on its own traces and calibration: inputs, denominators, anchor and splice.
  - S: the RMS of the difference between the two readers' residuals on their common graded ages.
  - F, the floor: each traced input is moved by its allowance through the reader's own calibration and the whole
    chain. Vertically, markers 2 px (3 px if obstructed) and lines the larger of 2 px and half their stroke width
    (plus 1 px if obstructed), in two patterns: all points together, and successive points in alternate
    directions. Horizontally, 1 px. Each change is the RMS over the graded ages of the change in the residual.
    An input contributes the larger of its two vertical changes in quadrature with its horizontal change. The
    contributions add in quadrature, with the rounding of a tabulated target (half its last unit over sqrt(3):
    0.0005/sqrt(3) for COPSE's table). F is the larger of the two readers' values. Where a reader's McArthur
    repeat spread exceeds its vertical allowance, the spread replaces that allowance in every McArthur panel.
  - P = max(F, S).
  - Each reader's RMS is graded against P: consistent if at most 2P, departs if above 4P, otherwise unresolved.
    If the two readers' grades differ, the grade is unresolved. Each reader's RMS, S and F are reported beside.
  - Graded at native points: Berner's markers at their nodes; Gaffin, Engebretson and Fig. 3 at the 10-Myr
    nodes; COPSE's U at whole Ma. Whole-Ma comparisons elsewhere are reported beside. Values at 1-Myr spacing
    are not independent observations.
  - Every exclusion is listed with its count: imposed anchors and normalisations, start windows, forced joins,
    and indeterminate bands. A comparison with no graded age is unscorable, which is not a failure.
  - Each question has one primary chain, or named candidates with a verdict rule across them. A sensitivity is
    reported and cannot change a verdict; one beyond 4P does not by itself reject the primary.

* Q1, D against f_G. Primary: COPSE's forcing-table D against Fig. 3's f_G at the nodes 150-10 Ma (Engebretson's
  period) and 550-160 Ma (Gaffin's). 0 Ma is excluded: both are 1 by definition. Control: f_G against 1. A
  consistent period is "identified" only if the control departs. Beside: whole Ma, with f_G linear between nodes;
  COPSE's Fig. 2 D (``digitised/copse2004_fig2_forcings.csv``) in place of the table.

* Q2, f_G against its sources. Primary, each against f_G and against D: Engebretson's normalised rate at the nodes
  from 150 Ma to the youngest node no younger than its youngest drawn age; Gaffin's normalised rate at the nodes
  550-160 Ma. Controls on the overlap: Gaffin in place of Engebretson over the same nodes; Engebretson in place of
  Gaffin from its oldest drawn node to 160 Ma; and 1. A source is identified in its period if it is consistent
  and every control departs. Beside: the 150-Ma join, D1(b) and Gaffin's traced denominator.

* Q3, GEOCARB II's baseline (CP-R156). Primary: B under U2(b) and each U1 candidate, (b), (c) and (d), with
  m0 = 0.70907, against Fig. 2's triangles at the nodes 550-10 Ma.
  - A candidate fits if consistent. Two candidates are indistinguishable if their B differ by an RMS of at most
    2P on the graded nodes.
  - Every fitting candidate goes to Q4. If none fits, the unresolved ones go, flagged. If every candidate
    departs, the baseline reconstruction has failed, and Q4 runs only its diagnostic.
  - Choosing U1 on Fig. 2 is a calibration; Q4 reports it as one.
  - Beside: U1(a); m0 from Berner's traced 0-Ma circle; the start sensitivity; and Q3 under U2(a), which is
    conditional on COPSE's own D.

* Q4, U against f_R's construction. Candidates: B under U2(b) and under U2(a), with each U1 reading Q3 carries,
  anchored to m0 = 0.709175; R_ocm native; L = 2. Target: COPSE's forcing-table U at whole Ma, in two periods,
  McArthur's (509-1 Ma) and Burke's (510 Ma to his oldest read age), excluding start windows. 0 Ma is excluded
  because the anchor imposes U(0) = 1.
  - Verdict per period: consistent, naming the candidates, if at least one candidate is consistent and both
    controls depart; departs if every candidate departs; otherwise unresolved. The controls: B held at m0, which
    tests what the basalt correction adds, and U = 1.
  - Beside, not graded: Burke on the common reference; GEOCARB II's baseline kept (anchored to 0.70907), with the
    present U it gives; McArthur's traced 0-Ma centre as m0; L = 1 and L = 3; the diagnostic, B from Berner's
    traced triangles shifted to put the 0-Ma triangle at 0.709175 (and unshifted), against U at the nodes
    550-10 Ma; the Berner-only comparison over the ages Burke's line leaves blank; McArthur minus Burke where both
    are read; and COPSE's Fig. 2 U in place of the table.
  - The inverse: the R_ocm that COPSE's U implies (``implied_seawater``) under each candidate, and its share
    inside McArthur's band, with numerator, eligible denominator and indeterminate count. It rearranges eq. 16,
    so it is the same result as Q4; the published width adds context.

* Attribution (CP-R158). An unresolved Q4 grade is attributed to one cause: the McArthur trace, if its input
  gives the largest contribution to F or S; Burke's missing ages, if only the Burke period is unresolved or
  unscorable; the baseline, if the carried U1 readings or the U2 candidates disagree; or the references, if the
  native and common-reference grades differ. Only the first makes the V3:10/99 table a way to change the
  conclusion.

* What it cannot show. McArthur et al. name the computer-readable table (V3:10/99) that COPSE used and say it was
  available from the authors; no public copy of it has been verified (CP-R158). A traced Fig. 1 limits Q4 to
  drawing precision: it can show whether U follows f_R's construction, not that the arrays are identical.
  Writing to the authors for the table is outward-facing, and stays Barry's decision.

* Order. (1) This commit: the rules, PAGES, CURVES, the trace format and the strontium integration. (2) Both
  readers trace and post their seals. (3) The scoring code, before the reveal. (4) The reveal. (5) The scores.

* Amendment, 1 December 2026, after both seals and before the reveal, proposed to Codex for review. It is a
  sensitivity reported apart; the rules above stay primary. A gap in a line's coverage no wider than BRIDGE_PX
  (8 px), with read coverage on both sides, is bridged by linear interpolation between the points that bound it,
  and every score is reported again under that reading, labelled "bridged". The reason: at pixel scale, literal
  coverage leaves unscorable the nodes that sit in 1-px dropouts at a printed polyline's vertices or under a
  gridline crossing, where the stroke runs on unbroken either side. No residual had been computed when this was
  written.
"""

from __future__ import annotations

import csv
import hashlib
import json
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass, replace
from itertools import pairwise
from pathlib import Path

import numpy as np
from PIL import Image

PAGE_DIR = Path("local/cp_r16/pages")
TRACE_DIR = Path("models/carbon_cycle/digitised/cp_r16")


@dataclass(frozen=True)
class Page:
    """One native page image: where it comes from and the SHA-256 of its decoded 8-bit grey pixels."""

    pdf: str
    pdf_sha256: str
    pdf_page: int
    printed_page: int
    image: int
    size: tuple[int, int]
    pixels_sha256: str
    ink: int
    figure: str


PAGES = {
    "geocarb2_p63": Page(
        "local/sources/geocarb/berner1994_geocarb2.pdf",
        "d2dffe8d601c5e4d31c7297ddf1fd72d8630ecdbcf5b1741a5d88310efe2cc28", 8, 63, 0, (1442, 2314),
        "2d4e485f69b364680be67d98355bea43c9aeb54847a5f7bda7bf36b9a55674b7", 0, "Berner (1994) Fig. 2"),
    "geocarb2_p71": Page(
        "local/sources/geocarb/berner1994_geocarb2.pdf",
        "d2dffe8d601c5e4d31c7297ddf1fd72d8630ecdbcf5b1741a5d88310efe2cc28", 16, 71, 0, (1442, 2314),
        "18ab84d7950c8a641a41caa9761f6fd737170c1081c2be23ac2b6dac1cf1dba6", 0, "Berner (1994) Fig. 3"),
    "engebretson_p95": Page(
        "local/sources/copse/upstream/engebretson_etal1992.pdf",
        "07acfc9f32dca6187f8b42f4d6bd504e1e596924bc94c01b5fe23578a248d4a0", 3, 95, 1, (2908, 4345),
        "c4dace0f90ffbabb09e12006a4a747668bed9a1af78ff4ef64d96f90e0fac20e", 255, "Engebretson et al. (1992) Fig. 5"),
    "gaffin_p606": Page(
        "local/sources/geocarb/gaffin1987.pdf",
        "1aac0cdd815d6a177adacb51704935459401f9fb28be47fd981f5c5050f6d739", 11, 606, 0, (4288, 5360),
        "768195e975a05d0a2fafa0273c0de4f4b92796a68377f6811e6284e31e601c26", 0, "Gaffin (1987) Fig. 4"),
    "mcarthur_p156": Page(
        "local/sources/copse/upstream/mcarthur_etal2001_300dpi.pdf",
        "dd3d0ef80686931ed770a5b2370216b71f4bbb55cb9870420641142cb7d17e77", 2, 156, 0, (1911, 2535),
        "b7c29c65bc0aa435f2eec72e019f3923e2c70365eaf8fe3fee4a950fa528f70d", 0, "McArthur et al. (2001) Fig. 1"),
    "mcarthur_p159": Page(
        "local/sources/copse/upstream/mcarthur_etal2001_300dpi.pdf",
        "dd3d0ef80686931ed770a5b2370216b71f4bbb55cb9870420641142cb7d17e77", 5, 159, 0, (945, 1299),
        "2bd8f632d57a1df0f6d079d959b4b1beb6e9693b590b48419175c6720dbb66d1", 0, "McArthur et al. (2001) Fig. 2"),
    "burke_p517": Page(
        "local/sources/copse/upstream/burke_etal1982.pdf",
        "24ce85b74f2bc08fc6fb74136862cfde6ebfbebcb156662911c5c7408b70fe75", 2, 517, 0, (2565, 3312),
        "53b00965190bb33c8929df1a9aa4fcb378508bd7078cb6521f69834984509c2a", 0, "Burke et al. (1982) Fig. 1"),
}

NODES = tuple(range(570, -1, -10))
MCARTHUR_PANELS = {"a": (0, 30), "b": (31, 70), "c": (71, 130), "d": (131, 210), "e": (211, 280),
                   "f": (281, 350), "g": (351, 430), "h": (431, 509)}


@dataclass(frozen=True)
class Curve:
    page: str
    kind: str
    units: str
    what: str


CURVES = {
    "geocarb2_fig2_sw": Curve("geocarb2_p63", "markers", "ratio",
                              "circles: measured seawater, Berner's rendering attributed to Burke et al."),
    "geocarb2_fig2_bas": Curve("geocarb2_p63", "markers", "ratio", "triangles: R_ocb, basalt-seawater exchange only"),
    "geocarb2_fig3_fG": Curve("geocarb2_p71", "markers", "1", "filled circles: f_G"),
    "engebretson_fig5_subduction": Curve("engebretson_p95", "line", "km2/yr",
                                         "the upper solid curve, subduction rate on the left axis"),
    "gaffin_fig4_rate": Curve("gaffin_p606", "line", "km2/yr", "bottom panel: the solid inversion curve"),
    "mcarthur_fig1_centre": Curve("mcarthur_p156", "line", "ratio", "the LOWESS fit, panels a-h"),
    "mcarthur_fig1_upper": Curve("mcarthur_p156", "line", "ratio", "the upper 95% bound, panels a-h"),
    "mcarthur_fig1_lower": Curve("mcarthur_p156", "line", "ratio", "the lower 95% bound, panels a-h"),
    "mcarthur_fig2a_halfwidth": Curve("mcarthur_p159", "line", "1e-6", "Fig. 2a: half-width of the 95% interval"),
    "burke_fig1_line": Curve("burke_p517", "line", "ratio", "the best-estimate line"),
}

POINT_COLUMNS = ("curve", "panel", "node_Ma", "x_px", "y_px", "age_Ma", "value", "flag")
COVERAGE_COLUMNS = ("curve", "panel", "from_Ma", "to_Ma", "status")
FLAGS = ("clear", "obstructed")
STATUSES = ("read", "merged", "clipped", "obscured", "undrawn")
SEALED_FILES = ("points.csv", "coverage.csv", "calibration.json")
SEALS: dict[str, dict[str, str]] = {}

F_RIV, R_RIV, F_BAS0, R_BAS, M_SR = 3.3e16, 0.711, 0.92e16, 0.703, 12.5e16
L_STANDARD, R_ZERO = 2.0, 0.7000
BURKE_MODERN, MCARTHUR_MODERN = 0.70907, 0.709175
SRM987_SHIFT = 0.710248 - 0.71014
GAFFIN_MODERN = 3.0


def pixels_sha256(png: Path) -> str:
    return hashlib.sha256(Image.open(png).convert("L").tobytes()).hexdigest()


def extract(page_id: str, out_dir: Path = PAGE_DIR) -> Path:
    """Extract one native page image with pdfimages and check its decoded pixels against PAGES."""
    p = PAGES[page_id]
    out_dir.mkdir(parents=True, exist_ok=True)
    prefix = out_dir / page_id
    subprocess.run(["pdfimages", "-png", "-f", str(p.pdf_page), "-l", str(p.pdf_page), p.pdf, str(prefix)],
                   check=True, capture_output=True)
    png = out_dir / f"{page_id}-{p.image:03d}.png"
    with Image.open(png) as im:
        size = im.size
    if size != p.size or pixels_sha256(png) != p.pixels_sha256:
        raise ValueError(f"{page_id}: the extracted image does not match the manifest")
    return png


def equilibrium(f, r_riv: float = R_RIV):
    """eq. 14's steady state for a spreading ratio f."""
    return (F_RIV * r_riv + F_BAS0 * f * R_BAS) / (F_RIV + F_BAS0 * f)


def response_time(f):
    return M_SR / (F_RIV + F_BAS0 * f)


def basalt_ratio(node_age, node_f, r_riv: float = R_RIV, start: float | None = None, dt: float = 0.01):
    """Integrate eq. 14 from the oldest node toward the present; B at whole Ma, oldest first.

    f is linear between nodes. Each step of dt Myr is exact for f held at the step's midpoint. Without ``start``
    the integration begins in equilibrium with the oldest node's f.
    """
    order = np.argsort(node_age)
    age, f = np.asarray(node_age, float)[order], np.asarray(node_f, float)[order]
    oldest = round(float(age[-1]))
    n = round(1.0 / dt)
    b = equilibrium(f[-1], r_riv) if start is None else float(start)
    ages = np.arange(oldest, -1, -1)
    fm = np.interp(ages[:-1, None] - (np.arange(n) + 0.5) * dt, age, f)  # one row per Myr, its steps old to young
    target, log_e = equilibrium(fm, r_riv), -(F_RIV + F_BAS0 * fm) / M_SR * dt
    tail = np.cumsum(log_e[:, ::-1], axis=1)[:, ::-1]  # sum of the step's own log decay and every later one's
    carry = np.exp(tail[:, 0])  # over each Myr, B_end = carry * B_start + gain
    gain = np.sum((1.0 - np.exp(log_e)) * target * np.exp(tail - log_e), axis=1)
    out = np.empty(len(ages))
    out[0] = b
    for i in range(len(ages) - 1):
        b = carry[i] * b + gain[i]
        out[i + 1] = b
    return ages, out


def river_ratio_steady(m0: float, f: float = 1.0) -> float:
    """U1(b): the river ratio whose present equilibrium at f is m0."""
    return (m0 * (F_RIV + F_BAS0 * f) - F_BAS0 * f * R_BAS) / F_RIV


def river_ratio_endpoint(node_age, node_f, m0: float, start: float | None = None, dt: float = 0.01) -> float:
    """U1(d): the river ratio whose integrated present B equals m0, from two runs (B is affine in R_riv)."""
    b0 = basalt_ratio(node_age, node_f, 0.0, start, dt)[1][-1]
    b1 = basalt_ratio(node_age, node_f, 1.0, start, dt)[1][-1]
    return (m0 - b0) / (b1 - b0)


def anchored(node_age, node_f, reading: str, m0: float, start: float | None = None):
    """B under U1 reading (a)-(d) for the present measured ratio m0: (ages, B, R_riv)."""
    if reading == "a":
        return (*basalt_ratio(node_age, node_f, R_RIV, start), R_RIV)
    if reading == "b":
        r = river_ratio_steady(m0)
        return (*basalt_ratio(node_age, node_f, r, start), r)
    if reading == "c":
        ages, b = basalt_ratio(node_age, node_f, R_RIV, start)
        return ages, b + (m0 - b[-1]), R_RIV
    if reading == "d":
        r = river_ratio_endpoint(node_age, node_f, m0, start)
        return (*basalt_ratio(node_age, node_f, r, start), r)
    raise ValueError(f"U1 has readings a-d, not {reading!r}")


def uplift(b, m, L: float = L_STANDARD):
    """eq. 16: f_R from the basalt-exchange ratio b and the measured ratio m."""
    return 1.0 - L * (b - m) / (b - R_ZERO)


def implied_seawater(b, u, L: float = L_STANDARD):
    """eq. 16 solved for the measured ratio that gives uplift u."""
    return b - (1.0 - u) * (b - R_ZERO) / L


# Scoring: step (3) of the order, committed before the reveal and tested only on synthetic traces. It reads both
# readers' sealed files, checks them against SEALS, and writes OUT. Its comments cite the rule each part applies.

READERS = ("claude", "codex")
OUT = Path("models/carbon_cycle/copse2004_scores/upstream.csv")
FIG2_FORCINGS = Path("models/carbon_cycle/digitised/copse2004_fig2_forcings.csv")
TABLE_RMS = 0.0005 / np.sqrt(3.0)  # the forcing table prints three decimals
PERIODS = {"Engebretson period": (10, 150), "Gaffin period": (160, 550)}  # the 10-Myr nodes of Q1 and Q2
Q3_NODES = np.arange(550.0, 9.0, -10.0)  # 570 and 560 lie in the start window; 0 Ma is imposed by the anchors
STARTS = {"b": 570.0, "a": 550.0}
WINDOW = 20.0
BRIDGE_PX = 8.0  # the dated amendment's widest bridged gap


def rms(x) -> float:
    x = np.asarray(x, float)
    return float(np.sqrt(np.mean(np.square(x)))) if x.size else float("nan")


@dataclass(frozen=True)
class Series:
    """One reader's curve: ages increasing (a marker's nominal node), values, and each point's allowances."""

    age: np.ndarray
    value: np.ndarray
    dv: np.ndarray
    da: np.ndarray
    read: tuple
    marker: bool

    def at(self, t) -> np.ndarray:
        """Linear between points inside read coverage; never beyond the points (a marker's) or 0.5 Ma (a line's)."""
        t = np.atleast_1d(np.asarray(t, float))
        ok = np.zeros(t.shape, bool)
        for lo, hi in self.read:
            ok |= (t >= lo - 1e-9) & (t <= hi + 1e-9)
        pad = 1e-9 if self.marker else 0.5
        ok &= (t >= self.age[0] - pad) & (t <= self.age[-1] + pad)
        return np.where(ok, np.interp(t, self.age, self.value), np.nan)

    def moved(self, mode: str) -> Series:
        """The floor's perturbations: all points up, alternate points up and down, or all points 1 px older.

        A marker carries its nominal node, so moving it 1 px sideways changes nothing it is graded or integrated at.
        """
        if mode == "up":
            return replace(self, value=self.value + self.dv)
        if mode == "alt":
            return replace(self, value=self.value + self.dv * (-1.0) ** np.arange(len(self.value)))
        return self if self.marker else replace(self, age=self.age + self.da)


@dataclass(frozen=True)
class Owned:
    """McArthur's Fig. 1 read at whole Ma from each age's owning panel (MCARTHUR_PANELS)."""

    panels: dict

    def at(self, t) -> np.ndarray:
        t = np.atleast_1d(np.asarray(t, float))
        out = np.full(t.shape, np.nan)
        whole = np.round(t)
        for p, (lo, hi) in MCARTHUR_PANELS.items():
            sel = (whole >= lo) & (whole <= hi)
            if p in self.panels and sel.any():
                out[sel] = self.panels[p].at(t[sel])
        return out

    def moved(self, mode: str) -> Owned:
        return Owned({p: s.moved(mode) for p, s in self.panels.items()})


def _rows(path: Path) -> list[dict]:
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def _per_px(rows: list[dict]) -> tuple[float, float]:
    """|d value/d y| and |d age/d x| from an affine fit to a page's or panel's own points, whatever the calibration."""
    x, y = (np.array([float(r[k]) for r in rows]) for k in ("x_px", "y_px"))
    design = np.column_stack([np.ones_like(x), x, y])
    v = np.linalg.lstsq(design, np.array([float(r["value"]) for r in rows]), rcond=None)[0]
    a = np.linalg.lstsq(design, np.array([float(r["age_Ma"]) for r in rows]), rcond=None)[0]
    return abs(v[2]), abs(a[1])


def _find(d, key):
    if isinstance(d, dict):
        if key in d:
            return d[key]
        for v in d.values():
            if (hit := _find(v, key)) is not None:
                return hit
    elif isinstance(d, list):
        for v in d:
            if (hit := _find(v, key)) is not None:
                return hit
    return None


def _stroke(cal: dict, page: str, panel: str) -> float:
    """The widest stroke, in px, that a reader's calibration states for a page (and panel); 0 if none."""
    entry = _find(cal, page) or {}
    if isinstance(entry, dict) and isinstance(entry.get(panel), dict):
        entry = entry[panel]
    found: list[float] = []

    def walk(d, keyed):
        if isinstance(d, dict):
            for k, v in d.items():
                walk(v, keyed or "stroke" in str(k).lower())
        elif isinstance(d, list):
            for v in d:
                walk(v, keyed)
        elif keyed and isinstance(d, (int, float)) and not isinstance(d, bool):
            found.append(float(d))

    walk(entry, False)
    return max(found, default=0.0)


def _allow_px(marker: bool, obstructed: np.ndarray, stroke: float) -> np.ndarray:
    """The vertical allowance: markers 2 px, lines the larger of 2 px and half the stroke; 1 px more if obstructed."""
    base = 2.0 if marker else max(2.0, stroke / 2.0)
    return np.where(obstructed, base + 1.0, base)


def bridged(reads: tuple, width: float) -> tuple:
    """Read intervals joined across gaps no wider than ``width`` Ma (the dated amendment)."""
    out: list[list[float]] = []
    for lo, hi in sorted(reads):
        if out and lo - out[-1][1] <= width + 1e-9:
            out[-1][1] = max(out[-1][1], hi)
        else:
            out.append([lo, hi])
    return tuple((a, b) for a, b in out)


def load(reader_dir: Path, meta: list | None = None, bridge: float = 0.0) -> dict[str, dict[str, Series]]:
    """A reader's three sealed files as Series by curve and panel; ``meta`` collects the scales and strokes used."""
    rows, cov = _rows(reader_dir / "points.csv"), _rows(reader_dir / "coverage.csv")
    cal = json.loads((reader_dir / "calibration.json").read_text())
    by_page: dict = {}
    groups: dict = {}
    for r in rows:
        by_page.setdefault((CURVES[r["curve"]].page, r["panel"]), []).append(r)
        groups.setdefault((r["curve"], r["panel"]), []).append(r)
    scale = {k: _per_px(v) for k, v in by_page.items()}
    read: dict = {}
    for c in cov:
        if c["status"] == "read":  # either bound may come first
            a, b = float(c["from_Ma"]), float(c["to_Ma"])
            read.setdefault((c["curve"], c["panel"]), []).append((min(a, b), max(a, b)))
    out: dict = {}
    for (curve, panel), rs in groups.items():
        marker = CURVES[curve].kind == "markers"
        age = np.array([float(r["node_Ma"] if marker else r["age_Ma"]) for r in rs])
        value = np.array([float(r["value"]) for r in rs])
        obstructed = np.array([r["flag"] == "obstructed" for r in rs], float)
        uniq, inverse = np.unique(age, return_inverse=True)
        count = np.bincount(inverse)
        value, obstructed = np.bincount(inverse, value) / count, np.bincount(inverse, obstructed) > 0
        page = CURVES[curve].page
        v_px, a_px = scale[(page, panel)]
        stroke = 0.0 if marker else _stroke(cal, page, panel)
        allow = _allow_px(marker, obstructed, stroke)
        if meta is not None:
            meta.append((curve, panel, v_px, a_px, stroke, float(np.median(allow)), len(uniq)))
        reads = tuple(sorted(read.get((curve, panel), ())))
        if bridge and not marker:
            reads = bridged(reads, bridge * a_px)
        out.setdefault(curve, {})[panel] = Series(uniq, value, allow * v_px, np.full(len(uniq), a_px), reads, marker)
    return out


def repeat_spread(panels: dict) -> float:
    """The RMS of the non-owning panel's trace minus the owner's on the whole Ma of the two overlaps (CP-R153)."""
    diffs = [np.array([])]
    for owner, other, ages in (("b", "c", np.arange(60.0, 71.0)), ("d", "e", np.arange(200.0, 211.0))):
        if owner in panels and other in panels:
            d = panels[other].at(ages) - panels[owner].at(ages)
            diffs.append(d[np.isfinite(d)])
    d = np.concatenate(diffs)
    return rms(d) if d.size else 0.0


def inputs(raw: dict) -> tuple[dict, float]:
    """The chain inputs of one reader, with McArthur's allowance raised to the reader's repeat spread if larger."""
    spread = repeat_spread(raw.get("mcarthur_fig1_centre", {}))

    def owned(curve):
        return Owned({p: replace(s, dv=np.maximum(s.dv, spread)) for p, s in raw.get(curve, {}).items()})

    one = {"fG": "geocarb2_fig3_fG", "tri": "geocarb2_fig2_bas", "sw": "geocarb2_fig2_sw",
           "eng": "engebretson_fig5_subduction", "gaf": "gaffin_fig4_rate", "hw": "mcarthur_fig2a_halfwidth",
           "bk": "burke_fig1_line"}
    inp = {k: raw[c]["-"] for k, c in one.items() if c in raw}
    inp |= {"mc": owned("mcarthur_fig1_centre"), "mcu": owned("mcarthur_fig1_upper"),
            "mcl": owned("mcarthur_fig1_lower")}
    return inp, spread


def table_fn(tab: dict, key: str) -> Callable:
    """COPSE's forcing table at any age within 550-0 Ma; its 600-Ma row, the held spin-up value, is not used."""
    age, val = np.asarray(tab["age"], float), np.asarray(tab[key], float)
    keep = age <= 550.0
    order = np.argsort(age[keep])
    a, v = age[keep][order], val[keep][order]
    return lambda t: np.interp(np.asarray(t, float), a, v)


def fig2_fn(path: Path, key: str) -> Callable:
    """COPSE's Fig. 2 forcing as traced before (digitised/copse2004_fig2_forcings.csv)."""
    rows = [r for r in _rows(path) if r["curve"] == key]
    a = np.array([float(r["age_Ma"]) for r in rows])
    v = np.array([float(r["value"]) for r in rows])
    order = np.argsort(a)
    a, v = a[order], v[order]
    return lambda t: np.where((np.asarray(t, float) >= a[0]) & (np.asarray(t, float) <= a[-1]),
                              np.interp(np.asarray(t, float), a, v), np.nan)


@dataclass(frozen=True)
class Comp:
    """One comparison: a residual series, target minus prediction, on fixed graded ages."""

    question: str
    period: str
    case: str
    uses: tuple
    ages: np.ndarray
    fn: Callable
    rounding: float = 0.0
    role: str = "primary"


def grade(r: float, p: float) -> str:
    if not (np.isfinite(r) and np.isfinite(p)):
        return "unscorable"
    return "consistent" if r <= 2 * p else "departs" if r > 4 * p else "unresolved"


def joint(grades: dict) -> str:
    """The two readers' grades: the same grade stands; different grades are unresolved."""
    g = set(grades.values())
    return g.pop() if len(g) == 1 else "unresolved"


def floor(comp: Comp, inp: dict, base: np.ndarray, common: np.ndarray) -> tuple[float, dict]:
    """F for one reader (CP-R155): each traced input moved by its allowance through the whole chain."""
    parts = {}
    for name in comp.uses:
        change = {}
        for mode in ("up", "alt", "right"):
            r = np.asarray(comp.fn(inp | {name: inp[name].moved(mode)}), float)
            ok = common & np.isfinite(r)
            change[mode] = rms(r[ok] - base[ok]) if ok.any() else 0.0
        parts[name] = float(np.hypot(max(change["up"], change["alt"]), change["right"]))
    return float(np.sqrt(comp.rounding ** 2 + sum(p ** 2 for p in parts.values()))), parts


def evaluate(comp: Comp, readers: dict) -> dict:
    """Each reader's whole chain on the common graded ages; S, F, P and the grades."""
    res = {k: np.asarray(comp.fn(inp), float) for k, inp in readers.items()}
    common = np.logical_and.reduce([np.isfinite(r) for r in res.values()])
    ev = {"comp": comp, "n": int(common.sum()), "excluded": int((~common).sum()), "res": res, "common": common}
    if not common.any():
        return ev | {"grade": "unscorable", "P": float("nan"), "grades": {}, "stats": {}}
    names = list(res)
    s = rms(res[names[0]][common] - res[names[-1]][common]) if len(names) > 1 else 0.0
    floors = {k: floor(comp, readers[k], res[k], common) for k in names}
    f = max(v[0] for v in floors.values())
    p = max(f, s)
    stats = {}
    for k in names:
        r = res[k][common]
        i = int(np.argmax(np.abs(r)))
        stats[k] = {"rms": rms(r), "mean": float(np.mean(r)), "largest": float(r[i]),
                    "at": float(comp.ages[common][i])}
    s_parts = {}
    if len(names) > 1:
        for name in comp.uses:
            swapped = np.asarray(comp.fn(readers[names[0]] | {name: readers[names[1]][name]}), float)
            ok = common & np.isfinite(swapped)
            s_parts[name] = rms(swapped[ok] - res[names[0]][ok]) if ok.any() else 0.0
    grades = {k: grade(stats[k]["rms"], p) for k in names}
    return ev | {"S": s, "F": {k: v[0] for k, v in floors.items()}, "F_parts": {k: v[1] for k, v in floors.items()},
                 "S_parts": s_parts, "P": p, "stats": stats, "grades": grades, "grade": joint(grades)}


def against(control: dict, p: float) -> str:
    """A control graded against its primary's P: it asks whether the primary's test has power."""
    if not control["stats"]:
        return "unscorable"
    return joint({k: grade(s["rms"], p) for k, s in control["stats"].items()})


def nodes(lo: int, hi: int) -> np.ndarray:
    return np.arange(float(hi), lo - 1.0, -10.0)


def q1(tab: dict, fig2_d: Callable | None) -> list[Comp]:
    """Q1: D against f_G at Fig. 3's nodes; 0 Ma is excluded, both being 1 by definition."""
    D = table_fn(tab, "D")
    whole = {"Engebretson period": np.arange(150.0, 9.0, -1.0), "Gaffin period": np.arange(550.0, 150.0, -1.0)}
    comps = []
    for period, (lo, hi) in PERIODS.items():
        n, w = nodes(lo, hi), whole[period]
        comps += [Comp("Q1", period, "table D minus f_G", ("fG",), n, lambda i, n=n: D(n) - i["fG"].at(n), TABLE_RMS),
                  Comp("Q1", period, "control: 1 minus f_G", ("fG",), n, lambda i, n=n: 1.0 - i["fG"].at(n),
                       role="control"),
                  Comp("Q1", period, "beside: whole Ma, f_G linear between nodes", ("fG",), w,
                       lambda i, w=w: D(w) - i["fG"].at(w), TABLE_RMS, "beside")]
        if fig2_d is not None:
            comps.append(Comp("Q1", period, "beside: COPSE's Fig. 2 D minus f_G", ("fG",), n,
                              lambda i, n=n: fig2_d(n) - i["fG"].at(n), role="beside"))
    return comps


def _youngest(s: Series) -> tuple[float, float]:
    return float(s.age[0]), float(s.value[0])


def q2(tab: dict, readers: dict) -> list[Comp]:
    """Q2: f_G and D against Engebretson / its youngest drawn rate and Gaffin / 3.0, with controls (CP-R154)."""
    D = table_fn(tab, "D")
    young = max(_youngest(i["eng"])[0] for i in readers.values())
    old = min(float(i["eng"].age[-1]) for i in readers.values())
    ne = np.array([a for a in nodes(0, 150) if a >= young - 1e-9])
    ng = nodes(160, 550)
    nx = np.array([a for a in nodes(160, 180) if a <= old + 1e-9])

    def en(i, t):
        return i["eng"].at(t) / _youngest(i["eng"])[1]

    def gn(i, t):
        return i["gaf"].at(t) / GAFFIN_MODERN

    comps = []
    for tname, T, tuses, rnd in (("f_G", lambda i, t: i["fG"].at(t), ("fG",), 0.0),
                                 ("table D", lambda i, t: D(t), (), TABLE_RMS)):
        e, g = "Engebretson period", "Gaffin period"
        comps += [
            Comp("Q2", e, f"{tname} minus Engebretson / its youngest drawn rate", tuses + ("eng",), ne,
                 lambda i, T=T: T(i, ne) - en(i, ne), rnd),
            Comp("Q2", e, f"control: {tname} minus Gaffin / 3.0", tuses + ("gaf",), ne,
                 lambda i, T=T: T(i, ne) - gn(i, ne), rnd, "control"),
            Comp("Q2", e, f"control: {tname} minus 1", tuses, ne, lambda i, T=T: T(i, ne) - 1.0, rnd, "control"),
            Comp("Q2", g, f"{tname} minus Gaffin / 3.0", tuses + ("gaf",), ng, lambda i, T=T: T(i, ng) - gn(i, ng),
                 rnd),
            Comp("Q2", g, f"control: {tname} minus Engebretson / its youngest drawn rate", tuses + ("eng",), nx,
                 lambda i, T=T: T(i, nx) - en(i, nx), rnd, "control"),
            Comp("Q2", g, f"control: {tname} minus 1", tuses, ng, lambda i, T=T: T(i, ng) - 1.0, rnd, "control"),
            Comp("Q2", g, f"beside: {tname} minus Gaffin / his youngest traced value", tuses + ("gaf",), ng,
                 lambda i, T=T: T(i, ng) - i["gaf"].at(ng) / _youngest(i["gaf"])[1], rnd, "beside"),
            Comp("Q2", g, f"beside D1(b): {tname} minus Gaffin scaled to meet Engebretson at 150 Ma",
                 tuses + ("eng", "gaf"), ng,
                 lambda i, T=T: T(i, ng) - gn(i, ng) * en(i, [150.0])[0] / gn(i, [150.0])[0], rnd, "beside")]
    return comps


def b_curve(i: dict, u2: str, reading: str, m0: float, tab: dict, start: float | None = None):
    """B under U2(b) (Fig. 3's f_G) or U2(a) (COPSE's D) and U1 reading, as a function of age, and its R_riv."""
    if u2 == "b":
        a, f = i["fG"].age, i["fG"].value
    else:
        a = np.arange(0.0, 551.0)
        f = table_fn(tab, "D")(a)
    ages, b, r = anchored(a, f, reading, m0, start)
    return (lambda t: np.interp(np.asarray(t, float), ages[::-1], b[::-1])), r


def q3(tab: dict) -> list[Comp]:
    """Q3: GEOCARB II's baseline B against Fig. 2's triangles at the nodes 550-10 Ma (CP-R149, R150, R156)."""
    n, na = Q3_NODES, nodes(10, 530)
    per = "550-10 Ma"
    comps = []
    for rd in "bcd":
        comps.append(Comp("Q3", per, f"triangles minus B, U2(b), U1({rd})", ("fG", "tri"), n,
                          lambda i, rd=rd: i["tri"].at(n) - b_curve(i, "b", rd, BURKE_MODERN, tab)[0](n),
                          role="candidate"))
    comps.append(Comp("Q3", per, "triangles minus B, U2(b), U1(a), unanchored", ("fG", "tri"), n,
                      lambda i: i["tri"].at(n) - b_curve(i, "b", "a", BURKE_MODERN, tab)[0](n), role="reference"))
    for rd in "bcd":
        comps += [
            Comp("Q3", per, f"beside: m0 from Berner's 0-Ma circle, U2(b), U1({rd})", ("fG", "tri", "sw"), n,
                 lambda i, rd=rd: i["tri"].at(n) - b_curve(i, "b", rd, float(i["sw"].at(0.0)[0]), tab)[0](n),
                 role="beside"),
            Comp("Q3", per, f"beside: B(570) at Berner's oldest triangle, U2(b), U1({rd})", ("fG", "tri"), n,
                 lambda i, rd=rd: i["tri"].at(n) - b_curve(i, "b", rd, BURKE_MODERN, tab,
                                                           float(i["tri"].at(570.0)[0]))[0](n), role="beside"),
            Comp("Q3", "530-10 Ma", f"beside: U2(a), conditional on COPSE's D, U1({rd})", ("tri",), na,
                 lambda i, rd=rd: i["tri"].at(na) - b_curve(i, "a", rd, BURKE_MODERN, tab)[0](na), role="beside")]
    return comps


def m_curve(i: dict, t, common: bool = False) -> np.ndarray:
    """R_ocm at whole Ma: McArthur's centre through 509 Ma, Burke's line from 510 Ma (CP-R151, R152)."""
    t = np.asarray(t, float)
    return np.where(t <= 509.0, i["mc"].at(t), i["bk"].at(t) + (SRM987_SHIFT if common else 0.0))


def burke_oldest(readers: dict) -> float:
    """The oldest whole Ma, at most 550, that both readers' coverage marks Burke's line as read."""
    olds = [max((hi for _, hi in i["bk"].read), default=509.0) for i in readers.values()]
    return float(np.floor(min(550.0, *olds)))


def q4_periods(readers: dict, u2: str) -> dict:
    top = min(burke_oldest(readers), STARTS[u2] - WINDOW)
    return {"McArthur period": np.arange(509.0, 0.0, -1.0), "Burke period": np.arange(top, 509.0, -1.0)}


def q4(tab: dict, readers: dict, carried: list[str], fig2_u: Callable | None) -> list[Comp]:
    """Q4: COPSE's table U against eq. 16 with B re-anchored to McArthur's 0.709175 (CP-R150, R156, R157)."""
    U = table_fn(tab, "U")
    m0 = MCARTHUR_MODERN
    comps = []
    for u2 in "ba":
        traced = ("fG",) if u2 == "b" else ()
        for per, t in q4_periods(readers, u2).items():
            for rd in carried:
                comps.append(Comp("Q4", per, f"table U minus f_R, U2({u2}), U1({rd})", ("mc", "bk") + traced, t,
                                  lambda i, t=t, u2=u2, rd=rd: U(t) - uplift(b_curve(i, u2, rd, m0, tab)[0](t),
                                                                              m_curve(i, t)), TABLE_RMS, "candidate"))
                if per == "Burke period":
                    comps.append(Comp("Q4", per, f"beside: Burke on the common reference, U2({u2}), U1({rd})",
                                      ("mc", "bk") + traced, t,
                                      lambda i, t=t, u2=u2, rd=rd: U(t) - uplift(
                                          b_curve(i, u2, rd, m0, tab)[0](t), m_curve(i, t, common=True)),
                                      TABLE_RMS, "beside"))
            comps += [Comp("Q4", per, f"control U2({u2}): B held at m0", ("mc", "bk"), t,
                           lambda i, t=t: U(t) - uplift(m0, m_curve(i, t)), TABLE_RMS, "control"),
                      Comp("Q4", per, f"control U2({u2}): U = 1", (), t, lambda i, t=t: U(t) - 1.0, TABLE_RMS,
                           "control")]
    if not carried:
        carried_b = []
    else:
        carried_b = carried[:1]
    for rd in carried_b:
        for per, t in q4_periods(readers, "b").items():
            uses = ("mc", "bk", "fG")
            comps += [
                Comp("Q4", per, f"beside: GEOCARB II's baseline kept (anchored to 0.70907), U1({rd})", uses, t,
                     lambda i, t=t, rd=rd: U(t) - uplift(b_curve(i, "b", rd, BURKE_MODERN, tab)[0](t), m_curve(i, t)),
                     TABLE_RMS, "beside"),
                Comp("Q4", per, f"beside: m0 from McArthur's traced 0-Ma centre, U1({rd})", uses, t,
                     lambda i, t=t, rd=rd: U(t) - uplift(b_curve(i, "b", rd, float(i["mc"].at(0.0)[0]), tab)[0](t),
                                                         m_curve(i, t)), TABLE_RMS, "beside")]
            for L in (1.0, 3.0):
                comps.append(Comp("Q4", per, f"beside: L = {L:g}, U1({rd})", uses, t,
                                  lambda i, t=t, rd=rd, L=L: U(t) - uplift(b_curve(i, "b", rd, m0, tab)[0](t),
                                                                           m_curve(i, t), L), TABLE_RMS, "beside"))
            if fig2_u is not None:
                comps.append(Comp("Q4", per, f"beside: COPSE's Fig. 2 U in place of the table, U1({rd})", uses, t,
                                  lambda i, t=t, rd=rd: fig2_u(t) - uplift(b_curve(i, "b", rd, m0, tab)[0](t),
                                                                           m_curve(i, t)), role="beside"))
        blank = np.array([a for a in nodes(0, 550) if a > burke_oldest(readers)])
        comps.append(Comp("Q4", "Burke's blank ages", f"beside, Berner-only: R_ocm from Berner's circles, U1({rd})",
                          ("fG", "sw"), blank,
                          lambda i, rd=rd, n=blank: U(n) - uplift(b_curve(i, "b", rd, m0, tab)[0](n), i["sw"].at(n)),
                          TABLE_RMS, "beside"))
    n = Q3_NODES
    for shifted in (True, False):
        label = "shifted to put the 0-Ma triangle at 0.709175" if shifted else "as drawn"
        comps.append(Comp("Q4", "550-10 Ma", f"diagnostic: B from Berner's triangles, {label}", ("tri", "mc", "bk"), n,
                          lambda i, s=shifted: U(n) - uplift(i["tri"].at(n) + ((m0 - float(i["tri"].at(0.0)[0]))
                                                                               if s else 0.0), m_curve(i, n)),
                          TABLE_RMS, "diagnostic"))
    w = np.arange(509.0, -1.0, -1.0)
    comps.append(Comp("Q4", "509-0 Ma", "beside: McArthur's centre minus Burke's line", ("mc", "bk"), w,
                      lambda i: i["mc"].at(w) - i["bk"].at(w), role="beside"))
    return comps


def band(i: dict, t) -> tuple[np.ndarray, np.ndarray]:
    """McArthur's 95% band: both bounds where read apart, else the centre +- Fig. 2a's unclipped half-width."""
    lo, hi = i["mcl"].at(t), i["mcu"].at(t)
    c, hw = i["mc"].at(t), (i["hw"].at(t) * 1e-6 if "hw" in i else np.full(np.shape(t), np.nan))
    both = np.isfinite(lo) & np.isfinite(hi)
    alt = ~both & np.isfinite(c) & np.isfinite(hw)
    return np.where(both, lo, np.where(alt, c - hw, np.nan)), np.where(both, hi, np.where(alt, c + hw, np.nan))


def row(item, quantity, case, value, unit="", note=""):
    if isinstance(value, (float, np.floating)):
        value = f"{float(value):.6g}"
    return {"item": item, "quantity": quantity, "case": case, "value": value, "unit": unit, "note": note}


def ev_rows(ev: dict) -> list[dict]:
    c = ev["comp"]
    case, note = f"{c.period}: {c.case}", c.role
    own = " against its own P (not used; see the verdict rows)" if c.role == "control" else ""
    out = [row(c.question, "graded ages", case, ev["n"], "", note),
           row(c.question, "ages without both readers", case, ev["excluded"], "", note)]
    if not ev["stats"]:
        return out + [row(c.question, "grade", case, "unscorable", "", note)]
    for k, s in ev["stats"].items():
        out += [row(c.question, f"RMS, {k}", case, s["rms"], "", note),
                row(c.question, f"mean, {k}", case, s["mean"], "", note),
                row(c.question, f"largest, {k}", case, s["largest"], "", f"{note}; at {s['at']:g} Ma")]
    out += [row(c.question, "S", case, ev["S"], "", note)]
    out += [row(c.question, f"F part, {k}, {name}", case, v, "", note)
            for k, parts in ev["F_parts"].items() for name, v in parts.items()]
    out += [row(c.question, f"S part, {name}", case, v, "", note) for name, v in ev["S_parts"].items()]
    out += [row(c.question, f"F, {k}", case, f, "", note) for k, f in ev["F"].items()]
    out += [row(c.question, "P", case, ev["P"], "", note)]
    out += [row(c.question, f"grade{own}, {k}", case, g, "", note) for k, g in ev["grades"].items()]
    return out + [row(c.question, f"grade{own}", case, ev["grade"], "", note)]


def _top(parts: dict) -> str | None:
    return max(parts, key=parts.get) if parts else None


def verdicts(evs: list[dict], carried: list[str], q3_fail: bool) -> list[dict]:
    """The verdict rules of Q1, Q2 and Q4, and the attribution of an unresolved Q4 verdict (CP-R158)."""
    out = []

    def find(q, per, case):
        return next((e for e in evs if e["comp"].question == q and e["comp"].period == per
                     and e["comp"].case == case), None)

    for per in PERIODS:
        prim, ctrl = find("Q1", per, "table D minus f_G"), find("Q1", per, "control: 1 minus f_G")
        cg = against(ctrl, prim["P"])
        v = "identified" if prim["grade"] == "consistent" and cg == "departs" else prim["grade"]
        out += [row("Q1", "control grade against the primary's P", per, cg), row("Q1", "verdict", per, v)]
    for per, src in (("Engebretson period", "Engebretson / its youngest drawn rate"),
                     ("Gaffin period", "Gaffin / 3.0")):
        for tname in ("f_G", "table D"):
            prim = find("Q2", per, f"{tname} minus {src}")
            ctrls = [e for e in evs if e["comp"].question == "Q2" and e["comp"].period == per
                     and e["comp"].role == "control" and e["comp"].case.startswith(f"control: {tname} ")]
            cgs = [against(e, prim["P"]) for e in ctrls]
            v = "identified" if prim["grade"] == "consistent" and all(g == "departs" for g in cgs) else prim["grade"]
            out += [row("Q2", f"control grades against the primary's P, {tname}", per, "; ".join(cgs)),
                    row("Q2", f"verdict, {tname}", per, v)]
    q4v = {}
    for per in ("McArthur period", "Burke period"):
        cands = [e for e in evs if e["comp"].question == "Q4" and e["comp"].period == per
                 and e["comp"].role == "candidate"]
        if not cands:
            q4v[per] = "unscorable" if not q3_fail else "not run: the baseline reconstruction failed"
            out.append(row("Q4", "verdict", per, q4v[per]))
            continue
        good = []
        for e in cands:
            u2 = e["comp"].case.split("U2(")[1][0]
            ctrls = [c for c in evs if c["comp"].question == "Q4" and c["comp"].period == per
                     and c["comp"].role == "control" and f"U2({u2})" in c["comp"].case]
            cg = [against(c, e["P"]) for c in ctrls]
            out.append(row("Q4", "control grades against this candidate's P", f"{per}: {e['comp'].case}",
                           "; ".join(cg)))
            if e["grade"] == "consistent" and all(g == "departs" for g in cg):
                good.append(e["comp"].case.split("minus f_R, ")[1])
        if good:
            v = "consistent: " + "; ".join(good)
        elif all(e["grade"] == "departs" for e in cands):
            v = "departs"
        elif all(e["grade"] == "unscorable" for e in cands):
            v = "unscorable"
        else:
            v = "unresolved"
        q4v[per] = v
        out.append(row("Q4", "verdict", per, v))
    for per, v in q4v.items():
        if v != "unresolved":
            continue
        cands = [e for e in evs if e["comp"].question == "Q4" and e["comp"].period == per
                 and e["comp"].role == "candidate"]
        focus = [e for e in cands if e["grade"] == "unresolved"] or cands
        tops = ({_top(parts) for e in focus for parts in e.get("F_parts", {}).values()}
                | {_top(e.get("S_parts", {})) for e in focus})
        commons = {e["comp"].case.split("minus f_R, ")[1]: find("Q4", per, "beside: Burke on the common reference, "
                                                                 + e["comp"].case.split("minus f_R, ")[1])
                   for e in cands}
        if "mc" in tops:
            cause = "the McArthur trace"
        elif per == "Burke period" and not q4v["McArthur period"].startswith("unresolved"):
            cause = "Burke's missing ages"
        elif len({e["grade"] for e in cands}) > 1:
            cause = "the baseline"
        elif any(c is not None and c["grade"] != e["grade"] for e, c in zip(cands, commons.values())):
            cause = "the references"
        else:
            cause = "none of the four"
        out.append(row("Q4", "attribution", per, cause))
    return out


def check_format(reader_dir: Path) -> list[str]:
    """What in a reader's three files the loader cannot use, in words that disclose no reading."""
    try:
        with open(reader_dir / "points.csv", newline="") as fh:
            pr = csv.DictReader(fh)
            pcols, rows = tuple(pr.fieldnames or ()), list(pr)
        with open(reader_dir / "coverage.csv", newline="") as fh:
            cr = csv.DictReader(fh)
            ccols, cov = tuple(cr.fieldnames or ()), list(cr)
        cal = json.loads((reader_dir / "calibration.json").read_text())
    except (OSError, ValueError) as err:
        return [f"unreadable: {type(err).__name__}"]
    problems = []
    if pcols != POINT_COLUMNS:
        problems.append("points.csv columns differ from POINT_COLUMNS")
    if ccols != COVERAGE_COLUMNS:
        problems.append("coverage.csv columns differ from COVERAGE_COLUMNS")
    if problems:
        return problems
    bad: dict[str, int] = {}

    def note(what):
        bad[what] = bad.get(what, 0) + 1

    for r in rows:
        if r["curve"] not in CURVES:
            note("points with an unknown curve")
            continue
        fig1 = r["curve"].startswith("mcarthur_fig1")
        if (fig1 and r["panel"] not in MCARTHUR_PANELS) or (not fig1 and r["panel"] != "-"):
            note("points with a wrong panel label")
        if r["flag"] not in FLAGS:
            note("points with an unknown flag")
        try:
            [float(r[k]) for k in ("x_px", "y_px", "age_Ma", "value")]
            if CURVES[r["curve"]].kind == "markers":
                float(r["node_Ma"])
            elif r["node_Ma"] != "":
                note("line points with a node")
        except ValueError:
            note("points with a non-numeric field")
    groups: dict = {}
    for c in cov:
        if c["curve"] not in CURVES or c["status"] not in STATUSES:
            note("coverage rows with an unknown curve or status")
            continue
        try:
            a, b = float(c["from_Ma"]), float(c["to_Ma"])
            groups.setdefault((c["curve"], c["panel"]), []).append((min(a, b), max(a, b)))
        except ValueError:
            note("coverage rows with a non-numeric age")
    for iv in groups.values():
        iv.sort()
        if any(abs(a[1] - b[0]) > 1e-6 for a, b in pairwise(iv)):
            note("curves or panels whose coverage does not tile")
    for curve in CURVES:
        if not any(k[0] == curve for k in groups):
            note("curves with no coverage")
    for page in {CURVES[r["curve"]].page for r in rows if r["curve"] in CURVES
                 and CURVES[r["curve"]].kind == "line"}:
        if _stroke(cal, page, "-") == 0.0 and not any(_stroke(cal, page, p) for p in MCARTHUR_PANELS):
            note("line pages with no stroke width under a key containing 'stroke'")
    if not problems and not bad:
        try:
            inputs(load(reader_dir))
        except (KeyError, IndexError, ValueError) as err:
            problems.append(f"the loader fails: {type(err).__name__}")
    return problems + [f"{n} {what}" for what, n in bad.items()]


def check_seals(trace_dir: Path, seals: dict) -> None:
    for reader, files in seals.items():
        for name, sha in files.items():
            got = hashlib.sha256((trace_dir / reader / name).read_bytes()).hexdigest()
            if got != sha:
                raise ValueError(f"{reader}/{name} does not match its posted seal")


def score(trace_dir: Path = TRACE_DIR, tab: dict | None = None, fig2: Path | None = FIG2_FORCINGS,
          seals: dict | None = None, with_bridged: bool = True) -> list[dict]:
    """The rows for OUT: every score under the frozen rules, then again under the dated amendment, "bridged"."""
    rows = _score(trace_dir, tab, fig2, seals, 0.0)
    if with_bridged:
        rows += [r | {"item": f"bridged {r['item']}"} for r in _score(trace_dir, tab, fig2, None, BRIDGE_PX)]
    return rows


def _score(trace_dir: Path = TRACE_DIR, tab: dict | None = None, fig2: Path | None = FIG2_FORCINGS,
          seals: dict | None = None, bridge: float = 0.0) -> list[dict]:
    """Every question's comparisons, verdicts and reported values, as rows for OUT."""
    if seals:
        check_seals(trace_dir, seals)
    if tab is None:
        from terra_prisca.carbon_cycle import copse2004 as m
        tab = m.forcing_table()
    readers, spreads, metas = {}, {}, {}
    for k in READERS:
        metas[k] = []
        readers[k], spreads[k] = inputs(load(trace_dir / k, metas[k], bridge))
    fig2_d = fig2_fn(fig2, "D") if fig2 is not None and Path(fig2).exists() else None
    fig2_u = fig2_fn(fig2, "U") if fig2 is not None and Path(fig2).exists() else None
    rows = [row("traces", "McArthur repeat spread", k, s, "ratio") for k, s in spreads.items()]
    for k, meta in metas.items():
        for curve, panel, v_px, a_px, stroke, allow, n in meta:
            case = f"{k}: {curve}, panel {panel}"
            rows += [row("traces", "value per px", case, v_px), row("traces", "Ma per px", case, a_px),
                     row("traces", "stroke found in the calibration", case, stroke, "px"),
                     row("traces", "median vertical allowance", case, allow, "px"), row("traces", "points", case, n)]
    for k, i in readers.items():
        mc509, bk509 = float(i["mc"].at(509.0)[0]), float(i["bk"].at(509.0)[0])
        rows.append(row("Q4", "the 509-Ma splice, Burke minus McArthur", k,
                        bk509 - mc509 if np.isfinite(bk509) and np.isfinite(mc509) else "not reported: Burke's "
                        "line is not read at 509 Ma" if not np.isfinite(bk509) else "McArthur not read at 509 Ma"))
    for k, i in readers.items():
        e_age, e_val = _youngest(i["eng"])
        g_age, g_val = _youngest(i["gaf"])
        en150, gn150 = float(i["eng"].at(150.0)[0] / e_val), float(i["gaf"].at(150.0)[0] / GAFFIN_MODERN)
        rows += [row("Q2", "Engebretson's youngest drawn age", k, e_age, "Ma"),
                 row("Q2", "Engebretson's youngest drawn rate", k, e_val, "km2/yr"),
                 row("Q2", "Gaffin's youngest traced age and rate", k, f"{g_age:.4g}; {g_val:.4g}", "Ma; km2/yr"),
                 row("Q2", "the 150-Ma join, Engebretson / youngest", k, en150),
                 row("Q2", "the 150-Ma join, Gaffin / 3.0", k, gn150),
                 row("Q2", "the 150-Ma join, step (Gaffin minus Engebretson)", k, gn150 - en150)]
    young = max(_youngest(i["eng"])[0] for i in readers.values())
    old_bk = burke_oldest(readers)
    rows += [row("exclusions", "nodes", "Q1: 0 Ma, where D and f_G are both 1 by definition", 1),
             row("exclusions", "nodes", "Q2: Engebretson nodes younger than his youngest drawn age",
                 int(sum(a < young - 1e-9 for a in nodes(0, 150))), note=f"youngest drawn age {young:.4g} Ma"),
             row("exclusions", "nodes", "Q3: 570 and 560 Ma, the start window", 2),
             row("exclusions", "nodes", "Q3: 0 Ma, imposed by the anchors", 1),
             row("exclusions", "whole Ma", "Q4: 0 Ma, imposed by the anchor", 1),
             row("exclusions", "whole Ma", "Q4 under U2(a): 550-531 Ma, the start window", 20),
             row("exclusions", "whole Ma", "Q4: older than Burke's oldest age both readers read (unscorable)",
                 int(550 - old_bk), note=f"oldest common read age {old_bk:g} Ma")]
    evs = [evaluate(c, readers) for c in q1(tab, fig2_d) + q2(tab, readers) + q3(tab)]
    cands = [e for e in evs if e["comp"].question == "Q3" and e["comp"].role == "candidate"]
    reading = {e["comp"].case.split("U1(")[1][0]: e for e in cands}
    fits = [r for r, e in reading.items() if e["grade"] == "consistent"]
    unres = [r for r, e in reading.items() if e["grade"] == "unresolved"]
    q3_fail = all(e["grade"] == "departs" for e in cands)
    carried = fits or unres
    rows.append(row("Q3", "carried to Q4", "U1", ", ".join(f"({r})" for r in carried) or "none",
                    note="fit" if fits else ("unresolved, flagged" if unres else "the baseline reconstruction failed")))
    for a, b in (("b", "c"), ("b", "d"), ("c", "d")):
        same = []
        for k, i in readers.items():
            n = Q3_NODES
            d = b_curve(i, "b", a, BURKE_MODERN, tab)[0](n) - b_curve(i, "b", b, BURKE_MODERN, tab)[0](n)
            same.append(rms(d) <= 2 * max(reading[a]["P"], reading[b]["P"]))
        rows.append(row("Q3", "indistinguishable", f"U1({a}) and U1({b})", "yes" if all(same) else "no"))
    for k, i in readers.items():
        for rd in "bd":
            rows.append(row("Q3", f"R_riv, U1({rd})", k, b_curve(i, "b", rd, BURKE_MODERN, tab)[1]))
            if carried:
                rows.append(row("Q4", f"R_riv, U2(b), U1({rd})", k, b_curve(i, "b", rd, MCARTHUR_MODERN, tab)[1]))
        if carried:
            b0 = b_curve(i, "b", carried[0], BURKE_MODERN, tab)[0](0.0)
            rows.append(row("Q4", f"present U with GEOCARB II's baseline kept, U1({carried[0]})", k,
                            float(uplift(b0, m_curve(i, [0.0]))[0])))
    evs += [evaluate(c, readers) for c in q4(tab, readers, carried if not q3_fail else [], fig2_u)]
    U = table_fn(tab, "U")
    t = np.arange(509.0, 0.0, -1.0)
    for u2 in "ba":
        for rd in (carried if not q3_fail else []):
            for k, i in readers.items():
                implied = implied_seawater(b_curve(i, u2, rd, MCARTHUR_MODERN, tab)[0](t), U(t))
                lo, hi = band(i, t)
                ok = np.isfinite(implied)
                eligible = ok & np.isfinite(lo) & np.isfinite(hi)
                inside = eligible & (implied >= lo) & (implied <= hi)
                rows.append(row("Q4", "inverse: inside McArthur's band / eligible / indeterminate",
                                f"U2({u2}), U1({rd}), {k}", f"{int(inside.sum())} / {int(eligible.sum())} / "
                                                            f"{int((ok & ~eligible).sum())}"))
    for e in evs:
        rows += ev_rows(e)
    return rows + verdicts(evs, carried if not q3_fail else [], q3_fail)


def write(rows: list[dict], path: Path = OUT) -> Path:
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, ["item", "quantity", "case", "value", "unit", "note"], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return path


if __name__ == "__main__":
    if sys.argv[1:] == ["pages"]:
        for pid in PAGES:
            print(pid, extract(pid))
    elif sys.argv[1:] == ["score"]:
        if set(SEALS) != set(READERS):
            sys.exit("both readers' seals must be recorded in SEALS before scoring")
        print("wrote", write(score(seals=SEALS)))
    elif len(sys.argv) == 3 and sys.argv[1] == "check":
        found = check_format(Path(sys.argv[2]))
        print("pass" if not found else "fail:\n" + "\n".join(found))
    else:
        sys.exit("usage: python -m terra_prisca.carbon_cycle.copse2004_upstream pages|score|check <reader folder>")
