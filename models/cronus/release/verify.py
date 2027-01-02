"""Audit primary results directly from raw anonymous scores and the permutation keys.

Usage: uv run --locked python models/cronus/release/verify.py local/cronus/one-realm
This verifier deliberately imports none of the simulator or its scoring code.
"""

import csv
import json
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy.special import expit
from scipy.stats import rankdata


def refit(root, key, receipt):
    """Independent Newton fit with an unpenalised intercept for the two primary tests."""
    for j, layout in enumerate(("single", "paired")):
        # Rebuild the design from arm-separated features, in matched row order.
        arrays = {}
        for split in ("fit", "calibration", "test"):
            a = np.load(root / split / "sparse4.npy")
            arrays[split] = a[:, :, 1] if layout == "single" else a[:, :, 2] - a[:, :, 0]
        x = arrays["fit"][:, :2].reshape(-1, 22)
        y = np.tile([1, 0], len(x) // 2)
        mean, sd = x.mean(axis=0), x.std(axis=0)

        def design(z, mean=mean, sd=sd):
            z = z.reshape(-1, 22)
            return np.column_stack((np.ones(len(z)), (z - mean) / np.where(sd == 0, 1, sd)))

        x = design(x)
        w = np.zeros(23)
        penalty = np.diag(np.r_[0.0, np.full(22, 100.0)])
        for _ in range(30):
            p = expit(x @ w)
            hessian = (x.T * (p * (1 - p))) @ x + penalty
            delta = np.linalg.solve(hessian, x.T @ (p - y) + penalty @ w)
            w -= delta
            if np.max(abs(delta)) < 1e-12:
                break
        else:
            raise ArithmeticError("independent refit did not converge")
        cal = (design(arrays["calibration"][:, :2]) @ w).reshape(-1, 2)
        lo, hi = np.sort(cal[:, 0])[239], np.sort(cal[:, 1])[-240]
        recovered = (design(arrays["test"]) @ w).reshape(key.shape)
        original = np.load(root / "scores" / "test_sparse4.npy")[0, j, 0]
        saved = receipt["predictions"]["cutoffs"][f"sparse4/linear/{layout}/count/1"]
        np.testing.assert_allclose(recovered, original, rtol=0, atol=2e-5)
        np.testing.assert_allclose([lo, hi], saved, rtol=0, atol=3e-6)
        positive = (recovered > hi) & (recovered >= lo)
        calls = [int(positive[key == i].sum()) for i in (0, 1)]
        assert calls == ([744, 482] if layout == "single" else [581, 454])
        print(f"Newton refit, {layout}: {calls} release calls on release and count.")


def check(root):
    if not __debug__:
        raise RuntimeError("run the verifier without Python optimisation")
    original = Path(__file__).resolve().parent
    receipt = json.loads((root / "results" / "receipt.json").read_text())
    for line in (original / "SEAL.sha256").read_text().splitlines():
        expected, file = line.split()
        assert sha256((root / file).read_bytes()).hexdigest() == expected, file
    assert receipt["generation"] == json.loads((root / "generation.json").read_text())
    assert receipt["predictions"] == json.loads((root / "predictions.json").read_text())
    assert receipt == json.loads((original / "results" / "receipt.json").read_text())
    for run, hashes in receipt["generation"]["observations"].items():
        for file, expected in hashes.items():
            with (root / run / file).open("rb") as f:
                require = sha256()
                for chunk in iter(lambda: f.read(1 << 20), b""):
                    require.update(chunk)
                assert require.hexdigest() == expected, file
    for file, expected in receipt["predictions"]["scores"].items():
        assert sha256((root / "scores" / file).read_bytes()).hexdigest() == expected, file
    for run in ("test", "weak", "dip", "tails", "equal"):
        for file, expected in receipt["generation"]["sealed"][run].items():
            assert sha256((root / "sealed" / run / file).read_bytes()).hexdigest() == expected
        key = np.load(root / "sealed" / run / "order.npy")
        n = len(key)
        assert n == receipt["generation"]["sizes"][run]
        for j in range(key.shape[1]):
            assert np.all(np.sum(key == j, axis=1) == 1)
        if run == "test":
            refit(root, key, receipt)
        with (root / "results" / run / "pairwise.csv").open() as f:
            table = list(csv.DictReader(f))
        count = 0
        for tier in ("sparse4", "dense_repeat", "richness"):
            raw = np.load(root / "scores" / f"{run}_{tier}.npy")
            for row in table:
                if row["tier"] != tier or row["rival"] != "count":
                    continue
                i = ("linear", "tree").index(row["method"])
                j = ("single", "paired", "both").index(row["layout"])
                group = int(row["units"])
                a = raw[i, j, 0]
                pos, neg = (a[key == k].reshape(-1, group).mean(1) for k in (0, 1))
                m = n // group
                assert m == int(row["n"])
                if run == "equal":
                    np.testing.assert_array_equal(pos, neg)
                label = f"{tier}/{row['method']}/{row['layout']}/count/{group}"
                lo, hi = receipt["predictions"]["cutoffs"][label]

                def call(x, lo=lo, hi=hi):
                    return np.mean((x >= lo) & (x > hi))

                # Mann-Whitney form. Check the matched-pair ranking code independently.
                u = sum(rankdata(np.r_[pos, neg])[:m]) - m * (m + 1) / 2
                np.testing.assert_allclose(
                    [call(pos), call(neg), u / m**2],
                    [float(row[f]) for f in ("sensitivity", "false_positive", "auc")],
                    atol=5.1e-10,
                    rtol=0,
                )
                count += 1
        assert count == 36
        print(f"{run}: {count} comparisons, {n} complete community keys.")
    for path in sorted((original / "results").rglob("*.csv")):
        assert path.read_bytes() == (root / path.relative_to(original)).read_bytes(), path
    print("Scores, withheld keys and all published CSVs match.")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
