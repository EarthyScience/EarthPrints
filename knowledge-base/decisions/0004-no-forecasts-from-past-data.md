# 0004. No forecasts computed from past years

Status: accepted, 2026-11-04. Issue #171.

## Context

Issue #129 asked for forecasts of the fingerprint. Four methods were backtested on FLUXCOM-X-BASE NEE at six sites, predicting 1 to 5 years ahead from 16 and from 8 years of history, against the plain average of the training years. No method beat the average: Theil-Sen scored -0.15 and -0.45, least squares -0.10 and -0.53, CMIP6 models with the delta method -0.07 to -0.16, and ARIMA and ETS settled on the average itself (0.00). No site has a significant trend in its yearly mean over 2001 to 2021 (p 0.23 to 1.00). See `research/forecast.md`.

## Decision

EarthPrints does not compute forecasts from past data. If a forward view is added, it reads climate-model output (CMIP6 gpp, ra and rh from at least three models), shows the change to 2041 to 2060 as a separate layer, off by default, labelled "scenario, not a forecast".

## Options rejected

- **Trend extrapolation (Theil-Sen, least squares).** Worse than the average, and the bands look more certain than they are.
- **ARIMA and ETS.** Reproduce the average at higher cost.
- **Showing the average as "the forecast".** True but empty, and it reads as a prediction.

## Reconsider when

A store has a trend large enough to beat the average in a backtest. For a single trend pooled over the grid that starts at a drift of about 0.02 per year; FLUXCOM's is 0 to 0.009.
