"""Follow-up to era5_trend_check.py: false alarms and power when the series is the
mean over a square of points around the tower instead of the tower point alone.

Usage: python era5_area_check.py <era5_dir>
"""

import sys
from pathlib import Path

import numpy as np

from era5_trend_check import RNG, SITES, WINDOWS, detrend, load, shuffle, verdicts

SIZES = [1, 3, 5, 12]
RUNS = 1000
TILE = 12
KEYS = ["yearly corrected", "cells (BH)"]


def area_mean(cells, tower, size):
    if size == TILE:
        return cells.mean(2)
    r, c = divmod(tower, TILE)
    h = size // 2
    rows = range(max(r - h, 0), min(r + h + 1, TILE))
    cols = range(max(c - h, 0), min(c + h + 1, TILE))
    idx = [i * TILE + j for i in rows for j in cols]
    return cells[:, :, idx].mean(2)


def main(folder):
    series = {}
    for site in SITES:
        cells, tower, _ = load(folder, site)
        series[site] = {size: area_mean(cells, tower, size) for size in SIZES}

    print("== False alarms, 3-year blocks shuffled (yearly corrected / cells BH)")
    for size in SIZES:
        resid = {site: detrend(series[site][size][:, :, None])[:, :, 0] for site in SITES}
        parts = []
        for n in WINDOWS:
            hits = dict.fromkeys(KEYS, 0)
            for site in SITES:
                x = resid[site]
                for _ in range(RUNS):
                    s = RNG.integers(0, x.shape[0] - n + 1)
                    v = verdicts(x[s : s + n][shuffle(n, 3)])
                    for k in KEYS:
                        hits[k] += bool(v[k])
            total = RUNS * len(SITES)
            parts.append(f"{n}y {hits[KEYS[0]] / total:.1%} / {hits[KEYS[1]] / total:.1%}")
        print(f"{size:2d}x{size:<2d}: " + ", ".join(parts))

    print("\n== Share of windows that find the warming (yearly corrected / cells BH)")
    for size in SIZES:
        parts = []
        for n in WINDOWS:
            hits, count = dict.fromkeys(KEYS, 0), 0
            for site in SITES:
                x = series[site][size]
                for s in range(x.shape[0] - n + 1):
                    v = verdicts(x[s : s + n])
                    for k in KEYS:
                        hits[k] += bool(v[k])
                    count += 1
            parts.append(f"{n}y {hits[KEYS[0]] / count:.0%} / {hits[KEYS[1]] / count:.0%}")
        print(f"{size:2d}x{size:<2d}: " + ", ".join(parts))

    print("\n== Year-to-year spread of the yearly mean, K (detrended)")
    for site in SITES:
        sds = [detrend(series[site][size].mean(1)[:, None, None])[:, 0, 0].std(ddof=2) for size in SIZES]
        print(f"{site:8s} " + "  ".join(f"{s}x{s} {v:.2f}" for s, v in zip(SIZES, sds)))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
