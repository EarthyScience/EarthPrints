# Trend swarm (EarthPrints issue #129: trends across years)

FC=<scratchpad>/forecast

## Context
EarthPrints (repo <repo>, Next.js, runs fully in the browser, no backend)
shows per cell a "fingerprint": hour-of-day × day heatmap, plus per-year monthly fingerprints
(12 months × 24 hours per year, already shipped in #160). Issue #129 asks for **trends across years**
from these per-year fingerprints. Forecasting was tested in a first swarm (reports/a1..a4, p1..p5) and
rejected: FLUXCOM NEE has no significant trend in its annual mean at six sites. Read reports/p2.md and
reports/p5.md for what that swarm learned about significance, power and pooling.

The question now: **which observed-trend views can the app show, and which give a user real insight?**
The app opens any Zarr store (branch feat/any-zarr-store): hourly, 3-hourly, 6-hourly, daily, 8-daily
and monthly data, 8 to 165+ years, temperature, precipitation, carbon fluxes, SST. A trend view must
work, or switch itself off with a clear reason, on all of them.

## Rules
- Do NOT edit anything under <repo> (read it if useful:
  src/lib/plots/fingerprint.ts, src/lib/plots/timeBins.ts, src/hooks/useSeriesDisplay.ts).
- Work only in $FC/work/<your-id>/. Report to $FC/reports/<your-id>.md.
- Python: $FC/.venv/bin/python (numpy, scipy, statsmodels, pandas, xarray). `uv pip install --python
  $FC/.venv/bin/python <pkg>` if you need more (for example pymannkendall).
- Plain English, short sentences, no em dashes. Numbers in tables.

## Data
- FLUXCOM NEE: $FC/data/<site>_hourly.npz (`nee` 7670 days × 24 UTC hours, `dates`) and
  $FC/data/<site>_month_hour.npy (21 years × 12 × 24). Sites: hainich_de, harvard_us, amazon_br,
  yakutsk_ru, kruger_za, iowa_us. µmol CO2 m-2 s-1, negative = uptake.
- Other stores: $FC/data_other/<name>.npz with `values`, `times` (ISO strings), `units`, `meta` (JSON).
  - cesm2_tas_<site>: CESM2 historical monthly 2 m temperature, 1850 to 2014 (a real warming trend).
  - power_t2m_<site>, power_prectotcorr_<site>: NASA POWER MERRA-2 monthly, 2001 onward (the last
    years can be empty pre-allocated months: drop NaN).
  - esdc_gro_<site> (GPP) and esdc_air_<site> (air temperature): ESDC 8-daily, about 1979 to 2021.
  - mur_sst_north_atlantic, mur_sst_tasman_sea: MUR daily SST 2002 to 2020.
  Some files may be missing if a store failed to download; say so and use what exists.

## Shared evaluation protocol (method testers)
For your method, on the FLUXCOM sites and on at least two other-store families:
1. False alarms: shuffle whole years (keep each year's seasonal shape intact), 500+ shuffles, and report
   how often the method flags a trend. Target is about 5% at p < 0.05. Also with block shuffles if
   neighbouring years are correlated.
2. Power: add a known linear drift (several sizes, in units of the year-to-year std) to the real data
   and report the smallest drift detected 80% of the time, for 8, 15 and 21 years of data.
3. Known events: does it make known events visible? For example 2003 and 2018 European droughts
   (hainich_de), 2012 US Midwest drought (iowa_us), 2015/16 El Niño (amazon_br), and the warming
   trend in cesm2_tas (should be detected), SST warming at mur_sst.
4. Results on the real data: what the method says at each site and store, in one line per case.
5. Browser cost: TypeScript effort, runtime per pick (data already loaded), any npm package.
6. How it fits each time step (hourly / 6-hourly / daily / 8-daily / monthly) and record length.
7. Mock the view: one PNG (matplotlib is fine, install it) of what the user would see for one
   FLUXCOM site and one other store. Put it in your work folder and reference it.

## Report format
ID, METHOD or PERSONA, then:
1. Verdict in two sentences: what insight the user gets, and when it is trustworthy.
2. Tables for the protocol steps.
3. Where it misleads, with concrete cases.
4. What the app must show for it to be honest (label, minimum years, when to hide it).
5. Recommendation: ship first / ship later / do not ship.
