# Forecast approach swarm (EarthPrints issue #129)

FC=<scratchpad>/forecast

## Context
EarthPrints (repo <repo>, Next.js, runs fully in the browser, no backend)
shows a "fingerprint" per map cell: a heatmap of hourly NEE (net ecosystem exchange, FLUXCOM-X-BASE,
0.05°, hourly, 2001 to 2021, µmol CO2 m-2 s-1, negative = uptake) as hour-of-day × day, and per-year
monthly fingerprints (12 months × 24 hours per year). Issue #129 asks to add a forecast to these plots.
The owner listed four options and asked the BGC Jena supervisor which to use:

1. Theil–Sen trend per month × hour cell, extended forward
2. Least-squares trend per cell, with standard prediction intervals
3. ARIMA / ETS (or Prophet) on the monthly series
4. Real model data: CMIP6 land-carbon output (e.g. nbp, nep, gpp) under emission scenarios

Your job is to give evidence, not opinions, about which is best for this app.

## Rules
- Do NOT edit anything under <repo>. Read it if useful
  (src/lib/plots/fingerprint.ts, src/hooks/useSeriesDisplay.ts, the plan in
  <plan file>).
- Work only in $FC/work/<your-id>/. Write your report to $FC/reports/<your-id>.md.
- Python: $FC/.venv/bin/python (numpy, scipy, statsmodels, pandas, xarray, zarr 3, fsspec, aiohttp).
  Install more with `uv pip install --python $FC/.venv/bin/python <pkg>` if you really need it.
- Plain English, no em dashes, short sentences. Put numbers in tables.

## Shared data (already extracted from the real store)
$FC/data/<site>_hourly.npz: `nee` (7670 days × 24 UTC hours, float32), `dates` (YYYY-MM-DD), `lat`, `lon`.
$FC/data/<site>_month_hour.npy: (21 years × 12 months × 24 hours) monthly means, years 2001..2021.
Sites: hainich_de (temperate beech), harvard_us (temperate mixed), amazon_br (tropical rainforest),
yakutsk_ru (boreal larch), kruger_za (savanna), iowa_us (cropland).

## Shared evaluation protocol (approach testers must follow it exactly)
Work on the month × hour grid (that is what the app would project).
- Split A: train 2001..2016, test 2017..2021 (horizons 1..5 years).
- Split B, rolling origin: train on 2001..Y, test Y+1..Y+5, for Y = 2010, 2012, 2014, 2016.
- Also test a short-history case: train only on the last 8 years before the test window
  (users often select few years).
- Metrics per site, then the median over sites:
  - RMSE and MAE over all month × hour cells of the test years
  - error in the annual mean NEE per test year (sign matters: sink vs source)
  - skill vs the climatology baseline: 1 - RMSE_method / RMSE_climatology
  - 95% interval coverage (share of test values inside the band) and mean band width
- Baselines every tester computes and reports alongside their method:
  - climatology: mean of the training years per cell, band = ± 1.96 × std across training years
  - persistence: last training year repeated
- Runtime per cell grid (12 × 24) and an estimate of whether it runs in a browser in TypeScript
  in under ~100 ms, with roughly how much code or which npm package.

## Report format ($FC/reports/<id>.md)
ID, APPROACH or PERSONA, then:
1. Verdict in two sentences.
2. Tables of the numbers (approach testers) or the scored criteria (reviewers).
3. What goes wrong, with concrete cases (site, month, year).
4. What the app would have to show to be honest about it (label, band, minimum years).
5. Recommendation: use / use with conditions / do not use.
