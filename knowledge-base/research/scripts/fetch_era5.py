"""Download the ERA5 2 m temperature tile (12 x 12 points, 3 x 3 degrees, one
storage chunk) around a flux tower from Earthmover's public Icechunk copy
(single/temporal layout) and reduce it to year x month x hour means, UTC.

Output: <out>/<site>.npz with
  mean  (years, 12, 24, 12, 12) float32, kelvin
  count (years, 12, 24, 12, 12) uint8, days in each mean
  years, lat, lon, tower (row and column of the tower point in the tile)

Usage: python fetch_era5.py <out_dir> <site>
Needs: icechunk, xarray, zarr, numcodecs[pcodec]
"""

import sys
from pathlib import Path

import icechunk
import numpy as np
import xarray as xr

from fetch_tiles import SITES

FIRST_YEAR, LAST_YEAR = 1940, 2025
TILE = 12


def open_t2m():
    storage = icechunk.s3_storage(
        bucket="earthmover-icechunk-era5", prefix="icechunkV2", region="us-east-1", anonymous=True
    )
    session = icechunk.Repository.open(storage).readonly_session("main")
    ds = xr.open_zarr(session.store, group="single/temporal", consolidated=False, chunks=None)
    return ds.t2m


def main(out, site):
    out.mkdir(parents=True, exist_ok=True)
    t2m = open_t2m()
    lat, lon = t2m.latitude.values, t2m.longitude.values
    a, o = SITES[site]
    i = int(np.argmin(abs(lat - a)))
    j = int(np.argmin(abs(lon - (o % 360))))
    ci, cj = i // TILE, j // TILE
    rows, cols = slice(ci * TILE, (ci + 1) * TILE), slice(cj * TILE, (cj + 1) * TILE)

    time = t2m.valid_time.values
    keep = (time >= np.datetime64(f"{FIRST_YEAR}-01-01")) & (time < np.datetime64(f"{LAST_YEAR + 1}-01-01"))
    first, last = np.flatnonzero(keep)[[0, -1]]
    years = np.arange(FIRST_YEAR, LAST_YEAR + 1)
    total = np.zeros((len(years), 12, 24, TILE, TILE))
    count = np.zeros((len(years), 12, 24, TILE, TILE), np.uint16)

    step = 8736 * 4
    for start in range(first, last + 1, step):
        stop = min(start + step, last + 1)
        v = t2m.isel(valid_time=slice(start, stop), latitude=rows, longitude=cols).values
        t = time[start:stop]
        y = t.astype("datetime64[Y]").astype(int) + 1970 - FIRST_YEAR
        m = t.astype("datetime64[M]").astype(int) % 12
        h = (t - t.astype("datetime64[D]")).astype("timedelta64[h]").astype(int)
        ok = np.isfinite(v)
        np.add.at(total, (y, m, h), np.where(ok, v, 0))
        np.add.at(count, (y, m, h), ok)
        print(site, str(t[-1])[:10], flush=True)

    with np.errstate(invalid="ignore"):
        mean = (total / count).astype(np.float32)
    np.savez_compressed(
        out / f"{site}.npz",
        mean=mean,
        count=np.minimum(count, 255).astype(np.uint8),
        years=years,
        lat=lat[rows],
        lon=lon[cols],
        tower=np.array([i % TILE, j % TILE]),
    )
    print(site, "saved", flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2])
