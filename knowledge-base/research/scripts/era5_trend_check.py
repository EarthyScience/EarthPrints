"""Trend checks on ERA5 hourly 2 m temperature (protocol in
docs/research/era5-trend-check.md). Reads the tiles written by fetch_era5.py.

Usage: python era5_trend_check.py <era5_dir>
"""

import sys
from pathlib import Path

import numpy as np
from scipy import stats

FIRST, LAST = 1979, 2025
WINDOWS = [10, 15, 20, 30, 40]
SITES = ["hainich", "harvard", "amazon", "yakutsk", "kruger", "iowa"]
RUNS, RUNS_DIFF, PERMS = 1000, 200, 199
RNG = np.random.default_rng(20261122)


def load(folder, site):
    d = np.load(folder / f"{site}.npz")
    keep = (d["years"] >= FIRST) & (d["years"] <= LAST)
    mean = d["mean"][keep].astype(np.float64)
    n = mean.shape[0]
    cells = mean.reshape(n, 288, -1)  # (years, month*24 + hour, points)
    tower = int(d["tower"][0]) * mean.shape[4] + int(d["tower"][1])
    return cells, tower, d["lon"][int(d["tower"][1])]


def trend(y):
    """Least-squares slope per year along axis 0, plain p and p corrected with
    n_eff = n(1 - r1)/(1 + r1). Windows too short for the correction get p = 1."""
    n = y.shape[0]
    t = np.arange(n) - (n - 1) / 2
    tt = (t * t).sum()
    shape = (n,) + (1,) * (y.ndim - 1)
    slope = (t.reshape(shape) * (y - y.mean(0))).sum(0) / tt
    r = y - y.mean(0) - slope * t.reshape(shape)
    rr = (r * r).sum(0)
    se = np.sqrt(rr / (n - 2) / tt)
    p_plain = 2 * stats.t.sf(np.abs(slope / se), n - 2)
    r1 = np.clip((r[1:] * r[:-1]).sum(0) / rr, 0, 0.9)
    neff = n * (1 - r1) / (1 + r1)
    ok = neff > 3
    dfe = np.where(ok, neff - 2, 1)
    se_c = np.sqrt(rr / dfe / tt)
    p_corr = np.where(ok, 2 * stats.t.sf(np.abs(slope / se_c), dfe), 1.0)
    return slope, p_plain, p_corr


def bh_any(p, q=0.05):
    """Whether any test survives Benjamini-Hochberg, along axis 0."""
    m = p.shape[0]
    s = np.sort(p, axis=0)
    limit = (np.arange(1, m + 1) / m * q).reshape((m,) + (1,) * (p.ndim - 1))
    return (s <= limit).any(0)


def verdicts(cells):
    """cells: (years, 288). Yearly plain and corrected, months, cells."""
    yearly = cells.mean(1)
    months = cells.reshape(-1, 12, 24).mean(2)
    _, pp, pc = trend(yearly)
    return {
        "yearly plain": pp < 0.05,
        "yearly corrected": pc < 0.05,
        "months (BH)": bh_any(trend(months)[2]),
        "cells (BH)": bh_any(trend(cells)[2]),
    }


def diff_score(x):
    n = x.shape[-2]
    h = n // 2
    return np.sqrt(((x[..., n - h :, :].mean(-2) - x[..., :h, :].mean(-2)) ** 2).mean(-1))


def diff_p(cells, perms=PERMS):
    n = cells.shape[0]
    idx = np.argsort(RNG.random((perms, n)), axis=1)
    null = diff_score(cells[idx])
    return (1 + (null >= diff_score(cells)).sum()) / (perms + 1)


def detrend(cells):
    n = cells.shape[0]
    t = np.arange(n) - (n - 1) / 2
    slope = trend(cells)[0]
    return cells - cells.mean(0) - slope * t[:, None, None]


def shuffle(n, block):
    if block == 1:
        return RNG.permutation(n)
    blocks = [np.arange(i, min(i + block, n)) for i in range(0, n, block)]
    return np.concatenate([blocks[k] for k in RNG.permutation(len(blocks))])


def test_false_alarms(data):
    print("== Test 1: false alarms (detrended, shuffled years), share of runs 'detected'")
    for block, name in [(1, "years shuffled"), (3, "3-year blocks shuffled")]:
        print(f"-- {name}")
        for n in WINDOWS:
            hits = {}
            for site in SITES:
                resid, tower = data[site]["resid"], data[site]["tower"]
                total = resid.shape[0]
                for k in range(RUNS):
                    s = RNG.integers(0, total - n + 1)
                    w = resid[s : s + n, :, tower][shuffle(n, block)]
                    for key, v in verdicts(w).items():
                        hits[key] = hits.get(key, 0) + bool(v)
                    if k < RUNS_DIFF:
                        hits["difference"] = hits.get("difference", 0) + (diff_p(w) < 0.05)
            line = ", ".join(
                f"{k} {v / (len(SITES) * (RUNS_DIFF if k == 'difference' else RUNS)):.1%}" for k, v in hits.items()
            )
            print(f"{n:2d} years: {line}")


def test_power(data):
    print("\n== Test 2: power on real warming, every window in 1979-2025")
    for site in SITES:
        cells, tower = data[site]["cells"], data[site]["tower"]
        x = cells[:, :, tower]
        slope, _, p = trend(x.mean(1))
        print(f"{site:8s} 1979-2025 yearly slope {slope * 10:+.2f} K per decade, corrected p {p:.1e}")
    for n in WINDOWS:
        hits, n_win, dev, per_site = {}, 0, [], []
        for site in SITES:
            cells, tower = data[site]["cells"], data[site]["tower"]
            x = cells[:, :, tower]
            full = trend(x.mean(1))[0]
            found = 0
            for s in range(x.shape[0] - n + 1):
                w = x[s : s + n]
                for key, v in verdicts(w).items():
                    hits[key] = hits.get(key, 0) + bool(v)
                    found += key == "yearly corrected" and bool(v)
                hits["difference"] = hits.get("difference", 0) + (diff_p(w) < 0.05)
                dev.append(abs(trend(w.mean(1))[0] - full) / abs(full))
                n_win += 1
            per_site.append(f"{site} {found / (x.shape[0] - n + 1):.0%}")
        line = ", ".join(f"{k} {v / n_win:.0%}" for k, v in hits.items())
        print(f"{n:2d} years ({n_win} windows): {line}; slope off the long-term one by median {np.median(dev):.0%}")
        print(f"   yearly corrected by site: {', '.join(per_site)}")


def test_tiles(data, runs=1000):
    print("\n== Test 3: tiles, yearly corrected test over 1979-2025")
    for site in SITES:
        cells, resid = data[site]["cells"], data[site]["resid"]
        yearly = cells.mean(1)
        share = (trend(yearly)[2] < 0.05).mean()
        ry = resid.mean(1)
        null = np.array([(trend(ry[RNG.permutation(ry.shape[0])])[2] < 0.05).mean() for _ in range(runs)])
        print(
            f"{site:8s} detected at {share:.0%} of {yearly.shape[1]} points; "
            f"shuffled years: mean {null.mean():.1%}, 95th percentile {np.quantile(null, 0.95):.0%}, "
            f"above 20% in {(null > 0.2).mean():.1%} of runs"
        )


def test_hours(data):
    print("\n== Test 4: slope by local solar hour, 1979-2025, K per decade")
    for site in SITES:
        cells, tower, lon = data[site]["cells"], data[site]["tower"], data[site]["lon"]
        x = cells[:, :, tower].reshape(-1, 12, 24).mean(1)  # (years, UTC hour)
        x = np.roll(x, int(round(((lon + 180) % 360 - 180) / 15)), axis=1)  # local hour
        slope, _, _ = trend(x)
        night, day = x[:, 0:6].mean(1), x[:, 11:17].mean(1)
        s, _, p = trend(day - night)
        print(
            f"{site:8s} by hour: " + " ".join(f"{v * 10:+.2f}" for v in slope[::3])
            + f" (hours 0,3,..,21); day (11-16) minus night (0-5) changes {s * 10:+.2f} K per decade, corrected p {p:.2f}"
        )


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    data = {}
    for site in SITES:
        cells, tower, lon = load(folder, site)
        data[site] = {"cells": cells, "tower": tower, "lon": lon, "resid": detrend(cells)}
    test_false_alarms(data)
    test_power(data)
    test_tiles(data)
    test_hours(data)
