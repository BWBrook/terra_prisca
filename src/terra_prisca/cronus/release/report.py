"""Decode once. Write compact, human-checkable summaries for every rival."""

import csv

import numpy as np

from .panel import LAYOUTS, METRICS
from .process import ARMS, MODELS, RELEASE, REPLAY
from .score import METHODS, REPLICATES, Z, decide, evaluate, group, rates


def table(path, rows):
    with path.open("x", newline="") as f:
        writer = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {k: format(v, ".9g") if isinstance(v, float) else v for k, v in row.items()}
            )


def mean_interval(x):
    mean = x.mean()
    offset = Z * x.std(ddof=1) / np.sqrt(len(x))
    return {"mean": mean, "low": mean - offset, "high": mean + offset}


def biological(out, metrics):
    n, m = metrics.shape[:2]
    rows, by_sampling = [], []
    d = np.arange(n) // 8 % 3
    for i, model in enumerate(MODELS[:m]):
        for j, metric in enumerate(METRICS):
            if i == REPLAY and metric in ("birth_hazard", "death_hazard", "log_focal_ratio"):
                continue  # a prescribed path has no such instantaneous hazards
            a = metrics[:, i, :, j]
            if not np.isfinite(a).all():
                raise ArithmeticError("invalid biological metric")
            for arm, x in zip((*ARMS, "dominant-rare"), (*a.T, a[:, 2] - a[:, 0]), strict=True):
                row = {"model": model, "arm": arm, "metric": metric}
                rows.append({**row, "n": n, **mean_interval(x)})
                if metric in ("focal_seen", "focal_dead", "sparse_coverage", "dense_coverage"):
                    for k in range(3):
                        by_sampling.append({**row, "phi": k / 2, **mean_interval(x[d == k])})
    table(out / "histories.csv", rows)
    table(out / "sampling.csv", by_sampling)

    # Regression through the origin on the matched immediate log-hazard contrast.
    freed = metrics[:, RELEASE, :, METRICS.index("freed")]
    dose = np.log1p(-freed[:, 0]) - np.log1p(-freed[:, 2])
    effects = []
    for i, model in enumerate(MODELS[:m]):
        if i == REPLAY:
            continue
        values = metrics[:, i, :, METRICS.index("log_focal_ratio")]
        delta = values[:, 2] - values[:, 0]
        error = np.max(np.abs(delta - (dose if i == RELEASE else 0)))
        if error > 1e-10:
            raise ArithmeticError("focal prediction failed")
        effects.append(
            {
                "model": model,
                "n": n,
                "mean_log_dose": dose.mean(),
                "ratio": np.exp(delta.mean()),
                "slope": dose @ delta / (dose @ dose) if np.any(dose) else "",
                "max_abs_error": error,
            }
        )
    table(out / "immediate.csv", effects)


def summarise(out, name, scores, cuts, metrics):
    out.mkdir()
    biological(out, metrics)
    rows, strata, checks = [], [], []
    m = metrics.shape[1]
    for tier, all_scores in scores.items():
        for mi, method in enumerate(METHODS):
            for li, layout in enumerate(LAYOUTS):
                for size in REPLICATES:
                    head = {"tier": tier, "layout": layout, "method": method, "units": size}
                    calls = []
                    for i, rival in enumerate(MODELS[1:m]):
                        x = group(all_scores[mi, li, i], size)
                        if name == "equal" and not np.array_equal(x[:, 0], x[:, 1]):
                            raise ArithmeticError("separation of identical inputs")
                        key = f"{tier}/{method}/{layout}/{rival}/{size}"
                        lower, upper = cuts[key]
                        calls.append(decide(x, lower, upper) == 1)
                        pair = x[:, [0, i + 1]]
                        row = {**head, "rival": rival}
                        rows.append({**row, **evaluate(pair, lower, upper)})
                        if name == "test":
                            labels = np.arange(len(x)) * size // 8 % 3
                            for k in range(3):
                                block = pair[labels == k]
                                strata.append(
                                    {**row, "phi": k / 2, **evaluate(block, lower, upper)}
                                )
                    for rule, outcomes in [
                        ("count_only", calls[0]),
                        ("all", np.all(calls, axis=0)),
                    ]:
                        if rule == "all" and name == "equal":
                            continue
                        for j, rival in enumerate(MODELS[1:m], 1):
                            checks.append(
                                {
                                    **head,
                                    "rule": rule,
                                    "rival": rival,
                                    "n": len(x),
                                    **rates(outcomes[:, 0], outcomes[:, j]),
                                }
                            )
    table(out / "pairwise.csv", rows)
    table(out / "specificity.csv", checks)
    if strata:
        table(out / "strata.csv", strata)
