"""Reproducible generation, anonymous scoring, then decoding in a separate stage."""

import hashlib
import json
import multiprocessing as mp
from pathlib import Path

import numpy as np

from .observation import TIERS
from .panel import LAYOUTS, panel
from .process import MODELS

# Number of independent initial communities. Entire histories stay within a split.
SIZES = {
    "fit": 9600,
    "calibration": 4800,
    "test": 9600,
    "dip": 4800,
    "tails": 4800,
    "weak": 4800,
    "equal": 1200,
}
PRACTICE = {
    "fit": 192,
    "calibration": 240,
    "test": 240,
    "dip": 72,
    "tails": 72,
    "weak": 72,
    "equal": 72,
}
SEED = 27010204
PRACTICE_SEED = 53714
HIDDEN = tuple(SIZES)[2:]


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def sources():
    names = (
        "__init__",
        "__main__",
        "process",
        "observation",
        "panel",
        "score",
        "report",
        "experiment",
    )
    return {name + ".py": digest(Path(__file__).with_name(name + ".py")) for name in names}


def manifest(directory):
    return {p.name: digest(p) for p in sorted(directory.glob("*.npy"))}


def write_json(path, data):
    with path.open("x") as f:
        json.dump(data, f, indent=2, sort_keys=True, allow_nan=False)
        f.write("\n")


def verify(directory, receipt):
    if manifest(directory) != receipt:
        raise ValueError(f"changed files in {directory}")


def _arrays(directory, n, examples):
    directory.mkdir()
    return {
        name: np.lib.format.open_memmap(directory / f"{name}.npy", "w+", a.dtype, (n, *a.shape))
        for name, a in examples.items()
    }


def _draw(args):
    return panel(*args)


def generate(where, workers, practice):
    sizes, base = (PRACTICE, PRACTICE_SEED) if practice else (SIZES, SEED)
    where.mkdir(exist_ok=False, parents=True)
    sealed = where / "sealed"
    sealed.mkdir()
    receipt = {"source": sources(), "sizes": sizes, "base": base, "observations": {}, "sealed": {}}
    # Compile in the parent before spawning workers. Always a practice stream.
    panel(PRACTICE_SEED, 0)
    with mp.get_context("spawn").Pool(workers) as pool:
        for j, (name, n) in enumerate(sizes.items()):
            mode = name if name in ("tails", "dip", "weak", "equal") else "standard"
            seed = base + 100 * j
            orders = np.random.default_rng([seed, 101, 999])
            args = ((seed, i, mode) for i in range(n))
            for i, (values, metrics) in enumerate(pool.imap(_draw, args, chunksize=12)):
                order = (
                    orders.permutation(len(metrics)) if name in HIDDEN else np.arange(len(metrics))
                )
                if i == 0:
                    observations = _arrays(where / name, n, values)
                    key = _arrays(sealed / name, n, {"order": order, "metrics": metrics})
                for tier, v in values.items():
                    observations[tier][i] = v[order]
                key["order"][i] = order
                key["metrics"][i] = metrics
            if i + 1 != n:
                raise ArithmeticError("incomplete panel")
            del observations, key
            receipt["observations"][name] = manifest(where / name)
            receipt["sealed"][name] = manifest(sealed / name)
            print(f"Generated {n} roots for {name}", flush=True)
    write_json(where / "generation.json", receipt)


def design(x, layout):
    """Treatments are known. No dose, hazard or source labels are supplied."""
    if layout == "single":
        return x[:, :, 1]
    rare, dominant = x[:, :, 0], x[:, :, 2]
    if layout == "paired":
        return dominant - rare
    if layout == "both":
        return np.concatenate((rare, dominant), axis=-1)
    raise ValueError("unknown layout")


def score(where):
    """No reading sealed files. Store all predictions before decoding any labels."""
    from .score import METHODS, REPLICATES, cutoffs, group, predict, train

    inputs = json.loads((where / "generation.json").read_text())
    if inputs["source"] != sources():
        raise ValueError("source changed since generation")
    for name, hashes in inputs["observations"].items():
        verify(where / name, hashes)
    out = where / "scores"
    out.mkdir()
    cuts = {}
    for tier in TIERS:
        x = {s: np.load(where / s / f"{tier}.npy", mmap_mode="r") for s in SIZES}
        margins = {
            s: np.empty((len(METHODS), len(LAYOUTS), len(MODELS) - 1, *x[s].shape[:2]))
            for s in HIDDEN
        }
        for li, layout in enumerate(LAYOUTS):
            records = {s: design(v, layout) for s, v in x.items()}
            for mi, method in enumerate(METHODS):
                for i, rival in enumerate(MODELS[1:]):
                    pair = [0, i + 1]
                    model = train(records["fit"][:, pair], method)
                    cal = predict(model, records["calibration"][:, pair])
                    for size in REPLICATES:
                        k = f"{tier}/{method}/{layout}/{rival}/{size}"
                        cuts[k] = cutoffs(group(cal, size))
                    for name in HIDDEN:
                        margins[name][mi, li, i] = predict(model, records[name])
        for name in HIDDEN:
            np.save(out / f"{name}_{tier}.npy", margins[name])
        print(f"Scored {tier}", flush=True)
    write_json(
        where / "predictions.json",
        {"input": digest(where / "generation.json"), "cutoffs": cuts, "scores": manifest(out)},
    )


def decode(anonymous, order):
    """Restore original generator columns independently within every matched root."""
    if anonymous.shape[-2:] != order.shape:
        raise ValueError("wrong key shape")
    if not np.all(np.sort(order) == np.arange(order.shape[1])):
        raise ValueError("invalid permutation")
    idx = np.argsort(order).reshape((1,) * (anonymous.ndim - 2) + order.shape)
    return np.take_along_axis(anonymous, idx, axis=-1)


def reveal(where):
    from .report import summarise

    predicted = json.loads((where / "predictions.json").read_text())
    if predicted["input"] != digest(where / "generation.json"):
        raise ValueError("changed generation receipt")
    inputs = json.loads((where / "generation.json").read_text())
    if inputs["source"] != sources():
        raise ValueError("source changed since generation")
    verify(where / "scores", predicted["scores"])
    out = where / "results"
    out.mkdir()
    for name in HIDDEN:
        sealed = where / "sealed" / name
        verify(sealed, inputs["sealed"][name])
        order = np.load(sealed / "order.npy")
        metrics = np.load(sealed / "metrics.npy")
        if len(order) != inputs["sizes"][name] or len(metrics) != len(order):
            raise ValueError("incomplete key")
        scores = {t: decode(np.load(where / "scores" / f"{name}_{t}.npy"), order) for t in TIERS}
        summarise(out / name, name, scores, predicted["cutoffs"], metrics)
        print(f"Decoded {name}", flush=True)
    write_json(
        out / "receipt.json",
        {
            "generation": inputs,
            "predictions": predicted,
            "prediction_receipt_sha256": digest(where / "predictions.json"),
        },
    )
