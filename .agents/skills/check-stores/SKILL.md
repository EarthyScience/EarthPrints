---
name: check-stores
description: Open every example store in a real browser, pick one cell and confirm its series plots, or check one store by URL. Use after any change to the data layer (src/lib/zarr, src/hooks/useCellSeries.ts, src/lib/plots), after updating packages, before offering a new example store in src/lib/constants/datasets.ts, and whenever AGENTS.md asks for "the store testers".
---

# Check stores

`scripts/check-stores.mjs` drives the running app with Playwright: for each store in `DATASET_PRESETS` it opens `/map?store=…&var=…`, picks a point through the search box, waits for the plot and reports `plotted`, `timeout` or the alert text, with the time taken. It exits 1 when any store fails or the page throws.

## Run

```bash
npm run dev                                   # in another terminal
node scripts/check-stores.mjs                 # all examples at 51, 10.5
node scripts/check-stores.mjs --only CESM2    # examples whose label contains CESM2
node scripts/check-stores.mjs --point "-2.6, -60.2"   # another cell (lat, lon)
node scripts/check-stores.mjs --shots /tmp/shots       # keep a screenshot per store
node scripts/check-stores.mjs --store https://… --variable t2m   # any store
```

Set `EARTHPRINTS_URL` to check a preview deployment instead of localhost. `CORS` only shows up there: localhost often gets an answer a deployed origin does not.

## Reading the result

- All `plotted`: report the table as is. Times of 6 to 11 s are normal; NOAA GFS takes 40 to 75 s.
- `alert: … downloads …`: the store's time chunks are too short for one point (see `knowledge-base/decisions/0005-offer-only-stores-that-plot.md`). For an existing example after a code change, that is a regression.
- `timeout`: open the screenshot (`--shots`) before guessing. A store can be slow on a given day; rerun that one store with `--only` before calling it broken.
- Page errors are printed under the store. Any page error fails the run.

## Comparing values

A plot that draws is not proof the numbers are right. For changes to decoding, time handling or binning, also compare one cell against `main`: export the CSV from both builds and diff them, or read the same cell with Python (`xarray.open_zarr`) and compare a few values. Say which you did in the PR.

## Adding an example store

Before adding to `DATASET_PRESETS`:

1. `curl -sI -H "Origin: https://earth-prints.vercel.app" <store>/zarr.json` (or `.zmetadata`) must return `Access-Control-Allow-Origin`.
2. Time steps per chunk × years asked for must stay under `MAX_CHUNKS_PER_SERIES` downloads.
3. `node scripts/check-stores.mjs --store <url> --variable <name>` must plot.

Write the description in the existing format: `"<what>, <step>, <resolution>, <years>"`.
