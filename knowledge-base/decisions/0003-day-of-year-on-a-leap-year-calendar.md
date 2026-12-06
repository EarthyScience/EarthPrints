# 0003. Day-of-year columns use a 366-day calendar

Status: accepted, 2026-11-23. Built in #172.

## Context

The typical year averages the same position in the year across years. Counting days from 1 January puts 1 March at day 59 in an ordinary year and day 60 in a leap year, so from March on, every leap year was compared with the wrong day of the other years. A tester caught it on the daily scale.

## Decision

Day positions run over 366 days. In years without 29 February, days from 1 March on move up by one, so 1 March is always position 60 and position 59 holds only leap days.

## Options rejected

- **365 positions, dropping 29 February.** Throws away a day of data every fourth year.
- **Day count from 1 January.** The misalignment above.

## Consequences

Position 59 has data from leap years only, so its typical value rests on fewer years. Its tooltip shows the count.

Model calendars (`noleap`, `360_day`) are decoded to real dates before binning (`src/lib/zarr/cfTime.ts`), so they go through the same mapping.

## Code

`isLeapYear` and the day branch of the bin index in `src/lib/plots/timeBins.ts`.
