# Anomaly check: does "most unusual year" hold up on FLUXCOM?

Item 6 of the revised plan in `trends.md`: rerun the event and false-alarm checks with the hours kept, at the tower pixels and over whole tiles, before the anomaly mode is built.

## Protocol (fixed 2026-11-22, before any result was computed)

Chosen by me: the events, their windows and the score. Run by Claude with the scripts in `scripts/`.

**Data.** FLUXCOM-X-BASE NEE, hourly, 2001 to 2021, read straight from the store. The full 40 × 40 pixel tile (2° × 2°) around each tower. Each year is reduced to month × hour means (12 × 24), which is the fingerprint the app shows. Hours are UTC.

**Tower pixels.** The pixel that contains the FLUXNET tower coordinates:

| Site | Tower | In FLUXCOM-X training | Pixel centre |
|---|---|---|---|
| Hainich | DE-Hai | yes | 51.075N 10.475E |
| Harvard | US-Ha1 | yes | 42.525N 72.175W |
| Amazon | BR-Sa1 | yes | 2.875S 54.975W |
| Yakutsk | RU-SkP | no | 62.275N 129.175E |
| Kruger | ZA-Kru | no | 25.025S 31.475E |
| Iowa | US-Br1 | no | 41.975N 93.675W |

**Events and windows,** fixed from the literature, not from FLUXCOM:

| Event | Window |
|---|---|
| Hainich 2003 heat and drought | Jun to Aug 2003 |
| Hainich 2018 drought | Jun to Aug 2018 |
| Iowa 2012 drought | Jun to Aug 2012 |
| Amazon 2015/16 El Niño drought, first part | Sep to Nov 2015 |
| Amazon 2015/16 El Niño drought, second part | Jan to Mar 2016 |
| Kruger 2015/16 southern Africa drought | Dec 2015 to Feb 2016 |

**Score.** For a window in one year: every month × hour cell of the window gets a z score against the same cell in all other years (leave-one-out mean and standard deviation). The score is the root mean square of those z scores, so a big anomaly of either sign counts. The mean anomaly (sign: positive means less uptake) is reported next to it. Years are ranked 1 (most unusual) to 21 (20 for Dec to Feb windows).

**Tests.**
1. Tower pixels: rank of each event year. Chance gives rank 1 to 3 with probability 3/21. Combined test: number of events in the top 3 and the sum of ranks, against 100,000 random draws of one year per event (the two Hainich events and the two Amazon events draw different years).
2. Tiles: share of land pixels where the event year ranks 1st and in the top 3. Neighbouring pixels share weather, so the reference is not 1/21 and 3/21 but the same share computed for every non-event year in the same window (random-year baseline).
3. False alarms for the label: the app would always mark a "most unusual year", even in pure noise. For each whole year (all 12 × 24 cells), compare the top year's score with what Gaussian years with the same cell-to-cell correlation would give (1,000 simulated sets of 21 years, built as random combinations of the real anomalies). Count the pixels where the top year beats the 95th percentile of the simulated top year. Expected by chance: 5%, if neighbouring pixels did not share weather.

**Change to test 3, made before any real data was analysed.** A run on synthetic noise showed that "random combinations of the real anomalies" never flags anything, even in pure noise (0% where 5% is expected). With 21 years and 288 cells, sets built that way spread unevenly and their top year comes out too large. Test 3 now uses a rotation test (Langsrud 2005): the 21 years are randomly rotated so that the cell-to-cell covariance stays exactly the same, which is exact for Gaussian years. On synthetic noise it flags 5.7% of pixels with independent cells and 6.0% with correlated cells (300 pixels each, expected 5%).

**What counts as a pass.** Test 1 p below 0.05, and event years beat the random-year baseline in test 2 at most event tiles. Test 3 is descriptive: it says whether a labelled year usually stands out or is just the largest of 21 ordinary years.

**Not in this run.** The hourly store with a real trend (ERA5 2 m temperature) for the trend false-alarm check; that is the next step.

## Results (run 2026-11-22)

Raw output: `scripts/results-2026-11-22.txt`. The reduced tiles were checked against a direct read of the raw chunk at the Hainich tower pixel (July 2003, hours 0, 11 and 12, all 31 days): identical to 6 digits.

### Test 1 and 2: the events stand out

| Event | Tower rank | Mean anomaly (+ = less uptake) | Tile: rank 1 | Tile: top 3 | Other years, top 3 share (median, max) |
|---|---|---|---|---|---|
| Hainich 2003 Jun-Aug | 2 of 21 | +0.29 | 9% | 35% | 9%, 66% |
| Hainich 2018 Jun-Aug | 1 of 21 | +1.05 | 34% | 66% | 9%, 46% |
| Iowa 2012 Jun-Aug | 1 of 21 | -0.35 | 60% | 87% | 7%, 45% |
| Amazon 2015 Sep-Nov | 2 of 21 | -0.30 | 33% | 66% | 8%, 41% |
| Amazon 2016 Jan-Mar | 2 of 21 | +0.05 | 43% | 76% | 6%, 55% |
| Kruger 2015/16 Dec-Feb | 1 of 20 | +0.63 | 42% | 68% | 6%, 38% |

- All six events rank in the top 3 at their tower pixel (chance 3/21 each). Sum of ranks 9; not one of 100,000 random draws did as well (p < 0.00001).
- Over the tiles, five of six events beat every other year in the same window. Hainich 2003 is the exception: in the same Jun to Aug window, 2018 (66%) and 2021 (46%) reach a higher top-3 share than 2003 (35%). 2018 is the other known drought; 2021 is not a known event.
- This reverses "FLUXCOM misses the droughts" from the first round, including Iowa 2012, which the challenge round still counted as missed. Keeping the hours is what makes the difference.
- Iowa 2012 has the "wrong" sign on average because the season shifted. Daytime uptake was higher in June and July (-6.5 and -4.3 µmol m⁻² s⁻¹ against a usual -7 and -26) and much lower in August (+6.8). That fits early planting after a warm spring, then the drought ending the season early. A single window mean hides this; the month × hour fingerprint shows it.

### Test 3: the most unusual whole year

| Site | Top 3 years at the tower (score) | Stands out at tower | Tile pixels where the top year stands out | Most common top year in the tile |
|---|---|---|---|---|
| Hainich | 2001 (4.07), 2018, 2006 | yes | 41% | 2001 (38%) |
| Harvard | 2015 (1.59), 2012, 2002 | no | 59% | 2006 (19%) |
| Amazon | 2016 (1.57), 2007, 2001 | no | 61% | 2016 (34%) |
| Yakutsk | 2003 (2.31), 2004, 2002 | yes | 69% | 2021 (16%) |
| Kruger | 2012 (2.00), 2004, 2010 | no | 43% | 2012 (30%) |
| Iowa | 2012 (2.31), 2013, 2001 | yes | 96% | 2012 (84%) |

- Far more than 5% of pixels have a top year that stands out (41 to 96%). Two reasons, which this run cannot separate: real unusual years, and years that are not Gaussian (the rotation test is exact only for Gaussian years, so heavy tails also count as "standing out"). Neighbouring pixels also share weather, so the shares are not independent.
- **The z score creates a false top year.** Hainich 2001 scores 4.07 against about 1.5 for every other year. Almost all of it comes from January to March 2001 (z of 8 to 9), where the absolute anomaly is small (-0.2 to -0.9) but the spread between years is tiny, so dividing by it blows the anomaly up. 2001 is also the most common top year in the Amazon tile (25%) and appears in Iowa (13%). It looks like a product artefact at the start of the record; the cause was not checked.

### Exploratory, after seeing the results: raw anomaly instead of z

Not part of the protocol, so treat as a lead, not a result.

- Ranked by the root mean square of the raw anomaly, the six events rank 2, 1, 2, 1, 3 and 1: still all in the top 3.
- The 2001 artefact mostly goes away: the most common top year becomes 2003 in the Hainich tile (29%), 2016 in Kruger (22%), 2016 in Amazon (31%), 2012 in Iowa (65%).
- Raw anomalies weight summer daytime most, because that is where NEE is large. That suits a user looking at the fingerprint, whose colours show raw values too.

## What this means for the anomaly mode

1. "Each year minus the typical year" on the month × hour fingerprint picks out real events at the tower and across the region. Build it.
2. Do not average away hours or months before ranking years; that is what hid the events in the first round.
3. Rank "most unusual years" by raw anomaly, not by z score, or quiet cells (winter, night) dominate. Show the anomaly in the variable's units.
4. Do not claim a labelled year is "significant". Whether a top year stands out from ordinary variation could not be calibrated here.
5. Flag 2001 to the FLUXCOM team: January to March 2001 differs from all other years at Hainich.

## Not tested

The hourly store with a real trend (ERA5) for the trend false-alarm check. Real users. Local solar time instead of UTC. Whether the 2001 pattern is in the inputs or the model. Event windows longer or shorter than the ones fixed here.
