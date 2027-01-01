"""Simulate the reference library: worlds drawn from the prior, fossilised in Sepkoski's time bins.

    uv run python -m terra_prisca.cronus.library [n_worlds]

Writes local/cronus/library.npz (gitignored; about 3 MB, 11 minutes on two cores). Seeds are
fixed, so the file regenerates.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np

from . import fossil, inference, sepkoski

PATH = Path("local/cronus/library.npz")
K_PG = 66.0


def main(n: int = 4500) -> None:
    first, last, edges, ma, tally = sepkoski.range_table(sepkoski.fetch())
    nb = len(edges) - 1
    tails = (2, nb - int(np.argmin(abs(ma - K_PG))))  # whole record; record up to the K-Pg boundary
    obs = np.array([fossil.summary(first, last, edges, tail=k) for k in tails])
    t0 = time.time()
    theta, stats, perfect, env = inference.build_library(n, edges, tails)
    PATH.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(PATH, theta=theta, stats=stats, perfect=perfect, env=env, obs=obs,
                        edges=edges, ma=ma, first=first, last=last)
    print(tally, f"{nb} bins; {n} worlds in {time.time() - t0:.0f} s; "
          f"usable {np.isfinite(stats[:, 0, 0]).mean():.2f}")


if __name__ == "__main__":
    main(*(int(a) for a in sys.argv[1:2]))
