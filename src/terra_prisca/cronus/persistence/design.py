"""Prespecified observation inputs and analyses. No data-dependent cut points."""

from dataclasses import dataclass
from itertools import product

from ..release.process import MODELS

ARMS = ("light", "heavy")
COLUMNS = MODELS + ("common",)  # last is a detection-only control, no new dynamics
SIZES = (240, 960, 3840)
CHUNK = 512
BLOCK = 32  # anonymisation, also the largest number of pairs per study
BASE = 27010235
PRACTICE = 531863
# Each chunk is independent and generated with its own set of random streams.
SPLITS = (("main", 240, 64), ("main", 960, 64), ("main", 3840, 64), ("weak", 3840, 32))
PAIRS = (8, 16, 32)
MARGIN = 0.01
# Expected number of occurrences for a living unit-share species of unit
# preservability under unit effective effort, across the entire survey.
DEPTH = (0.0625, 0.25, 0.5, 1, 2, 3, 4, 6, 8, 12, 16)
GRID = (4, 6, 8, 12, 16)
A_SD = (0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50, 0.60, 0.80, 1.0, 1.5)
E_SD = (0, 0.025, 0.05, 0.075, 0.10, 0.125, 0.15, 0.175, 0.20, 0.25, 0.30, 0.40, 0.60)
ANCHORS = ((0, 0), (0.20, 0.05), (0.40, 0.10))
BIAS = (0.01, 0.025, 0.05, 0.075, 0.10, 0.15, 0.20, 0.30, 0.40)
FOLD = (1.25, 1.5, 2, 3, 5, 10)
SWAP = (0.025, 0.05, 0.10, 0.20)
SAMPLES = (25, 50, 100, 200, 400, 800, 1600)
POWER = (0.5, 0.75, 0.9, 1.1, 1.25, 1.5)
ALTERNATE = ("initial", "integrated", "neutral", "linear")
AUDIT_DEPTH = (4, 8)
SURVEYS = (
    tuple(("endpoint", m) for m in DEPTH)
    + tuple(product(ALTERNATE, AUDIT_DEPTH))
    + (("survival", 0),)
)
# Columns of two separate precomputed instruments. Bias is the HIGH MINUS LOW
# log measurement error. Taxon errors use a single common pre-crisis catalogue.
A_INPUT = (
    tuple(("sd", a) for a in A_SD)
    + tuple(("taxon", factor) for factor in FOLD)
    + tuple(("swap", p) for p in SWAP)
    + tuple(("bias", d * x) for d, x in product((-1, 1), BIAS))
    + tuple(("finds", n) for n in SAMPLES)
    + tuple(("tilt", theta) for theta in POWER)
)
E_INPUT = (
    tuple(("sd", e) for e in E_SD)
    + tuple(("bias", d * x) for d, x in product((-1, 1), BIAS))
    + (("absent", 0), ("same", 0.10), ("opposite", 0.10))
    + tuple(("controls", b) for b in SAMPLES)
)


@dataclass(frozen=True)
class Case:
    family: str
    depth: float
    a: float = 0
    e: float = 0
    exponent: float = 0.5
    survey: str = "endpoint"
    abundance: str = "sd"
    effort: str = "sd"
    layout: str = "matched"
    method: str = "balance"

    def code(self):
        return (
            SURVEYS.index((self.survey, self.depth)),
            A_INPUT.index((self.abundance, self.a)),
            E_INPUT.index((self.effort, self.e)),
            self.exponent,
            int(self.layout == "independent"),
            int(self.method == "raw"),
        )


def cases():
    # Primary grid. Additional depths test how far abundance information can go.
    for m in DEPTH:
        for a, e in product(A_SD, E_SD) if m in GRID else ANCHORS:
            yield Case("precision", m, a, e)
        yield Case("raw", m, method="raw")
        for a, e in ANCHORS:
            yield Case("independent", m, a, e, layout="independent")
    for a, e in ANCHORS:
        yield Case("truth", 0, a, 0, 0, "survival", method="raw")
        yield Case("independent_truth", 0, a, 0, 0, "survival", layout="independent", method="raw")
    for m in AUDIT_DEPTH:
        for a, e in ANCHORS:
            for kind in ALTERNATE:
                p = {"neutral": 0.0, "linear": 1.0}.get(kind, 0.5)
                yield Case("survey", m, a, e, p, kind)
                if p != 0.5:
                    yield Case("misspecified", m, a, e, 0.5, kind)
            yield Case("no_effort", m, a, 0, effort="absent")
        for factor, e in product(FOLD, (0, 0.05, 0.10, 0.15, 0.20)):
            yield Case("species", m, factor, e, abundance="taxon")
        for p in SWAP:
            yield Case("victims", m, p, abundance="swap")
        for p in (0, 0.25, 0.40, 0.45, 0.55, 0.60, 0.75, 1):
            yield Case("exponent", m, exponent=p)
        for d, x in product((-1, 1), BIAS):
            yield Case("bias_a", m, a=d * x, abundance="bias")
            yield Case("bias_e", m, e=d * x, effort="bias")
        for direction in ("same", "opposite"):
            yield Case("correlated", m, 0.4, 0.1, effort=direction)
        for n, b in product(SAMPLES, SAMPLES):
            yield Case("calibration", m, n, b, abundance="finds", effort="controls")
        for theta in POWER:
            yield Case("tilt", m, theta, 400, abundance="tilt", effort="controls")


CASES = tuple(cases())
