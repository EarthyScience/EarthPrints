<!-- BEGIN:nextjs-agent-rules -->

## This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` (resolved from this file's directory; in monorepos the `next` package may not be visible from the repo root) before writing any code. Heed deprecation notices.

This block is written and re-added by `next dev` — verify at `node_modules/next/dist/server/lib/generate-agent-files.js`. Removing it from a diff only re-creates the uncommitted change; committing it with your work keeps the tree clean.

<!-- END:nextjs-agent-rules -->

# EarthPrints

A browser app that opens a public Zarr store and plots the time series of one map cell as a line and as a fingerprint (hour of day against day of year). Live at https://earth-prints.vercel.app.

Read `ARCHITECTURE.md` before changing code: it maps the folders and the data flow. `CONTRIBUTING.md` covers branches and pull requests. Research notes and decisions live in `knowledge-base/`.

# Commands

```bash
npm install          # also copies the MapLibre worker into public/
npm run dev          # http://localhost:3000/map
npm test             # vitest
npx tsc --noEmit     # types
npm run lint         # eslint; warnings in public/maplibre-gl-*.mjs are expected
npm run build
```

If the map shows only its background colour, run `npm install`: the MapLibre worker files in `public/` are gitignored and copied by `postinstall`.

# Next.js docs: read targeted, not wholesale

The docs tree at `node_modules/next/dist/docs/` is 452 files, about 3 MB. Grep for the topic first:

```bash
find node_modules/next/dist/docs -name '*.md' | xargs grep -l 'YOUR_TOPIC' | head -5
```

Useful files:
- `01-app/01-getting-started/05-server-and-client-components.md`: "use client" rules
- `01-app/01-getting-started/06-fetching-data.md`: data fetching
- `01-app/01-getting-started/08-caching.md`: caching
- `01-app/01-getting-started/18-upgrading.md`: breaking changes against older Next.js

# Code rules

- Style with Tailwind utilities written inline in the JSX. Do not hoist class strings into constants. Use a custom CSS class only when a utility cannot express it. Design tokens are CSS variables aliased through `@theme inline` in `src/app/globals.css`.
- Build UI from the shadcn components in `src/components/ui`.
- Data plots use scientific colour maps (Crameri vik, berlin and the others in `src/lib/map/colormapTables.ts`), not the brand colours. Credit any new map in `THIRD_PARTY_NOTICES.md`.
- Comment only a non-obvious why: a constraint, a workaround, a surprising behaviour. No comments that restate the code.
- Keep the data layer free of React and browser-only APIs where it runs in the chunk worker (`src/lib/zarr/chunk.worker.ts`).
- Guard every value read from a store with `Number.isFinite`: missing data, masked cells and shifted edge hours are `NaN`.
- A UI rework keeps behaviour: chunked patch reads, the patch-window setting, cache warming, selected years, colour maps and exports. Move logic into hooks or `src/lib` unchanged; delete components you replace.

# UI and copy

- Follow the Lovable design reference in every UI detail: spacing, colour, motion, component behaviour and layout. Lovable reference files ("Remix of ... Lovable.html" and its `_files/` folder) are for local reference only. They are gitignored; never commit them.
- User-facing text is plain and concrete: say what is on screen and what it means. No metaphor, no selling, no sentence that restates the one before. Prefer two short paragraphs: what to do, then something worth knowing.
- No em dashes in any prose: copy, docs, commit messages and PR descriptions.

# Commits and pull requests

- Commits are authored by the repo owner only. Do NOT add a `Co-Authored-By: Claude` (or any AI assistant) trailer, and do not set the author or committer to an AI identity.
- Do not commit unless asked. Leave changes in the working tree.
- One branch and one pull request per change, from an up-to-date `main`. When a pull request has to merge before the next piece of work, wait for the merge before branching again.
- Update `ARCHITECTURE.md` and `knowledge-base/` in the same pull request as the code they describe.

# Testing every change

Test each change before you report it or commit it, not only at the end of a batch.

1. Run `npm test`, `npx tsc --noEmit` and `npm run lint` after every change.
2. For anything a user can see or any change to how data is read, run the app (`npm run dev`) and check the change in a browser on a real store: the default FLUXCOM-X-BASE store, plus a store that exercises the change (for example a kelvin store for temperature units, a failing URL for error copy). The examples in `src/lib/constants/datasets.ts` cover the store types.
3. For changes to the data layer or to behaviour shared by many stores, also run `node scripts/check-stores.mjs` (skill `check-stores`) and compare one cell against an independent read of the data or against `main`.
4. Say what was tested and how in the report: commands, stores, points and results. Name anything not tested rather than leaving it out.

# Skills

`.agents/skills/` holds the repeatable procedures (`.claude/skills` links to it): `check-stores`, `pr-screenshots` and `pr-description`. Use them instead of writing a one-off browser script or PR layout.
