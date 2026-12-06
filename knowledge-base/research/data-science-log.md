# Data science log: trends and forecasts in EarthPrints

What came up while deciding how EarthPrints should show change over time in Earth system data (issues #129 and #171), November 2026. Detailed results are in `trends.md`, `forecast.md` and `reports/`.

## The question

EarthPrints shows hourly carbon flux (FLUXCOM-X-BASE NEE, 0.05°, 2001 to 2021) as a "fingerprint" heatmap per map cell. Issue #129 asked for trends across years and, later, forecasts. The app can now open any Zarr store, so the answer had to hold for hourly, daily, 8-daily and monthly data, records from 8 to 165 years, and variables from carbon fluxes to sea temperature.

Two questions came out of it:
1. Can we forecast the next years from past years?
2. Which views of past change tell a user something true?

## How it was evaluated

The analysis ran as a set of AI agents. Each tested one method in Python on the same real data and protocol, and reviewer agents audited the results from different angles (domain scientist, statistician, engineer, non-expert user, devil's advocate). I chose the questions, the data, the protocol and the stores, and read and judged every result. Three further agents rebuilt the key numbers from scratch and challenged the decisions (results below once they finish).

Data: real FLUXCOM NEE at six ecosystems (temperate beech, mixed forest, Amazon rainforest, boreal larch, savanna, cropland), plus stores with known behaviour: CESM2 climate model temperature 1850 to 2014 (real warming), NASA POWER reanalysis temperature and precipitation, ESDC 8-daily GPP and air temperature, MUR daily sea surface temperature.

## Intricacies

### 1. Backtesting a forecast honestly
- Train on past years, predict years we already have, compare with a baseline. The baseline that mattered was the plain average of past years ("climatology").
- Rolling origins (train to 2010, 2012, 2014, 2016) and a short 8-year history, because users pick few years.
- Skill score = 1 - error of method / error of baseline. Every option scored at or below zero: Theil-Sen -0.15, least squares -0.10, ARIMA/ETS 0.00, CMIP6 models -0.07 to -0.16. With 8 years the trend fits fell to about -0.5.
- Lesson: a model can look sensible and still be worse than doing nothing clever. Without a baseline you cannot tell.

### 2. Calibrated uncertainty
- A 95% band should contain 95% of what actually happens. Theil-Sen's band held 82%, least squares 94%, ARIMA 84 to 87%.
- The 82% against 94% gap came from how each tester built the band (residual spread only, versus a prediction interval that includes uncertainty in the slope), not from the method. Same model, different band, different honesty.

### 3. There was no signal to find
- No site had a significant trend in its yearly mean over 21 years (p 0.23 to 1.00). Real long-term change in the land sink is roughly 10 to 40 times smaller than what 21 noisy years can detect.
- So the forecast question turned into a detectability question: what is the smallest change a record of N years can reveal?

### 4. False alarms and the null model
- To check a trend test, shuffle whole years (keeps each year's seasons, destroys any trend) and count how often the test still says "trend". It should be about 5%.
- Shuffling also destroys the likeness of neighbouring years. Real climate years are correlated (lag-1 correlation up to 0.42 at the boreal site). With AR(1) noise at correlation 0.3 and 21 years, a plain least-squares test raises a false alarm 14.6% of the time; correcting the sample size to an effective n = n(1 - r1)/(1 + r1) brings it to 9.3%, still above 5%.
- Block bootstraps, often used for this, gave 14 to 19% false alarms with only 21 years (too few blocks).
- Lesson: the null model you test against decides whether your p values mean anything.

### 5. Multiple testing
- Testing 12 months separately: 40 to 45% of series with no trend at all show at least one "significant" month. With Benjamini-Hochberg correction, 4 to 5%.
- Testing every cell of the 12 × 24 fingerprint: some region lights up in 91% of pure-noise runs. After correction, almost nothing is left on the real data (0 or 1 cell at most sites).
- Neighbouring cells are strongly correlated, which bends the assumptions behind the corrections. Counting "how many cells are significant" is misleading evidence.

### 6. Statistical power
- The smallest slope detected 80% of the time, in year-to-year standard deviations per decade: 5.2 with 8 years, 1.8 with 15, 1.06 with 21, 0.61 with 30, 0.33 with 45.
- A modest drift of 0.5 per decade needs about 35 years. A climate model's real warming was found 26% of the time with 20 years and 92% with 40.
- Consequence for the product: "not detected" must always come with "the smallest change these years could reveal", or users read it as "nothing changed".

### 7. The window decides the answer
- CESM2 temperature at one site: a straight line over 1850 to 2014 gives +0.002 K per decade (p 0.9); the same data since 1975 gives +0.40. Early cooling cancels late warming.
- A one-bend fit finds the acceleration around 1977, but its 90% range is 16 to 35 years wide.
- Choosing "the last 30 years" after looking at the data makes the p value optimistic. Choosing the window is itself a statistical decision.

### 8. Data quality changes the sign
- Partial years: averaging raw values with an incomplete first or last year flipped the sign of the sea temperature trend at one site (-0.51 and +1.02 K per decade against the true +0.40 and +0.37). Using each month's difference from its own average fixed it.
- Counting years from the time axis is wrong: the ESDC GPP file spans 43 years but has 20 with data; NASA POWER pre-allocates empty future months.
- Fitting raw daily values instead of monthly means gave 81 to 85% false alarms, because neighbouring days are nearly identical.

### 9. Products are not ground truth
- FLUXCOM-X is a machine-learning upscaling of flux towers driven by meteorology and satellite data. It barely shows the known 2003 and 2018 European droughts (2003 ranked 14th of 21 years at Hainich), while temperature data shows them at the top. Another GPP product disagreed with it year to year at four of six sites.
- "No trend" describes the product over 21 years, not necessarily the ecosystem.

### 10. Visualisation can lie even when the statistics are right
- With 21 years nobody could pick the real order of years from shuffled ones by eye. In pure noise, 31% of fitted lines rise noticeably and 62% of colour strips show a run of five same-coloured years.
- A cumulative-sum chart always arches back to zero, so it draws a shape for every series, including noise.
- Wording matters: "no trend" versus "no change larger than X can be seen in N years".

### 11. Generalising to any dataset
- One rule set had to work for hourly to monthly data and 8 to 165 years: average to year × month first, count only complete years (9 of 12 months), one corrected slope test, the smallest detectable change always shown, and views switched off below 10 valid years.
- Precipitation: percent change is meaningless for months that are nearly always dry.

### 12. Engineering constraints shape the statistics
- Everything runs in the browser. A trend needs all years loaded: about 450 MB for 21 years of hourly FLUXCOM, against 2 MB for a monthly reanalysis. Method choice and data access are linked.

### 13. Challenging the analysis changed the answer
I asked three more agents to attack the work: one rewrote the statistics from scratch without seeing the original code, one attacked the decisions, one attacked the data. The supervisor also replied on the issue.
- Answering the wrong question: my brief turned "means, median, std across the per-year fingerprints, and which year was extreme" into "which trend tests are significant". The asked-for views were never tested.
- Aggregation erased the signal: averaging over the hours of the day cancels midday and night anomalies (correlation -0.91 at the cropland site). With hours kept, three of five known event years ranked in the top 3 of 21 (p about 0.02). The earlier claim that the data product misses droughts was mostly caused by my own aggregation step.
- Sampling: one hand-picked pixel per site. Over 3,200 neighbouring pixels the "no trend" result held regionally, but three pixels in the Harz mountains showed strong real trends (one lost about 90% of its carbon uptake, consistent with spruce dieback). The site pixel at Hainich was not even the flux tower's pixel, because the coordinates fell exactly between grid centres.
- Spatial correlation: comparing "share of pixels with p < 0.05" against 5% is invalid when neighbouring pixels share weather; with no trend the share is usually 2% but often above 20%. The fair test shuffles years for all pixels at once.
- Corrections that fail quietly: the multiple-testing correction held with correlated cells but rose to 17 to 30% false alarms when consecutive years were correlated. The sample-size correction was biased in two opposite directions that partly cancel.
- Reporting errors: I had quoted 90% intervals under a 95% rule, counted sites at p < 0.10, and estimated a download as 450 MB that measured about 950 MB.
- Circular validation: the known events for temperature are defined from the same kind of reanalysis data used to "find" them, and the time windows were chosen per event after looking.

### 14. A pre-registered rerun (22 November)
Details in `anomaly-check.md`, scripts in `scripts/`. Before any result was computed, I fixed the six events and their windows from the literature (Hainich 2003 and 2018, Iowa 2012, Amazon 2015 and early 2016, Kruger 2015/16) and chose the score (size of the anomaly in each month × hour cell, either sign). Claude wrote and ran the scripts on the full 2° tile around each flux tower (9,600 pixels).
- Checking the method on synthetic data first caught a broken null model: it flagged 0% of pure-noise pixels where 5% was expected, because with 21 years and 288 cells, simulated years built from the real ones spread unevenly. It was replaced by a rotation test (5.7% and 6.0% on noise) before the real data was touched, and the change is recorded in the protocol.
- All six events ranked in the top 3 at their tower pixel (ranks 2, 1, 1, 2, 2, 1; p < 0.00001). Over the tiles, five of six beat every other year in the same window. The first round's "FLUXCOM misses the droughts" was wrong, Iowa 2012 included.
- Iowa 2012 shows why hours and months matter: uptake was higher than usual in June and July and much lower in August, so a season average looks like the wrong sign.
- Scaling each cell by its spread (z score) made 2001 the "most unusual year" at Hainich because of a small January to March anomaly in cells that barely vary. The raw anomaly does not have this problem (an exploratory comparison, after seeing the results).
- Lesson: test the test on data where you know the answer, and fix the protocol before you look.

### 15. Trend rules on a store that is really warming (22 November)
Details in `era5-trend-check.md`. I chose the store (ERA5 hourly 2 m temperature), the period (1979 to 2025, the satellite era, over the full 1940 record) and the sites. Claude wrote and ran the scripts on the 3° tile around each tower.
- False alarms: every planned verdict stayed at or below 6% with hours kept, including with correlated years.
- Power: warming of 0.2 to 0.5 K per decade was found in 9% of 15-year windows, 20% of 20-year windows, 44% of 30-year windows and 83% of 40-year windows. Iowa, warming +0.31 K per decade, was never detected in a window of 40 years or less.
- Spatial correlation again: with no trend, the share of tile points flagged was often above 20%.
- Products again: at the Kruger point, hour-level temperatures jump between neighbouring hours and a day-night gap doubles in 2015. Google's copy of ERA5 had the same values, so it is in the reanalysis itself.
- Lesson: a test with the right false-alarm rate can still be nearly blind. "Not detected" in 15 or 20 years says little about a real trend of this size.
- Follow-up I asked for: would averaging over an area cut the misses? No. Over 3° the year-to-year spread fell by at most 22% and detection stayed the same (20% of 20-year windows). Warm and cold years cover the whole area, so the noise that hides the trend is real weather, not pixel noise.

## Outcome

- Forecasts from past data were rejected with evidence; the plan in #171 is a clearly labelled climate-model scenario instead.
- First ranking for trends: yearly trend, anomaly heatmap and stripes, difference fingerprint.
- After the challenge round: the plan now starts with what was asked, an anomaly mode on the fingerprint itself (mean, median and spread fingerprints, each year's difference from the typical year, the most unusual years), with cheaper loading, and the trend reduced to one honest sentence.

## Still open

- Event and label checks with hours kept, at tower pixels and over whole tiles: done (section 14).
- Hourly store with a real trend: done (section 15). Decide the minimum years for a trend verdict (15 or 20) from its power table.
- Whether a labelled "most unusual year" stands out from ordinary variation could not be calibrated with 21 years.
- No real users tested yet.
