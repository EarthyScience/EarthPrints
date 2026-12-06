// Opens every example store from the Data panel, picks one cell and reports
// whether its series plots. Needs the app running (npm run dev).
//
//   node scripts/check-stores.mjs [--point "51, 10.5"] [--only CESM2] [--shots dir]
//   node scripts/check-stores.mjs --store https://… --variable t2m   # any store
//
// Exits 1 when any store does not plot or the page throws.
import { mkdirSync, readFileSync } from "node:fs";
import { parseArgs } from "node:util";
import { launchBrowser, mapUrl, openPage, pickPoint, waitForPlot } from "./browser/launch.mjs";

const { values: args } = parseArgs({
  options: {
    point: { type: "string", default: "51, 10.5" },
    only: { type: "string" },
    store: { type: "string" },
    variable: { type: "string" },
    shots: { type: "string" },
  },
});

function examples() {
  const source = readFileSync(new URL("../src/lib/constants/datasets.ts", import.meta.url), "utf8");
  const literal = (text) => (text.startsWith('"') ? JSON.parse(text) : undefined);
  return [
    ...source.matchAll(/label: "([^"]+)"[\s\S]*?url: ("[^"]+"|ZARR_STORE\.url)[\s\S]*?variable: ("[^"]+"|ZARR_STORE\.defaultVariable)/g),
  ]
    .map(([, label, url, variable]) => ({ label, store: literal(url), variable: literal(variable) }))
    .filter((entry) => !args.only || entry.label.includes(args.only));
}
const stores = args.store ? [{ label: args.store, store: args.store, variable: args.variable }] : examples();
if (stores.length === 0) {
  console.error("No example stores found in src/lib/constants/datasets.ts (or none match --only).");
  process.exit(1);
}
if (args.shots) mkdirSync(args.shots, { recursive: true });

const browser = await launchBrowser();
let failed = 0;
for (const entry of stores) {
  const { context, page, errors } = await openPage(browser);
  const start = Date.now();
  let state;
  try {
    await page.goto(mapUrl(entry), { waitUntil: "domcontentloaded", timeout: 120_000 });
    await pickPoint(page, args.point);
    state = await waitForPlot(page);
  } catch (error) {
    state = `error: ${error.message.split("\n")[0]}`;
  }
  const seconds = Math.round((Date.now() - start) / 1000);
  if (state !== "plotted" || errors.length) failed++;
  console.log(`${state === "plotted" && !errors.length ? "ok  " : "FAIL"}  ${entry.label}: ${state} in ${seconds} s${errors.length ? `, page errors: ${errors.join(" | ")}` : ""}`);
  if (args.shots) {
    await page.screenshot({ path: `${args.shots}/${entry.label.replace(/[^a-z0-9]+/gi, "-").toLowerCase()}.png` });
  }
  await context.close();
}
await browser.close();
console.log(`\n${stores.length - failed} of ${stores.length} stores plotted at ${args.point}.`);
process.exit(failed ? 1 : 0);
