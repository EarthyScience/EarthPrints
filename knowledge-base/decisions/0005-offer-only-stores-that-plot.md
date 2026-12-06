# 0005. Example stores must plot a point's series

Status: accepted, 2026-11-28. Built in #170, after review by @lazarusA ("stores with bad time axis chunking should not be offered please. Only those we can actually plot.").

## Context

The Data panel lists example stores so nobody has to find a URL first. Two of the stores tested for #170 opened but could not plot in practice. ACE2S keeps one time step per chunk, so one point's series needs 1,453 downloads, up to 4.1 GB. MUR SST keeps five days per chunk: one year takes about 180 MB and 20 s, and two or three years hit the limit. ARCO-ERA5 and gridMET send no CORS headers, so a browser cannot read them at all.

## Decision

A store is offered as an example only when all of these hold:

- It answers a browser request from the deployed origin (CORS).
- One point's series for the default years fits in the download limits: at most 400 chunk downloads and 2 GB (`MAX_CHUNKS_PER_SERIES`, `MAX_SERIES_BYTES`). In practice this means many time steps per chunk.
- A cell plots in the browser. `scripts/check-stores.mjs` checks every example.

Other stores still open by URL; the app explains the limit when a store is too slow.

## Options rejected

- **Offer every store that opens.** The first click on ACE2S ends in an error, which reads as a broken app.
- **A proxy for stores without CORS.** Moves traffic and cost to our server, and the app is meant to run fully in the browser.

## Reconsider when

The reader can fetch partial chunks (sharded stores with small inner chunks along time), which would make one-step-per-chunk stores cheap to read for a point.

## Code

`DATASET_PRESETS` in `src/lib/constants/datasets.ts`, the limits in `src/lib/zarr/ZarrChunkReader.ts`.
