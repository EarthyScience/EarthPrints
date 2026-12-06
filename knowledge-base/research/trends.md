# Trends across years (issue #129)

Research run on 2026-11-03 and 2026-11-04 to decide which trend views EarthPrints can show and which give a user real insight, for FLUXCOM-X-BASE and for any other Zarr store the app can open.

Seven agents each tested one method. Five reviewers then judged the results as a carbon-cycle scientist, a statistician, the app's frontend engineer, a student and teacher, and a devil's advocate. Full reports are in `reports/` (t1 to t7 testers, q1 to q5 reviewers) and mock images of each view in `mocks/`. The reports mention scripts under `work/`, which stayed in the session scratchpad and are not kept.

## Review round (2026-11-04): read this first

Three critic agents rebuilt the numbers from scratch, attacked the decisions, and tested 3,200 more FLUXCOM pixels. The supervisor also replied on #171. Several conclusions below are corrected inline; these change the plan.

**The supervisor's ask (lazarusA on #171, 2026-11-03).** "Trends across years from the fingerprints, namely, means, median, std. Once you have for the example the mean across them, you could do the difference to get anomalies, namely, which year was an extreme? Keep the app still focus on fingerprints." The swarm's brief had reworded this into significance testing, so the mean, median, std and per-year anomaly fingerprints at 12 × 24 were never built or tested.

**Averaging away the hours hid the events.** Midday and night anomalies cancel (correlation in growing months -0.91 at Iowa and Kruger, -0.69 at Amazon). Keeping the hours, an untuned check ranked Hainich 2018 3rd, Iowa 2012 2nd and Amazon 2015 3rd of 21 years (three of five event years in the top 3, p about 0.02). At the Hainich tower's own pixel, JJA 2018 ranks 1st (z +2.42). Across the Hainich region, Apr to Sep 2003 is the weakest uptake season in 48% of pixels and JJA 2018 in 53%. "FLUXCOM misses the droughts" holds only for Iowa 2012.

**FLUXCOM is not trend-free everywhere.** Across 1,600 pixels around Hainich and 1,600 around Iowa, a joint year shuffle finds no regional trend (p 0.24 and 0.60). But three Harz and Thuringian Forest pixels survive correction (chance 2.2%), for example 51.825N 10.625E losing about 90% of its uptake from 2001 to 2021 (+0.71 per decade, p < 0.00001), consistent with spruce dieback seen through MODIS greenness. The trend line will say "detected" exactly where the land surface changed.

**Statistics corrections.**
- The month and cell corrections (Benjamini-Hochberg) hold when cells are correlated, but fail when neighbouring years are similar: 17 to 30% false alarms at lag-1 correlation 0.3. Feed corrected p values and hide the month verdict when the correlation warning fires.
- The n_eff correction is biased both ways (it overcorrects with the true r1 and undercorrects with the estimated r1); net about 9% false alarms at r1 = 0.3. A bias-adjusted r1 brings it to about 7.4%. Nothing tried reaches 5% at 21 years.
- The detectable-slope table is for the plain test; the corrected test needs 6 to 14% more.
- Extraction: four of six FLUXCOM points fall exactly between grid centres, and the Hainich pixel used is not the tower's pixel (51.079N 10.452E sits in the 10.475E pixel). Hours are UTC throughout. MUR points are 35.00N 40.00W and 38.00S 160.00E, both open ocean.
- Known events were partly circular (temperature events are defined from reanalysis temperature) and windows were picked per event; fix windows in advance and add a random-year baseline.

**The minimum-years table was copied, not reconciled.** Reviewers split 4 to 4 between allowing a verdict from 15 or from 20 years. At 15, MUR's two pixels get opposite verdicts for nearly the same slope.

**Revised plan (replaces the build plan at the end).**
1. Anomaly mode on the existing fingerprint: typical-year mean and median fingerprints, a spread (std) fingerprint, each year minus the typical year on the Monthly and Yearly scales with a fixed diverging scale, and the most unusual years labelled so a top year is always expected. Works from 2 years, needs no p values, and is what #129 and the supervisor asked for.
2. Cheaper loading: reduce each chunk to year × month × hour as it arrives and cache it, show the measured price, never automatic; ask the FLUXCOM team whether a reduced cube could sit next to NEE.
3. The trend as one sentence in the summary, led by its interval ("changes beyond X are ruled out"), corrected test, verdict only from 20 valid years.
4. Two-period difference fingerprint, reusing step 1, with cell sizes printed; no "only view" claim.
5. Trend chart, month strip and stripes only where they can say something (20+ years for months, 30+ for stripes).
6. Before building, rerun the event and false-alarm checks with hours kept, at tower pixels, over a whole tile, plus one hourly store with a real trend (ERA5 2 m temperature). Event and tile part done on 2026-11-22, see `anomaly-check.md`: all six events in the top 3 at the tower; rank years by raw anomaly, not z score. ERA5 part done the same day, see `era5-trend-check.md`: false alarms at or below 6% for every verdict, but real warming found in only 9% of 15-year and 20% of 20-year windows.

Critic scripts: `scratchpad/roast/r1` (numbers), `r2` (decisions), `r3` (pixels and extraction), session scratchpad only.

## Data

| Store | Step | Years | Sites |
|---|---|---|---|
| FLUXCOM-X-BASE NEE | hourly | 2001 to 2021 | Hainich (beech), Harvard (mixed forest), Amazon (rainforest), Yakutsk (boreal larch), Kruger (savanna), Iowa (cropland) |
| CESM2 historical tas | monthly, noleap | 1850 to 2014 | the same six |
| NASA POWER MERRA-2 T2M and precipitation | monthly | 1981 onward (empty future months dropped) | the same six |
| ESDC v3.0.2 GPP and air temperature | 8-daily | GPP valid 2001 to 2020, air 1979 to 2021 | the same six |
| MUR SST | daily | 2002 to 2020 (17 complete years) | North Atlantic (35N, 40W), Tasman Sea (38S, 160E) |

Every series is one pixel. The ESDC server's TLS certificate had expired, so it was read with certificate checking off.

## How each method was tested

- False alarms: how often it reports a trend when whole years are shuffled (500+ shuffles), plus block shuffles and AR(1) noise for neighbouring years that resemble each other.
- Power: the smallest added drift it finds 80% of the time with 8, 15 and 21 years.
- Known events: Hainich 2003 and 2018 droughts, Iowa 2012 drought, Amazon 2015/16 El Niño, CESM2 and SST warming.
- Browser cost and a mock image of the view.

## Results by method

### t1. Yearly, seasonal and monthly trend

- FLUXCOM: no site has a significant yearly trend (p 0.23 to 0.996); 0 to 2 of 12 months per site after correction.
- False alarms 4 to 5.5% on shuffled years for least squares, Mann-Kendall, Cochrane-Orcutt, pre-whitening and half-versus-half. Block bootstrap gives 14 to 19%: rejected.
- Testing 12 months at once: 40 to 45% of stores with no trend show a "significant" month; 4 to 5% with Benjamini-Hochberg.
- Smallest drift found: see the detectable-slope table below (t1's own "1.5 / 2 / 6" figures were about 40% too high).
- Temperature, last 21 years, with the recommended 95% corrected test: CESM2 3/6 sites, POWER 2/6, ESDC air 3/6 (t1 counted 4/6 and 3/6 at p < 0.10). MUR SST +0.40 K per decade North Atlantic (95% corrected range +0.01 to +0.79), +0.37 Tasman (-0.04 to +0.78, includes zero).
- A line over CESM2's whole 165 years misses the warming at Hainich, Harvard and Iowa. The label must name the window.
- Known droughts do not show in the trend, only as outlier years.

### t2. Trend map on the fingerprint cells (12 months × 24 hours)

- Raw per-cell p < 0.05: some region lights up in 91% of shuffles (94% with block shuffles). 3-hour bins 79%, 2-D smoothing 65%.
- With Benjamini-Hochberg: 2.7 to 3.3% (6.5 to 7.3% block shuffles, up to 20% at Yakutsk). Whole-map permutation test 4.5 to 4.9%.
- Real FLUXCOM: raw p lights 23 to 43 cells per site (14 expected by chance); after correction 0 or 1 cell at five sites, 5 at Amazon.
- Hainich's raw map is 2018: dropping it takes 23 cells to 3.
- Smoothing does not add power. A local patch needs about twice the drift.
- Monthly stores collapse to 12 slopes and find CESM2 and POWER warming. POWER precipitation shows nothing.

### t3. Difference-from-average views

- Ship the stripes row and the z-score year × month heatmap, each with one printed line: number of years, spread of the yearly mean, and Kendall's test of the yearly values.
- By eye at 21 years nobody can tell real order from shuffled years. One of 12 month rows looks like a ramp in 25% of shuffles at 21 years, 54% at 15, 95% at 8.
- Temperature stores show all four known events at rank 1 or 2 (Iowa March 2012 z 3.5). FLUXCOM misses them (Hainich 2003 rank 14/21, Amazon 2015 rank 19/21).
- Real trends: none in FLUXCOM (all p > 0.2); POWER and ESDC air significant at nearly every site; MUR North Atlantic p 0.034, Tasman 0.076; ESDC GPP only Amazon.
- Running sum of differences always arches back to zero: do not ship.
- Use all selected years as the reference. A short base period doubles extreme cells in pure noise.

### t4. Season shape

- FLUXCOM: about 40 tests, 2 hits, which chance alone gives.
- POWER, 44 years: spring 1.3 to 4.9 days earlier per decade at 5/6 sites; warm season 2.2 to 5.0 days longer at 5 sites.
- With 21 years it detects only season shifts of 6 to 7 days per decade; real spring advance is 2 to 5.
- Breaks at Amazon (evergreen), Kruger (season crosses the new year) and Yakutsk (net source, no uptake season).
- Hour-of-day metrics (peak hour, day/night ratio) do not hold up: do not ship.
- Show at most season start, end, length and amplitude, hide below 15 years, use the hemisphere's season year.

### t5. Change that is not a straight line

- Two-period difference fingerprint with one whole-grid p: 3 to 6% false alarms, 27 ms per pick, about twice as sensitive as yearly tests when the change is in every cell. Needs at least 7 against 7 years.
- FLUXCOM 2012 to 2021 vs 2001 to 2010: only Iowa passes (p 0.02, 62 of 288 cells). Review: dropping any one of five years (2005, 2007, 2015, 2018, 2021) breaks it; 53 of the 62 cells are small winter and spring differences; across 1,600 Iowa pixels the pass rate fits chance. Temperature stores: 6/6 sites pass.
- CESM2: a one-bend line finds warming speeding up around 1977 (range 16 to 35 years wide; never show one year). A straight line misses it at 3 of 6 sites.
- Change-point tests: 25 to 30% false alarms when neighbouring years are similar; on monthly series 28 to 94%. Do not ship Pettitt or binary segmentation.
- Yearly means hide the droughts (z between -0.25 and +1.04).

### t6. Rules for any store

- One view works everywhere: year × month means, a slope corrected for similar neighbouring years, and the smallest detectable slope printed beside it.
- A 0.5 spread per decade drift needs about 35 years (42 when neighbouring years correlate at 0.3).
- CESM2 warming in sliding windows is found 3% of the time with 8 years, 10% with 15, 26% with 20, 67% with 30, 92% with 40.
- Partial years mislead: POWER 2026 with 9 months turns Yakutsk +0.367 into +0.516 K per decade; cutting CESM2 2014 to 3 months flips Yakutsk's sign. Month differences fix it.
- Long forced records: CESM2 1850 to 2014 gives +0.002 K per decade at Hainich against +0.40 since 1975. A curvature test flags all CESM2 sites and no POWER site.
- Precipitation: least squares is fine on monthly totals; percent change only for yearly or seasonal totals (Kruger November and December are under 0.05 mm/day in 86 to 95% of years).

### t7. Daily and 8-daily stores

- The yearly method holds (3.5 to 5% false alarms). Fitting raw daily values gives 81 to 85% false alarms: always average to months.
- MUR SST: North Atlantic +0.40 K per decade (p 0.041, smallest detectable 0.43), Tasman +0.37 (p 0.074, detectable 0.54). Print the slope without a verdict.
- MUR partial years: a raw mean over 19 years gives -0.51 and +1.02 against the true +0.40 and +0.37 (a sign flip at the North Atlantic pixel; the Tasman slope is 2.7 times too large).
- ESDC air temperature: warming at 5/6 sites (+0.18 to +0.54 °C per decade). ESDC GPP: no trend; it disagrees with NEE year to year at 4 of 6 sites and misses the droughts.
- Season dates need a fixed threshold: the half-level method gives the opposite sign for Hainich spring.

## Reviewers

- Scientist: build the yearly trend, then the stripes and heatmap, then the difference fingerprint ("the only view that uses hour of day"). Checked CESM2 Hainich (+0.0015 K per decade full record, +0.32 since 1965) and MUR (+0.399, p 0.041 corrected, 0.020 plain). FLUXCOM's "no trend" describes the product over 21 years, not the ecosystem.
- Statistician: t3 overstated the rank test's power (least squares gives 71 to 76% at every site). t1 mixed 90% and 95% levels. Correlated years give 14.6% false alarms uncorrected and 9.3% corrected. A "last 30 years" window chosen from the data makes its p value optimistic.
- Engineer: one shared core and three views, no new library, under 30 ms each. Trends need all years loaded: FLUXCOM 21 years was estimated at 450 MB, but the review measured about 950 MB per site (about 76 s at 100 Mbit/s, 5 min at 25 Mbit/s); NASA POWER 2 MB.
- Student and teacher: the yearly line is safe, and stripes for 30+ years. The main danger is reading "no trend found" as "nothing changed". The difference map and cell map are the riskiest for these readers.
- Devil's advocate: for FLUXCOM the trend line will always say "not detectable" and NEE misses the droughts (Hainich 2003 z +0.7, Iowa 2012 the wrong sign). In pure noise 31% of fitted lines rise noticeably and 62% of strips have a five-year same-colour run: draw the line only when it is distinguishable from zero and cap the colours. Bets: the difference fingerprint for FLUXCOM, the yearly line and month strip for other stores.

## Smallest detectable slope

Least squares, 80% power, 5% two-sided, no year-to-year correlation, in year-to-year standard deviations per decade:

| Years | 8 | 10 | 15 | 21 | 30 | 45 |
|---|---|---|---|---|---|---|
| Detectable | 5.2 | 3.5 | 1.8 | 1.06 | 0.61 | 0.33 |

## Ranking

| View | FLUXCOM NEE | Temperature, SST | Verdict |
|---|---|---|---|
| Yearly trend with smallest detectable change | "Nothing larger than X in 21 years" | Finds warming | Build first |
| Stripes and year × month heatmap | Weak | Shows unusual years | Build second |
| Two-period difference fingerprint | The only view with something to say | Clear | Build third |
| Season shape | Nothing | Spring earlier with 40+ years | Later |
| Trend map on cells | Nearly empty | 12 monthly slopes | Later, narrow |
| Change points, running sum, peak hour, daily fits, block bootstrap | | False alarms | Do not build |

## Rules for any store

- Average to year × month first. A month counts with at least 80% of its data (8-daily: 3 windows). A year counts with at least 9 of 12 months, built from month differences, never a raw mean.
- Count valid years, not the time axis (ESDC GPP: 43 on the axis, 20 valid; MUR: 19 and 17). Say which years were left out and draw 9 to 11 month years hollow.
- One least-squares slope at 95%, corrected for similar neighbouring years (n_eff = n(1 - r1)/(1 + r1), r1 clamped to 0 to 0.9). Sen slope as a cross-check, with a note when they disagree. Always print the smallest detectable change. Warn when r1 is above 0.3.
- The yearly test is primary. The 12 months or the grid cells get Benjamini-Hochberg at q = 0.05. Never show a count of flagged cells.

| Valid years | Shown |
|---|---|
| Under 10 | Nothing |
| 10 to 14 | Slope and range, no verdict |
| 15 and more | "Detected" or "not detected", plus the 12-month strip |
| 40 and more | A check for a bend, plus a descriptive "last 30 years" line with no p headline |

- Difference fingerprint: at least 7 against 7 years (10 against 10 preferred), whole-grid p only.
- Wording: never "no trend", never "p = 0.000", "clearly different from chance" instead of "significant", always name the years and the cell.
- Fit on UTC values, not local time. Monthly stores repeat values across days, so count months. Fit on real year numbers, because selected years can have gaps.

## Build plan

1. Shared core in `src/lib/trends/` (year × month matrix, statistics, hide rules), tests checked against the Python results.
2. "Load all years" button that shows the download price and handles the budget limit.
3. Yearly trend card in the data view, and `trends.csv` in the export zip.
4. Stripes and heatmap as a tab of the same card.
5. XLSX and PDF export of both.
6. Difference fingerprint as a third plot tab.

## Not tested

No real users, nothing run in the browser, one pixel per site, MUR and ESDC rest on one tester, and fingerprint hours are UTC.
