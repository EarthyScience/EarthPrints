# Contributing

## Set up

```bash
npm install
npm run dev        # http://localhost:3000/map
```

Read [`ARCHITECTURE.md`](ARCHITECTURE.md) first. Coding agents also follow [`AGENTS.md`](AGENTS.md), which holds the same rules in more detail.

## Branches and pull requests

- Branch from an up-to-date `main`, one branch per change: `feat/...`, `fix/...`, `docs/...`, `chore/...`.
- Open a pull request into `main`. Stack a pull request on another branch only when it cannot work without it, and say so in the description.
- When the next piece of work needs a pull request that is still open, wait for it to merge, then branch from the updated `main`.
- Delete the branch after the merge.

A pull request description says why the change exists, what was tried, how it was tested and anything not tested; the diff already shows what changed. Add screenshots for visible changes. `.agents/skills/pr-description` and `pr-screenshots` spell out the layout and how to host the images.

## Testing

Before asking for review:

1. `npm test`, `npx tsc --noEmit` and `npm run lint` pass. Lint warnings in `public/maplibre-gl-*.mjs` are expected.
2. Anything a user can see, or any change to how data is read, has been checked in the browser on the default FLUXCOM-X-BASE store and on a store that exercises the change. The examples in the Data panel cover the store types: hourly, 8-daily, monthly, daily on a 360-day calendar, 3-hourly, a Gaussian grid and sharded Zarr v3.
3. Changes to the data layer have been compared against `main` or an independent read of the store (for example with xarray).

CI runs lint, tests and a build on every pull request and comments a Vercel preview link.

## Code and copy

- Tailwind utilities inline in the JSX; shadcn components from `src/components/ui`.
- Scientific colour maps for data, credited in `THIRD_PARTY_NOTICES.md`.
- Comments only for a non-obvious why.
- User-facing text is plain and concrete, without em dashes.

## Documentation

Update `ARCHITECTURE.md` and `knowledge-base/` in the same pull request as the code they describe. A decision that will outlast the pull request (a method, a limit, a default) gets a short note in `knowledge-base/decisions/`.

## Dependencies

Dependabot opens update pull requests. Update Next.js on its own and test it in the browser; batch the rest.
