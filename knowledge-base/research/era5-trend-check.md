# ERA5 trend check: do the trend rules hold on an hourly store that is warming?

The last open part of item 6 of the revised plan in `trends.md`. The trend rules were tested on monthly, daily and 8-daily stores and on FLUXCOM, which has almost no trend. This run tests them on an hourly store with a real trend, with the hours kept.

## Protocol (fixed 2026-11-22, before any result was computed)

Chosen by me: the store, the period (1979 to 2025) and the sites. Run by Claude with the scripts in `scripts/`.

**Data.** ERA5 2 m temperature, hourly, 0.25°, from Earthmover's public Icechunk copy (`s3://earthmover-icechunk-era5/icechunkV2`, group `single/temporal`). It is Icechunk with pcodec compression, so the app itself cannot open it today; the statistics do not depend on that. Each year is reduced to month × hour means (12 × 24, UTC), the fingerprint the app shows. Period 1979 to 2025 (47 years, the satellite era). The same six tower points as `anomaly-check.md` (nearest ERA5 point), plus the 12 × 12 point tile (3° × 3°) around each.

**The verdicts under test** (as planned in `trends.md`):
- Yearly: least-squares slope of the yearly mean. Plain t test, and the corrected test with n_eff = n(1 - r1)/(1 + r1), r1 the lag-1 correlation of the residuals clamped to 0 to 0.9. "Detected" means p < 0.05.
- Months: the same corrected test on each of the 12 monthly series, Benjamini-Hochberg at q = 0.05. "Detected" means at least one month survives.
- Cells: the same on all 288 month × hour cells, Benjamini-Hochberg at q = 0.05. "Detected" means at least one cell survives.
- Difference fingerprint: later half minus earlier half of the window (middle year left out when the count is odd). Whole-grid score is the root mean square of the cell differences; p from permuting years. "Detected" means p < 0.05.

**Window lengths:** 10, 15, 20, 30 and 40 years.

**Tests.**
1. False alarms. Remove the 1979 to 2025 linear trend from every cell, take a random window of n consecutive years, and shuffle its years: either one year at a time, or in blocks of 3 years to keep the likeness of neighbouring years. Count how often each verdict says "detected" (1,000 runs per site and window; 200 runs with 199 permutations for the difference fingerprint). Target: 5%.
2. Power on real warming. Every window of n consecutive years in 1979 to 2025: share of windows where each verdict finds the warming, and how far each window's slope is from the 1979 to 2025 slope. This is what decides between a verdict from 15 or from 20 years.
3. Tiles. Over each 12 × 12 tile, the share of points with a detected yearly trend in 1979 to 2025. False alarms for that share: the same year shuffle applied to all points at once, against the naive 5%.
4. Hours, descriptive. The 1979 to 2025 slope for each hour of the day in local solar time, and whether night and day warm at different rates.

**What counts as a pass.** A verdict the app will show should give at most about 7% false alarms with correlated years (block shuffle). The power table then sets the minimum number of years.

## Results (run 2026-11-22)

Raw output: `scripts/era5-results-2026-11-22.txt`. Checks on the code before the run: the slope and plain p match `scipy.stats.linregress`; on synthetic AR(1) noise (r = 0.3, 20 years) the plain test gives 14.2% false alarms and the corrected one 8.9%, matching the earlier 14.6% and 9.3%; a planted trend in synthetic tiles is found at every point. The reduced tiles match a direct read of the store (Iowa, July 2012, UTC hours 0 and 18, 31 days), and no month × hour cell is missing in 1979 to 2025.

1979 to 2025 warming at the tower points, yearly mean, K per decade: Hainich +0.53, Yakutsk +0.50, Harvard +0.32, Iowa +0.31, Kruger +0.27, Amazon +0.20 (corrected p from 0.009 at Iowa to 2e-7 at Hainich).

### Test 1: false alarms stay at or below 6%

Share of runs that say "detected" on detrended, shuffled years (6 sites, 1,000 runs each; 200 for the difference fingerprint):

| Years | Yearly plain | Yearly corrected | Months (BH) | Cells (BH) | Difference |
|---|---|---|---|---|---|
| Years shuffled, 10 | 4.5% | 3.9% | 4.1% | 2.4% | 4.0% |
| 20 | 5.1% | 4.5% | 3.6% | 1.9% | 3.5% |
| 40 | 5.0% | 4.2% | 4.1% | 2.4% | 5.3% |
| 3-year blocks, 10 | 5.9% | 5.4% | 4.4% | 3.1% | 5.0% |
| 15 | 5.7% | 4.4% | 3.5% | 2.2% | 4.8% |
| 20 | 5.5% | 3.9% | 3.4% | 2.5% | 3.7% |
| 30 | 5.3% | 3.7% | 3.3% | 2.7% | 4.4% |
| 40 | 5.0% | 3.4% | 3.5% | 2.6% | 4.2% |

Every verdict passes, with hours kept. ERA5 temperature years here are only weakly alike (residual r1 about 0.1 to 0.2), so this run does not repeat the stress test with strongly correlated years; the synthetic check above covers that.

### Test 2: real warming is rarely found in short windows

Share of all windows of that length in 1979 to 2025 where each verdict finds the warming:

| Years | Windows | Yearly plain | Yearly corrected | Months (BH) | Cells (BH) | Difference | Window slope off the long-term one (median) |
|---|---|---|---|---|---|---|---|
| 10 | 228 | 8% | 8% | 2% | 2% | 5% | 149% |
| 15 | 198 | 11% | 9% | 6% | 10% | 7% | 71% |
| 20 | 168 | 23% | 20% | 11% | 17% | 14% | 48% |
| 30 | 108 | 56% | 44% | 59% | 62% | 34% | 23% |
| 40 | 48 | 92% | 83% | 90% | 100% | 73% | 9% |

- With 15 years, a real warming of 0.2 to 0.5 K per decade is found in 9% of windows, barely above the false-alarm rate, and the window's slope is typically 71% off. With 20 years: 20% and 48%.
- Iowa is never detected in any window of 40 years or less (40-year slopes +0.19 to +0.31, corrected p 0.06 to 0.23), although the full 47 years are (p 0.009). Its yearly mean swings by about ±1 K.
- At 30 and 40 years the 288-cell test finds the warming more often than the yearly test (62% against 44%, 100% against 83%) at a lower false-alarm rate. Some months and hours warm faster than the yearly mean.
- The correction for similar years costs power (56% to 44% at 30 years) while the plain test stayed at 5.0 to 5.9% here. The plain test is not safe in general (14% with r1 = 0.3), so the corrected one stays.

### Test 3: tile shares cannot be compared with 5%

Over 1979 to 2025 the yearly trend is detected at 100% of the 144 points at five sites and 68% at Amazon. With shuffled years, the share of points flagged averages 3.6 to 4.6%, but its 95th percentile is 26 to 36%, and it tops 20% in 5.5 to 7.3% of runs. Neighbouring points share weather, so "x% of points" is not evidence against chance. This repeats the FLUXCOM finding on a different store.

### Test 4: hours

- Hainich: days (11 to 16 local) warm faster than nights (0 to 5): +0.21 K per decade more, corrected p 0.00004. Amazon +0.06 (p 0.006). The other four sites show no difference.
- **Hour-level values carry product artefacts.** At the Kruger point the slopes jump between neighbouring hours (+0.00 at 03 and 04 UTC, +0.81 at 08 UTC, +0.82 at 15 UTC). The average day has steps between hours (27.8 to 24.6 °C from 14 to 15 UTC), and the gap between 16 and 04 UTC jumps from about 4 K to about 8.5 K in 2015 and stays there. Google's ARCO-ERA5 copy gives identical values, so this is in ERA5 itself, not the copy. The cause was not checked.

## What this means for the trend rules

1. The planned verdicts keep false alarms at or below 6% on an hourly store with hours kept. No change needed to the tests.
2. Evidence for the 15-or-20-year decision: a 15-year window found real warming 9% of the time, a 20-year window 20%, a 30-year window 44%. Either way, "not detected" is the usual answer for real warming in short windows, so the smallest detectable change must always be printed next to it.
3. Never report "x% of cells or points show a trend" as evidence.
4. An hour-of-day trend can be a product artefact (Kruger). If the app shows trends per hour, say that hour-level values in reanalyses can contain steps that are not climate.

## Follow-up: does averaging over an area cut the misses?

**Protocol (fixed 2026-11-22, before this part was run).** Asked by me after seeing test 2. Same data, period, verdicts and windows. Instead of the tower point, use the mean over a square of points around it: 1 point, 3 × 3 (0.75°), 5 × 5 (1.25°) and the whole 12 × 12 tile (3°, not centred on the tower). Squares are clipped at the tile edge. Measure, as in tests 1 and 2: false alarms with 3-year blocks shuffled (detrended, 1,000 runs per site and window) and the share of all windows that find the warming, for the yearly corrected and the 288-cell verdicts.

**Results.** Raw output: `scripts/era5-area-results-2026-11-22.txt`.

| Area | False alarms, 20 years (yearly / cells) | Warming found, 20 years (yearly / cells) | 30 years | 40 years |
|---|---|---|---|---|
| 1 point | 4.5% / 2.5% | 20% / 17% | 44% / 62% | 83% / 100% |
| 3 × 3 | 4.4% / 2.2% | 20% / 18% | 45% / 63% | 83% / 100% |
| 5 × 5 | 4.2% / 2.8% | 20% / 18% | 45% / 65% | 83% / 100% |
| 12 × 12 | 4.1% / 2.5% | 22% / 13% | 44% / 65% | 79% / 96% |

- Averaging over up to 3° does not find the warming more often. False alarms stay at 2 to 5% for every size and window.
- The reason: the year-to-year spread of the yearly mean barely drops (Hainich 0.68 K at one point, 0.62 K over the tile; Iowa 0.92 and 0.87; at most 22% less, at Kruger). A warm or cold year is warm or cold over the whole 3° area, so it does not average out. Only the much smaller local noise does.
- So for temperature, the misses come from real year-to-year weather, not from pixel noise. Only more years help. This may differ for noisier variables like NEE or precipitation; not tested.

## Not tested

Other ERA5 variables (precipitation, which is not normally distributed). Points away from the six towers. Station data to check the Kruger steps and the Hainich day-night difference. ERA5 before 1979.
