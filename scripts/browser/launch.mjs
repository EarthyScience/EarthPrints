import { existsSync, readdirSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";
import { chromium } from "playwright";

export const BASE_URL = process.env.EARTHPRINTS_URL ?? "http://localhost:3000";

const SHELL_BINARIES = [
  "chrome-headless-shell-mac-arm64/chrome-headless-shell",
  "chrome-headless-shell-mac-x64/chrome-headless-shell",
  "chrome-headless-shell-linux64/chrome-headless-shell",
];

// Playwright looks for the browser build matching its own version. After a
// Playwright update that build is often not downloaded yet, while an older
// one is; any recent headless shell drives the app fine.
function cachedShell() {
  const cache = join(homedir(), process.platform === "darwin" ? "Library/Caches/ms-playwright" : ".cache/ms-playwright");
  if (!existsSync(cache)) return undefined;
  const builds = readdirSync(cache)
    .filter((name) => name.startsWith("chromium_headless_shell-"))
    .sort((a, b) => Number(b.split("-")[1]) - Number(a.split("-")[1]));
  for (const build of builds) {
    for (const binary of SHELL_BINARIES) {
      const path = join(cache, build, binary);
      if (existsSync(path)) return path;
    }
  }
  return undefined;
}

export async function launchBrowser() {
  if (process.env.CHROMIUM_PATH) return chromium.launch({ executablePath: process.env.CHROMIUM_PATH });
  try {
    return await chromium.launch();
  } catch (error) {
    const executablePath = cachedShell();
    if (!executablePath) {
      throw new Error(`No Chromium found. Run: npx playwright install chromium-headless-shell\n${error.message}`);
    }
    return chromium.launch({ executablePath });
  }
}

/** A page with the guided tour marked as seen and the Next.js dev badge hidden. */
export async function openPage(browser, { width = 1440, height = 1000, scale = 1 } = {}) {
  const context = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: scale });
  await context.addCookies([{ name: "earthprints_guide_seen", value: "1", url: BASE_URL }]);
  await context.addInitScript(() => {
    addEventListener("DOMContentLoaded", () => {
      const style = document.createElement("style");
      style.textContent = "nextjs-portal{display:none!important}";
      document.head.append(style);
    });
  });
  const page = await context.newPage();
  const errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  return { context, page, errors };
}

export function mapUrl({ store, variable } = {}) {
  const params = new URLSearchParams();
  if (store) params.set("store", store);
  if (variable) params.set("var", variable);
  const query = params.toString();
  return `${BASE_URL}/map${query ? `?${query}` : ""}`;
}

/** Picks a cell through the search box, as a user would. */
export async function pickPoint(page, point) {
  const box = page.getByPlaceholder("Search address or coordinates");
  await box.waitFor({ timeout: 60_000 });
  await box.fill(point);
  await box.press("Enter");
}

/** Waits until the cell's series has loaded: "plotted", "alert: …" or "timeout". */
export async function waitForPlot(page, timeoutMs = 120_000) {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    await page.waitForTimeout(1000);
    const busy =
      (await page.getByText("Loading time series").count()) +
      (await page.locator("[role=progressbar]").count());
    if (busy) continue;
    const alert = (await page.locator("[role=alert]").allInnerTexts()).join(" ").trim();
    if (alert) return `alert: ${alert.slice(0, 200)}`;
    // The line plot's caption ("8,760 hourly steps · …") only appears once data is drawn.
    if (await page.getByText(/ steps · /).count()) return "plotted";
  }
  return "timeout";
}
