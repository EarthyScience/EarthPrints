# Forecasts for the fingerprint plots (issue #171)

Research run on 2026-11-03 to choose a forecast method for #129's "later" forecast part, now tracked in #171. Four agents tested one option each on FLUXCOM-X-BASE NEE at six sites (Hainich, Harvard, Amazon, Yakutsk, Kruger, Iowa), and five reviewers judged the results. Full reports are in `reports/` (a1 to a4 testers, p1 to p5 reviewers).

## Test

Each method was trained on past years and predicted the next 1 to 5 years: train 2001 to 2016, rolling starts at 2010, 2012, 2014 and 2016, and an 8-year history. The benchmark was the average of the training years per month × hour cell. Score = 1 - error of the method / error of the average (0 is equal, below 0 is worse).

| Option | Score, 16 years | Score, 8 years | 95% band holds | Browser |
|---|---|---|---|---|
| Theil-Sen trend | -0.15 | -0.45 | 82% | under 5 ms |
| Least squares | -0.10 | -0.53 | 94% | yes |
| ARIMA / ETS | 0.00 | 0.00 | 84 to 87% | `arima` npm only, one maintainer |
| CMIP6 models (delta method) | -0.07 to -0.16 | not tested | 77 to 90% | 55 to 470 MB per pick |

## Why

No site has a significant trend in its yearly mean over 2001 to 2021 (p 0.23 to 1.00). Only 0 to 15% of cells have a significant slope, against up to 6% by chance. ARIMA/ETS settles on a fixed seasonal pattern and reproduces the average. CMIP6 models sit near carbon neutral (+1 µmol m-2 s-1 at Hainich against -1.29), get the seasonal cycle wrong in the tropics and boreal zone, and only four models have gpp, ra and rh for historical and ssp245.

## Reviewer corrections

- The 82% against 94% band difference comes from how each tester built the band, not from the method.
- Iowa 2021 is a source year (+0.31), not uptake.
- A single trend pooled over the whole grid would beat the average once drift reaches about 0.02 per year; FLUXCOM's is 0 to 0.009.
- The truth data is FLUXCOM itself, not tower measurements.

## Lazaro Alonso's public repos

No statistical forecast or trend fits. His greenness forecast figure (NeurIPS 2022 workshop paper with Robin, Reichstein and others) shows a neural-network forecast as "Target" and "Prediction" rows side by side. His Zarr viewer Octant lists real forecast stores (GEFS, GFS, HRRR, SILAM).

## Plan

No forecast computed from past data. If a forward view is added, it reads CMIP6 land-carbon output (gpp, ra and rh from at least three models) and shows the change to 2041 to 2060 as a separate layer, off by default and labelled "scenario, not a forecast".
