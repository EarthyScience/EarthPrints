"""Event and false-alarm checks for the anomaly fingerprint (protocol in
docs/research/anomaly-check.md). Reads the tiles written by fetch_tiles.py.

Usage: python anomaly_check.py <tiles_dir>
"""

import sys
from pathlib import Path

import numpy as np

FIRST_YEAR = 2001
JJA = [(0, 5), (0, 6), (0, 7)]
SON = [(0, 8), (0, 9), (0, 10)]
JFM = [(0, 0), (0, 1), (0, 2)]
DJF = [(0, 11), (1, 0), (1, 1)]  # season year s covers Dec s to Feb s+1

# (site, label, season year, window)
EVENTS = [
    ("hainich", "Hainich 2003 Jun-Aug", 2003, JJA),
    ("hainich", "Hainich 2018 Jun-Aug", 2018, JJA),
    ("iowa", "Iowa 2012 Jun-Aug", 2012, JJA),
    ("amazon", "Amazon 2015 Sep-Nov", 2015, SON),
    ("amazon", "Amazon 2016 Jan-Mar", 2016, JFM),
    ("kruger", "Kruger 2015/16 Dec-Feb", 2015, DJF),
]
SITES = ["hainich", "harvard", "amazon", "yakutsk", "kruger", "iowa"]
RNG = np.random.default_rng(20261122)


def load(tiles, site):
    d = np.load(tiles / f"{site}.npz")
    mean = d["mean"].astype(np.float64)  # (year, month, hour, row, col)
    ny = mean.shape[0]
    flat = mean.reshape(ny, 12, 24, -1)
    land = np.isfinite(flat).all(axis=(0, 1, 2))
    tower = int(d["tower"][0]) * mean.shape[4] + int(d["tower"][1])
    return flat, land, tower, d["lat"], d["lon"], d["tower"]


def window_cube(flat, window):
    """(seasons, cells, pixels) for a window that may cross the year end."""
    span = max(dy for dy, _ in window)
    n = flat.shape[0] - span
    parts = [flat[dy : dy + n, m] for dy, m in window]  # each (n, 24, P)
    return np.concatenate(parts, axis=1)


def loo_scores(x):
    """x: (years, cells, ...). Root mean square of leave-one-out z, and mean anomaly."""
    n = x.shape[0]
    s, ss = x.sum(0), (x * x).sum(0)
    others_mean = (s - x) / (n - 1)
    others_var = (ss - x * x - (n - 1) * others_mean**2) / (n - 2)
    sd = np.sqrt(np.maximum(others_var, 1e-12))
    anom = x - others_mean
    z = anom / sd
    return np.sqrt((z * z).mean(1)), anom.mean(1)


def ranks_desc(score):
    """Rank 1 = largest along axis 0."""
    order = np.argsort(-score, axis=0)
    r = np.empty_like(order)
    np.put_along_axis(r, order, np.arange(1, score.shape[0] + 1)[:, None], axis=0)
    return r


def test_events(tiles):
    print("== Tests 1 and 2: event windows")
    rows = []
    for site, label, year, window in EVENTS:
        flat, land, tower, *_ = load(tiles, site)
        cube = window_cube(flat, window)
        score, signed = loo_scores(cube)  # (seasons, P)
        r = ranks_desc(score)
        k = year - FIRST_YEAR
        n = cube.shape[0]
        top1 = (r[:, land] == 1).mean(1)
        top3 = (r[:, land] <= 3).mean(1)
        others = np.delete(np.arange(n), k)
        pct1 = (top1[others] >= top1[k]).mean()
        pct3 = (top3[others] >= top3[k]).mean()
        tw_rank = int(r[k, tower])
        rows.append((site, n, tw_rank))
        print(
            f"{label:24s} tower rank {tw_rank:2d}/{n}  z-rms {score[k, tower]:.2f}  "
            f"anom {signed[k, tower]:+.3f}  | tile ({land.sum()} px): "
            f"rank 1 in {top1[k]:.0%}, top 3 in {top3[k]:.0%}; "
            f"other years: rank 1 median {np.median(top1[others]):.0%} max {top1[others].max():.0%}, "
            f"top 3 median {np.median(top3[others]):.0%} max {top3[others].max():.0%}; "
            f"share of other years at least as high: {pct1:.2f} (rank 1), {pct3:.2f} (top 3)"
        )
    obs_top3 = sum(r <= 3 for _, _, r in rows)
    obs_sum = sum(r for _, _, r in rows)
    sims = 100_000
    top3_null = np.zeros(sims, int)
    sum_null = np.zeros(sims, int)
    for site in dict.fromkeys(s for s, _, _ in rows):
        group = [n for s, n, _ in rows if s == site]
        n = min(group)
        draws = np.argsort(RNG.random((sims, n)), axis=1)[:, : len(group)] + 1
        top3_null += (draws <= 3).sum(1)
        sum_null += draws.sum(1)
    print(
        f"Combined: {obs_top3} of {len(rows)} in the top 3, p = {(top3_null >= obs_top3).mean():.4f}; "
        f"sum of ranks {obs_sum}, p = {(sum_null <= obs_sum).mean():.4f}"
    )


def rotations(n, sims):
    """Random orthogonal maps of n centred years onto n centred years (rotation test,
    Langsrud 2005). They keep the cell-by-cell sample covariance exactly. Random
    mixtures with Gaussian weights do not: with 21 years and 288 cells their top year
    comes out too large and nothing ever stands out, even in pure noise."""
    basis = np.linalg.qr(np.eye(n) - 1.0 / n)[0][:, : n - 1]
    q, r = np.linalg.qr(RNG.standard_normal((sims, n - 1, n - 1)))
    q *= np.sign(np.diagonal(r, axis1=1, axis2=2))[:, None, :]
    return basis @ q @ basis.T


def test_label(tiles, sims_tower=1000, sims_tile=200):
    print("\n== Test 3: does the most unusual whole year stand out?")
    for site in SITES:
        flat, land, tower, *_ = load(tiles, site)
        x = flat.reshape(flat.shape[0], 288, -1)
        score, signed = loo_scores(x)
        top = np.argmax(score, 0)
        idx = np.flatnonzero(land)
        beats = []
        for p in idx:
            sims = sims_tower if p == tower else sims_tile
            a = x[:, :, p] - x[:, :, p].mean(0)
            y = np.einsum("sij,jc->sic", rotations(a.shape[0], sims), a)
            null_top = loo_scores(np.moveaxis(y, 0, -1))[0].max(0)
            q95 = np.quantile(null_top, 0.95)
            beats.append(score[top[p], p] > q95)
            if p == tower:
                sr = np.argsort(-score[:, p])
                print(
                    f"{site:8s} tower: top years "
                    + ", ".join(f"{FIRST_YEAR + i} ({score[i, p]:.2f}, {signed[i, p]:+.3f})" for i in sr[:3])
                    + f"; simulated top year median {np.median(null_top):.2f}, 95th {q95:.2f}; "
                    f"stands out: {score[top[p], p] > q95}"
                )
        tops = np.bincount(top[idx], minlength=flat.shape[0])
        common = np.argsort(-tops)[:3]
        print(
            f"{'':8s} tile: top year stands out in {np.mean(beats):.0%} of {len(idx)} pixels; "
            "most common top years "
            + ", ".join(f"{FIRST_YEAR + i} ({tops[i] / len(idx):.0%})" for i in common)
        )


if __name__ == "__main__":
    tiles = Path(sys.argv[1])
    test_events(tiles)
    test_label(tiles)
