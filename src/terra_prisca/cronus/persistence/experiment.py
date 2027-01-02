"""Write one-use stages with checksums. Scoring cannot take a key argument."""

import hashlib
import json
import multiprocessing as mp
from pathlib import Path

import numpy as np

from .design import BASE, BLOCK, CHUNK, PRACTICE, SPLITS
from .records import chunk
from .score import predict


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def sources():
    here = Path(__file__).parent
    names = (
        "__init__",
        "__main__",
        "design",
        "dynamics",
        "records",
        "score",
        "experiment",
        "report",
    )
    paths = [here / (name + ".py") for name in names]
    paths.append(here.parent / "release" / "process.py")
    return {str(p.relative_to(here.parent)): digest(p) for p in paths}


def write(path, obj):
    with path.open("x") as f:
        json.dump(obj, f, sort_keys=True, indent=2, allow_nan=False)
        f.write("\n")


def read(path, sha=None):
    if sha and digest(path) != sha:
        raise ValueError(f"receipt mismatch at {path.name}")
    obj = json.loads(path.read_text())
    if obj["source"] != sources():
        raise ValueError("rerun with the original source")
    return obj


def save(path, values):
    with path.open("xb") as f:
        np.savez(f, **values)
    return digest(path)


def load(path, sha):
    if digest(path) != sha:
        raise ValueError(f"modified data {path.name}")
    with np.load(path, allow_pickle=False) as data:
        return dict(data)


def label(split, size, i):
    return f"{split}-{size}-{i:03d}.npz"


def plans(practice):
    return [(s, k, 1 if practice else n) for s, k, n in SPLITS]


def _simulate(task):
    where, base, split, size, part = task
    data, key = chunk(base, split, size, part)
    name = label(split, size, part)
    return name, save(where / "records" / name, data), save(where / "sealed" / name, key)


def _score(task):
    src, target, size, sha = task
    return src.name, save(target, predict(load(src, sha), size))


def generate(where, workers=1, practice=False):
    where.mkdir(parents=True)
    for folder in ("records", "sealed"):
        (where / folder).mkdir()
    seed = PRACTICE if practice else BASE
    plan = plans(practice)
    receipt = {
        "source": sources(),
        "base": seed,
        "roots": CHUNK,
        "plan": plan,
        "records": {},
        "sealed": {},
    }
    # Warm up compilation before the worker pool opens. Always a separate practice stream.
    chunk(PRACTICE, "main", 240, 250, roots=BLOCK)
    with mp.get_context("spawn").Pool(workers) as pool:
        for s, k, n in plan:
            tasks = ((where, seed, s, k, part) for part in range(n))
            for i, (name, rec, key) in enumerate(pool.imap(_simulate, tasks), 1):
                receipt["records"][name] = rec
                receipt["sealed"][name] = key
                if i % 16 == 0 or i == n:
                    print(f"Generated {s} K={k} {i * CHUNK}/{n * CHUNK} starts", flush=True)
    write(where / "generation.json", receipt)


def score(where, workers=1):
    path = where / "generation.json"
    raw = read(path)
    out = where / "scores"
    out.mkdir()
    receipt = {"source": sources(), "generation": digest(path), "scores": {}}
    practice, _ = chunk(PRACTICE, "main", 240, 250, roots=BLOCK)
    predict(practice, 240)
    with mp.get_context("spawn").Pool(workers) as pool:
        for s, k, n in raw["plan"]:
            names = (label(s, k, i) for i in range(n))
            tasks = ((where / "records" / x, out / x, k, raw["records"][x]) for x in names)
            for name, value in pool.imap(_score, tasks):
                receipt["scores"][name] = value
            print(f"Scored {s} K={k} {n * CHUNK} starts", flush=True)
    write(where / "predictions.json", receipt)


def decode(where):
    from .report import report

    pred = read(where / "predictions.json")
    raw = read(where / "generation.json", pred["generation"])
    out = where / "results"
    out.mkdir()
    signatures = {}
    for s, k, n in raw["plan"]:

        def files(split=s, size=k, parts=n):
            for i in range(parts):
                name = label(split, size, i)
                yield (
                    load(where / "records" / name, raw["records"][name]),
                    load(where / "scores" / name, pred["scores"][name]),
                    load(where / "sealed" / name, raw["sealed"][name]),
                )

        signatures[f"{s}-{k}"] = report(files(), out, s, k, n * CHUNK)
        print(f"Decoded {s} K={k} {n * CHUNK} starts", flush=True)
    write(
        out / "receipt.json",
        {
            "generation": pred["generation"],
            "predictions": digest(where / "predictions.json"),
            "base": raw["base"],
            "source": raw["source"],
            "design": signatures,
            "tables": {p.name: digest(p) for p in sorted(out.glob("*.csv"))},
        },
    )
