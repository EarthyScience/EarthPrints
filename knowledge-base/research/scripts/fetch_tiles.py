"""Download the FLUXCOM-X-BASE NEE tile (40 x 40 pixels, 2 x 2 degrees) around each
flux tower and reduce it to year x month x hour means.

Output per site: <out>/<site>.npz with
  mean  (21, 12, 24, 40, 40) float32, NaN where a month has no data
  count (21, 12, 24, 40, 40) uint8, days that went into each mean
  lat, lon (40,)  pixel centres
  tower (2,)      in-tile row and column of the tower pixel

Usage: python fetch_tiles.py <out_dir>
"""

import sys
import urllib.request
from datetime import date, timedelta
from pathlib import Path

import numcodecs
import numpy as np

URL = "https://swift.dkrz.de/v1/dkrz_a1e106384d7946408b9724b59858a536/fluxcom-x/FLUXCOMxBase/NEE"

# FLUXNET tower coordinates. Only DE-Hai, US-Ha1 and BR-Sa1 are in the FLUXCOM-X
# training set; the other three towers are not.
SITES = {
    "hainich": (51.0792, 10.4522),  # DE-Hai, beech
    "harvard": (42.5378, -72.1715),  # US-Ha1, mixed forest
    "amazon": (-2.8567, -54.9589),  # BR-Sa1, rainforest
    "yakutsk": (62.2550, 129.1680),  # RU-SkP, larch
    "kruger": (-25.0197, 31.4969),  # ZA-Kru, savanna
    "iowa": (41.9749, -93.6906),  # US-Br1, maize and soy
}

TILE = 40
T_CHUNK = 1461
N_TIME = 7670
FIRST_YEAR = 2001
N_YEARS = 21
BLOSC = numcodecs.Blosc()


def get(path):
    with urllib.request.urlopen(f"{URL}/{path}", timeout=300) as r:
        return r.read()


def axis(name):
    return np.frombuffer(BLOSC.decode(get(f"{name}/0")), "<f8")


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    lat, lon = axis("lat"), axis("lon")
    days = [date(FIRST_YEAR, 1, 1) + timedelta(int(d)) for d in range(N_TIME)]
    year = np.array([d.year - FIRST_YEAR for d in days])
    month = np.array([d.month - 1 for d in days])

    for site, (a, o) in SITES.items():
        dest = out / f"{site}.npz"
        if dest.exists():
            continue
        i, j = int(np.argmin(abs(lat - a))), int(np.argmin(abs(lon - o)))
        ci, cj = i // TILE, j // TILE
        total = np.zeros((N_YEARS, 12, 24, TILE, TILE), np.float64)
        count = np.zeros((N_YEARS, 12, 24, TILE, TILE), np.uint16)
        for ct in range((N_TIME + T_CHUNK - 1) // T_CHUNK):
            raw = BLOSC.decode(get(f"NEE/{ct}.0.{ci}.{cj}"))
            block = np.frombuffer(raw, "<f4").reshape(T_CHUNK, 24, TILE, TILE)
            t0 = ct * T_CHUNK
            n = min(T_CHUNK, N_TIME - t0)
            for k in range(n):
                v = block[k]
                ok = np.isfinite(v)
                y, m = year[t0 + k], month[t0 + k]
                total[y, m] += np.where(ok, v, 0)
                count[y, m] += ok
            print(site, "chunk", ct, "done", flush=True)
        with np.errstate(invalid="ignore"):
            mean = (total / count).astype(np.float32)
        np.savez_compressed(
            dest,
            mean=mean,
            count=count.astype(np.uint8),
            lat=lat[ci * TILE : (ci + 1) * TILE],
            lon=lon[cj * TILE : (cj + 1) * TILE],
            tower=np.array([i % TILE, j % TILE]),
        )
        print(site, "saved", flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
