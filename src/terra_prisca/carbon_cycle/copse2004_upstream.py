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
"""

from __future__ import annotations

import hashlib
import subprocess
import sys
from dataclasses import dataclass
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
    out = np.empty(len(ages))
    out[0] = b
    for i, a in enumerate(ages[:-1]):
        mid = a - (np.arange(n) + 0.5) * dt
        fm = np.interp(mid, age, f)
        target, rate = equilibrium(fm, r_riv), (F_RIV + F_BAS0 * fm) / M_SR
        for t_eq, k in zip(target, rate):
            b = t_eq + (b - t_eq) * np.exp(-k * dt)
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


if __name__ == "__main__":
    if sys.argv[1:] == ["pages"]:
        for pid in PAGES:
            print(pid, extract(pid))
    else:
        sys.exit("usage: python -m terra_prisca.carbon_cycle.copse2004_upstream pages")
