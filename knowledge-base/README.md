# Knowledge base

What EarthPrints decided and why, and the analysis behind it. Code-level facts live in [`ARCHITECTURE.md`](../ARCHITECTURE.md); rules for changing the code live in [`AGENTS.md`](../AGENTS.md).

- `decisions/`: one short record per lasting choice (a method, a limit, a default). Read these before changing the code they name.
- `research/`: the analyses the decisions came from, with their protocols, scripts and raw results.
- `images/`: pictures used by the README and the notes.

## Decisions

| # | Decision | Date |
|---|---|---|
| [0001](decisions/0001-rank-unusual-years-by-raw-rms.md) | Rank unusual years by the root mean square of raw monthly differences, not z scores | 2026-11-22 |
| [0002](decisions/0002-count-months-and-years-with-enough-data.md) | A month counts with 80% of its days, a year with 9 counted months | 2026-11-23 |
| [0003](decisions/0003-day-of-year-on-a-leap-year-calendar.md) | Day-of-year columns use a 366-day calendar | 2026-11-23 |
| [0004](decisions/0004-no-forecasts-from-past-data.md) | No forecasts computed from past years | 2026-11-04 |
| [0005](decisions/0005-offer-only-stores-that-plot.md) | Example stores must open in the browser and load a point's series in under 400 downloads | 2026-11-28 |

Open: the minimum number of years before a trend verdict is shown (15 or 20). The evidence is in `research/era5-trend-check.md`, test 2.

## Research

| Note | Date | Question | Answer |
|---|---|---|---|
| [trends.md](research/trends.md) | 2026-11-03 to 04 | Which views of change across years tell a user something true, for any store? | Yearly trend with the smallest detectable change, stripes, and a difference fingerprint; change points and per-cell counts give false alarms. Read the review round first. |
| [forecast.md](research/forecast.md) | 2026-11-03 | Can EarthPrints forecast the next years from past years? | No. No method beat the plain average of past years on FLUXCOM. A labelled climate-model scenario is the only forward view worth adding. |
| [anomaly-check.md](research/anomaly-check.md) | 2026-11-22 | Does "each year minus the typical year" find known droughts and heat events? | Yes: all six events rank in the top 3 at their tower (p < 0.00001). Z scores invent a false top year (Hainich 2001). |
| [era5-trend-check.md](research/era5-trend-check.md) | 2026-11-22 | Do the trend rules hold on an hourly store that is really warming? | False alarms stay at or below 6%, but 15 to 20 years find real warming only 9 to 20% of the time. Averaging over an area does not help. |
| [data-science-log.md](research/data-science-log.md) | November 2026 | What came up across all of the above? | Fifteen problems met on the way (honest backtests, power, multiple testing, products that are not ground truth) and what was done about each. |

`research/reports/` holds the full tester and reviewer reports the notes summarise, `research/mocks/` the mock-up images of each candidate view, and `research/scripts/` the Python that produced the numbers, with raw output dated in the file name.

## Adding to it

- **A decision:** copy the shape of an existing record: context, decision, options rejected, when to reconsider, and the code it governs. Number it next in line. When a decision changes, write a new record and mark the old one "Replaced by NNNN" instead of editing it.
- **Research:** fix the protocol (data, test, what counts as a pass) and write it down before computing any result. Keep the script and its raw output under `research/scripts/`, and say in the note what was not tested.
- Update this index in the same pull request.
