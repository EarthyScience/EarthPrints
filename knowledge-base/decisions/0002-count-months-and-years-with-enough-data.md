# 0002. A month counts with 80% of its days, a year with 9 counted months

Status: accepted, 2026-11-23. Built in #172.

## Context

Stores have gaps, records that start or stop mid-year, and a current year that is still running. On NASA POWER the part year 2026 ranked as the most unusual year, only because a yearly mean of January to October leans towards the seasons it covers. A tester also found that a single day of a new month counted as a whole month. The trend rules in `research/trends.md` ("Rules for any store") had already set the same thresholds for the same reason.

## Decision

- A month counts when at least 80% of its days have data.
- A year enters the ranking with at least 9 counted months. Years with fewer are listed as "not ranked", with the reason.
- Yearly differences are built from monthly differences, never from a raw yearly mean.

## Options rejected

- **Any data counts.** One day of a month, or a part year, swings the result.
- **Whole years only.** Drops a year for one missing week, which loses most short records.
- **A raw yearly mean for part years.** Leans towards the seasons covered; month differences do not.

## Reconsider when

A store's time steps are coarser than a month allows for (8-daily stores have 3 to 4 windows a month; the trend note counts 3 windows as enough).

## Code

`MIN_MONTH_COVERAGE`, `MIN_RANKED_MONTHS` and `yearlyDifference` in `src/lib/plots/fingerprintAnomaly.ts`.
