#!/usr/bin/env node
// Records a short video of a page while clicking through it.
//
//   node record.mjs <address> <file.webm> [--size phone|tablet|desktop] [--click <text>]...
//
// Run it in a project that has playwright-core or playwright. CHROMIUM_PATH
// selects another Chromium or Chrome program.
import { mkdtempSync, rmSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";
import { parseArgs } from "node:util";

const SIZES = {
  phone: { width: 390, height: 844 },
  tablet: { width: 768, height: 1024 },
  desktop: { width: 1280, height: 800 },
};

const { values, positionals } = parseArgs({
  allowPositionals: true,
  options: {
    size: { type: "string", default: "phone" },
    click: { type: "string", multiple: true, default: [] },
  },
});
const [address, file] = positionals;
const size = SIZES[values.size];
if (!address || !file?.endsWith(".webm") || !size) {
  console.error(
    "Usage: record.mjs <address> <file.webm> [--size phone|tablet|desktop] [--click <text>]...",
  );
  process.exit(2);
}

const load = createRequire(path.resolve("package.json"));
const { chromium } = (() => {
  try {
    return load("playwright-core");
  } catch {
    return load("playwright");
  }
})();

const folder = mkdtempSync(path.join(tmpdir(), "record-"));
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || undefined });
try {
  const context = await browser.newContext({
    viewport: size,
    recordVideo: { dir: folder, size },
  });
  const page = await context.newPage();
  page.setDefaultTimeout(5000);
  await page.goto(address, { waitUntil: "load", timeout: 30_000 });
  await page.waitForTimeout(1000);
  for (const text of values.click) {
    // The accessible name also finds icon buttons, such as a menu button.
    const control = page
      .getByRole("button", { name: text })
      .or(page.getByRole("link", { name: text }));
    await control
      .filter({ visible: true })
      .first()
      .click()
      .catch((cause) => {
        throw new Error(`Can't click a button or link named "${text}"`, { cause });
      });
    await page.waitForTimeout(1500);
  }
  const video = page.video();
  await context.close();
  await video.saveAs(file);
  console.log(file);
} finally {
  await browser.close();
  rmSync(folder, { recursive: true, force: true });
}
