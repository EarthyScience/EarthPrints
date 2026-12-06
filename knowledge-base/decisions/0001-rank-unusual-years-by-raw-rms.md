# 0001. Rank unusual years by raw monthly differences

Status: accepted, 2026-11-22. Built in #172.

## Context

The fingerprint's Difference view lists the years furthest from the typical year. A year has to be reduced to one number for that list. Dividing each cell's difference by its spread across years (a z score) is the textbook choice, but in the pre-registered check on FLUXCOM it made January to March 2001 at Hainich the most unusual period of the record: the raw differences there are small (-0.2 to -0.9 µmol m⁻² s⁻¹), the spread between years is tiny, so the z scores reach 8 to 9. The same artefact showed up in the Amazon and Iowa tiles. See `research/anomaly-check.md`, test 3.

## Decision

Score each year by the root mean square of its monthly differences from the typical year, in the variable's own units, either sign. Show the score next to the year.

## Options rejected

- **Z scores per cell.** Quiet cells (winter, night) decide the ranking, and a product artefact at the start of the record ranks first.
- **Mean difference.** A year with a wet spring and a dry summer cancels out to zero. Iowa 2012 has the "wrong" sign on average because its season shifted.
- **Calling a top year significant.** Whether a top year stands out from ordinary variation could not be calibrated with 21 years, so the list never says so.

## Consequences

Raw differences weight summer daytime most, where values are large. That matches what the user sees, since the fingerprint's colours are raw values too. The six known events still rank 2, 1, 2, 1, 3 and 1 at their towers with this score (exploratory, after the protocol).

## Reconsider when

A store's variable has a spread that changes by orders of magnitude across the year (precipitation, for example), so raw differences in one season hide everything else.

## Code

`unusualYears` in `src/lib/plots/fingerprintAnomaly.ts`.
