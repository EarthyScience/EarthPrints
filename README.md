# EarthPrints

Open a public Zarr store in the browser, click a place on the map, and see that cell's time series as a line and as a fingerprint: hour of day against day of year, one strip per year.

**Live:** [earth-prints.vercel.app](https://earth-prints.vercel.app)

![The fingerprint of net ecosystem exchange for a cell in Thuringia, 2021](knowledge-base/images/fingerprint.png)

## What it does

- **Opens any public Zarr v2 or v3 store** with a time, latitude and longitude axis, from an `https://`, `s3://` or `gs://` address. The default is FLUXCOM-X-BASE net ecosystem exchange, hourly at 0.05°. The Data panel lists tested example stores: ESDC, CMIP6 models, NOAA GFS and NASA POWER.
- **Reads only what it needs.** A click downloads the chunks that hold that cell's series, decodes them in a Web Worker and keeps a patch of nearby cells in memory, so nearby clicks are instant.
- **Plots the series** as a line (hourly to monthly) and as a fingerprint (by day, week, month or year), on the local solar clock or UTC.
- **Compares years.** The fingerprint can show the typical year (mean, median or spread across the selected years) or each year's difference from it, and ranks the years furthest from typical.
- **Exports** the series as CSV or Excel, a PDF report with the map, plots and provenance, a square PNG badge, or all of them in a zip.

Everything runs in the browser. There is no backend and no account.

## Run it

Needs Node.js 20.9 or newer.

```bash
git clone https://github.com/EarthyScience/EarthPrints.git
cd EarthPrints
npm install
npm run dev        # http://localhost:3000/map
```

```bash
npm test           # unit tests (vitest)
npx tsc --noEmit   # type check
npm run lint       # ESLint
npm run build      # production build
```

Every pull request runs lint, tests and a build, and gets a Vercel preview link.

## Open your own store

Paste the store's address into the Data panel, or add it to the page URL:

```
https://earth-prints.vercel.app/map?store=<store URL>&var=<variable>
```

The store must allow requests from the browser (CORS). A series that would need more than 400 downloads or 2 GB is refused, with an offer to load the first days that fit; stores with only a few time steps per chunk run into this.

## Documentation

- [`ARCHITECTURE.md`](ARCHITECTURE.md): the code map and data flow
- [`CONTRIBUTING.md`](CONTRIBUTING.md): branches, pull requests and testing
- [`AGENTS.md`](AGENTS.md): rules for coding agents
- [`knowledge-base/`](knowledge-base/): research notes and decisions

## Built with

[Next.js](https://nextjs.org), TypeScript, Tailwind CSS and [shadcn/ui](https://ui.shadcn.com); [MapLibre GL](https://maplibre.org) for the map; [zarrita.js](https://github.com/manzt/zarrita.js) for Zarr; [Recharts](https://recharts.org) for the line plot; jsPDF and write-excel-file for exports.

## Data and credits

- FLUXCOM-X-BASE: Nelson, J. A. et al. (2024). X-BASE: the first terrestrial carbon and water flux products from an extended data-driven scaling framework, FLUXCOM-X. *Biogeosciences*, 21, 5079–5115. https://doi.org/10.5194/bg-21-5079-2024
- Colour maps: Crameri, F. (2023). *Scientific colour maps*. See [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) for these and the other sources.

## Team

Anastasiia Ivanchenko and Dr. Lazaro Alonso Silva (Max Planck Institute for Biogeochemistry, Jena).

## Licence

Apache 2.0. See [`LICENSE`](LICENSE). To cite EarthPrints, use [`CITATION.cff`](CITATION.cff) or the "Cite this repository" button on GitHub.
