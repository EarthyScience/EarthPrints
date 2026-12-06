---
trigger: always_on
---

# EarthPrints project rules

The rules for this repo live in `AGENTS.md` at the root, and the code map in `ARCHITECTURE.md`. Read both before changing code. This file keeps only the invariants that are easy to break.

- **Colour scales take both extents.** `fingerprintColorScale(id)` in `src/lib/map/fingerprintScale.ts` returns `(value, negMax, posMax) => colour`. Pass the extents from `asymmetricExtents(values)` or, for a difference view, `symmetricAbsMax(values)` for both.
- **Colour bars sample the scale.** Build gradients with `fingerprintRampGradient` or `fingerprintRampSamples`, never from two or three endpoint stops, and place the zero label at `zeroFrac(negMax, posMax)`.
- **Export palettes.** The PDF uses `defaultColormapId(true)` (vik); the PNG badge uses the user's palette; CSV and XLSX carry no colours.
- **Missing values are `NaN`.** Guard arithmetic on store values with `Number.isFinite`.
- **"use client".** Any component with state, effects, refs, context or event handlers starts with `"use client"`.
- **HiDPI canvases.** Pass the pixel ratio through; do not hardcode `devicePixelRatio` or `1` in render paths. Exports use `EXPORT_PIXEL_RATIO` from `src/lib/export/plotSize.ts`.
- **The chunk worker stays pure.** `src/lib/zarr/chunk.worker.ts` and what it imports must not use React or the DOM.
