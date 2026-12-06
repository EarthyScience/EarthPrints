// Captures the screenshots for a pull request from a spec file. Needs the app
// running (npm run dev).
//
//   node scripts/pr-screenshots.mjs shots.json out-dir
//
// shots.json:
//   [{ "name": "difference-monthly",
//      "store": "https://…", "variable": "t2m",   // optional, default store otherwise
//      "point": "51, 10.5",                       // optional, cell to pick
//      "clicks": ["Data#2", "shift+2016", "Fingerprint", "Difference"],
//                                                 // buttons, tabs or labels, in order;
//                                                 // "shift+" holds Shift (year ranges),
//                                                 // "#2" takes the second of that name
//      "phone": false }]                          // optional, 390 px wide
import { mkdirSync, readFileSync } from "node:fs";
import { launchBrowser, mapUrl, openPage, pickPoint, waitForPlot } from "./browser/launch.mjs";

const [specPath, outDir] = process.argv.slice(2);
if (!specPath || !outDir) {
  console.error("Usage: node scripts/pr-screenshots.mjs shots.json out-dir");
  process.exit(1);
}
const shots = JSON.parse(readFileSync(specPath, "utf8"));
mkdirSync(outDir, { recursive: true });

async function click(page, step) {
  const shift = step.startsWith("shift+");
  const [name, nth = "1"] = (shift ? step.slice("shift+".length) : step).split("#");
  const index = Number(nth) - 1;
  const options = shift ? { modifiers: ["Shift"] } : {};
  for (const role of ["button", "tab", "radio", "menuitem", "option"]) {
    const target = page.getByRole(role, { name, exact: true });
    if ((await target.count()) > index) return target.nth(index).click(options);
  }
  const text = page.getByText(name, { exact: true });
  if ((await text.count()) > index) return text.nth(index).click(options);
  throw new Error(`Nothing to click named "${name}"`);
}

const browser = await launchBrowser();
let failed = 0;
for (const shot of shots) {
  const viewport = shot.phone ? { width: 390, height: 844, scale: 3 } : { width: 1440, height: 900, scale: 2 };
  const { context, page, errors } = await openPage(browser, viewport);
  try {
    await page.goto(mapUrl(shot), { waitUntil: "domcontentloaded", timeout: 120_000 });
    if (shot.point) {
      await pickPoint(page, shot.point);
      const state = await waitForPlot(page);
      if (state !== "plotted") console.warn(`${shot.name}: ${state}`);
    }
    for (const name of shot.clicks ?? []) {
      await click(page, name);
      await page.waitForTimeout(800);
      // A click that changes the years starts a new download.
      if (await page.getByText("Loading time series").count()) await waitForPlot(page);
    }
    await page.waitForTimeout(1000);
    const path = `${outDir}/${shot.name}.png`;
    await page.screenshot({ path });
    console.log(`${path}${errors.length ? `  page errors: ${errors.join(" | ")}` : ""}`);
    if (errors.length) failed++;
  } catch (error) {
    failed++;
    console.error(`${shot.name}: ${error.message.split("\n")[0]}`);
  }
  await context.close();
}
await browser.close();
process.exit(failed ? 1 : 0);
