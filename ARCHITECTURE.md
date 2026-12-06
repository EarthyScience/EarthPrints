# Architecture

A map of the code: where things live and how a click becomes a plot. It names files and functions rather than explaining them, so it stays true while the code changes. Read the doc comment at the top of a file for the detail.

## The app in one paragraph

Everything runs in the browser; there is no backend. The user opens a public Zarr v2 or v3 store (FLUXCOM-X-BASE NEE by default) and clicks a cell on the map. The app downloads the chunks that hold that cell's time series, resamples them onto one shape (days by steps per day), and draws a line plot and a fingerprint. Exports (CSV, XLSX, PDF, PNG badge, zip) are built in the browser from the same series.

## Folders

```
src/
  app/                 Next.js routes: / redirects to /map; relief-render is a dev-only page for scripts/relief-tiles
  components/
    map/               ReliefMap (MapLibre map and the state owner), search, controls, tour, selection overlay
    panels/            Floating panels: DatasetPanel (open a store), CellPanel and CellView (plots for the clicked cell),
                       CellExport, SettingsPanel, HelpPanel, and the small fields (YearPicker, ScaleField, ...)
    data/              DataView: the full-screen "Data" view of the same cell
    plots/             FingerprintPlot (canvas), TimeSeriesPlot (Recharts), MapSideTooltip
    layout/            MapToolbar
    ui/                shadcn components
  hooks/               useCellSeries (open store, read series), useSeriesDisplay (units, views, scales),
                       useCellExport, useMapSettings, useGeolocation
  lib/
    zarr/              Data layer: open a store, describe its axes, read chunks, decode time
    plots/             Binning and plot geometry: timeBins, lineSeries, fingerprint, fingerprintAnomaly, margins
    map/               Map style, relief, selection layers, colour maps and colour scales
    export/            CSV, XLSX, PDF, PNG and zip builders, plus off-screen capture of the plots and map
    settings/          Persisted user settings (colour map, patch window, temperature unit)
    search/            Geocoding and search history
    cache/             LRU cache used by the chunk reader
    constants/         Default store, example stores (datasets.ts), tour and site text
  types/               Shared types (GridSpec, MapSelection)
scripts/relief-tiles/  Builds the pre-rendered relief tiles
scripts/check-stores.mjs, pr-screenshots.mjs, browser/
                       Browser checks and PR screenshots against the running app
knowledge-base/        Research notes and decisions
```

## Data flow

```
URL (?store=&var=&sel=)  or  DatasetPanel  or  an example in constants/datasets.ts
  │  readSourceFromUrl / writeSourceToUrl        lib/zarr/sourceUrl.ts
  ▼
openDataset(url, variable)                       lib/zarr/dataset.ts
  │  normalizeStoreUrl, inferLayout (which axis is time, hour, lat, lon, extra),
  │  CF decoding (scale, offset, fill), buildTimeAxis + decodeCfTimes (calendars)
  ▼
new ZarrChunkReader(store, options)              lib/zarr/ZarrChunkReader.ts
  │  click → grid cell → native chunk indices    lib/zarr/chunks.ts, lib/map/geogrid.ts
  │  checks the download budget (MAX_CHUNKS_PER_SERIES, MAX_SERIES_BYTES) and throws SeriesBudgetError
  │  fetches chunks with progress and abort      lib/zarr/store.ts
  │  decodes them in a Web Worker                lib/zarr/chunk.worker.ts, chunkWorkerClient.ts
  │  keeps a patch of cells around the click     lib/zarr/patch.ts, lib/settings/patchWindow.ts
  │  caches decoded patches                      lib/cache/lru.ts
  │  resampleToDays → Float32Array (days × slotsPerDay), NaN where missing
  ▼
useCellSeries                                    hooks/useCellSeries.ts
  ▼
useSeriesDisplay                                 hooks/useSeriesDisplay.ts
  │  temperature unit, local or UTC clock (lib/zarr/localTime.ts), plot view, scale,
  │  fingerprint view (values, typical year, difference)
  ├─► TimeSeriesPlot ← lineSeries               lib/plots/lineSeries.ts, timeBins.ts
  ├─► FingerprintPlot ← fingerprintGrid         lib/plots/fingerprint.ts, fingerprintAnomaly.ts
  │                    colours from fingerprintColorScale   lib/map/fingerprintScale.ts
  └─► useCellExport → csv, xlsx, pdf, badge, zip   lib/export/
```

`ReliefMap` owns the map, the selection and the series (`useCellSeries`). `CellPanel` and `DataView` each call `useSeriesDisplay` for their own view of the same series.

## Things that hold across the code

- **One shape for every store.** Whatever the store's time step (hourly, 3-hourly, 8-daily, monthly), `resampleToDays` turns it into `days × slotsPerDay`. Plots and exports only see that shape. `TimeAxis` (`lib/zarr/timeAxis.ts`) says how it was built.
- **Missing data is `NaN`.** Fill values, values outside the valid range, masked cells and the edge hours created by the local-time shift are all `NaN`. Guard arithmetic with `Number.isFinite`.
- **Download limits.** A series that needs more than `MAX_CHUNKS_PER_SERIES` (400) downloads or `MAX_SERIES_BYTES` (2 GB) is refused with `SeriesBudgetError`, and the panel offers to load the first days that fit. Stores with one or a few time steps per chunk hit this quickly, which is why they are not offered as examples.
- **Calendars.** Model calendars (noleap, 360_day, all_leap, proleptic) are decoded in `lib/zarr/cfTime.ts`; `lib/zarr/utc.ts` handles years before 100.
- **Colour scales are diverging around zero.** `fingerprintColorScale(id)` returns `(value, negMax, posMax) => colour`; take both extents from `asymmetricExtents` or `symmetricAbsMax`. The PDF always uses the light default (`defaultColormapId(true)`, vik); the PNG badge uses the user's palette; CSV and XLSX carry no colours.
- **Typical year and difference.** `lib/plots/fingerprintAnomaly.ts` computes the typical year (mean, median, spread across the selected years), each year's difference from it, and the ranking of unusual years. Days of the year sit on a leap-year calendar so 1 March always shares a column.
- **Provenance in every export.** `lib/export/provenance.ts` builds one record (store, variable, cell, years, clock, units) that the CSV comment lines, the XLSX metadata sheet and the PDF all use.

## Settings kept in the browser

| Key | Where |
| --- | --- |
| `earthprints-theme` | `lib/theme.ts` |
| `earthprints:colormap` | `lib/settings/colormap.ts` |
| `earthprints:patch-window` | `lib/settings/patchWindow.ts` |
| `earthprints:temperature-unit` | `lib/settings/temperatureUnit.ts` |
| `earthprints:search-history` | `lib/search/history.ts` |
| `earthprints_guide_seen` (cookie) | `lib/tour.ts` |

## Tests and CI

Unit tests sit next to the code as `*.test.ts` and run with vitest. On every pull request `.github/workflows/ci.yml` calls `verify.yml` (lint, tests, build), then deploys a Vercel preview and comments its URL on the pull request. Dependabot pull requests and forks get no preview.
