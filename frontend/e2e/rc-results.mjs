import { chromium } from "playwright";
import { readFile, writeFile } from "node:fs/promises";
import assert from "node:assert/strict";
const data = JSON.parse(
  await readFile("../docs/evidence/rc-20261203.json", "utf8"),
);
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
let posts = 0;
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));
await page.route("**/api/**", (r) => {
  if (r.request().method() !== "GET") {
    posts++;
    return r.abort();
  }
  return r.continue();
});
async function shot(name) {
  for (const width of [1440, 390]) {
    await page.setViewportSize({ width, height: 1000 });
    await page.screenshot({
      path: `../docs/assets/rc/${name}-${width}.png`,
      fullPage: true,
    });
    assert.ok(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
  }
  await page.setViewportSize({ width: 1440, height: 1000 });
}
try {
  await page.goto("http://127.0.0.1:5195");
  await page.getByRole("button", { name: "Agent 足迹", exact: true }).click();
  const r = data.results.find(
    (x) => x.scenario === "preference-followup",
  ).result;
  await page.locator(`[data-run-id="${r.run_id}"]`).click();
  await page
    .getByRole("button", { name: "打开待确认结果", exact: true })
    .click();
  await shot("listening-result");
  await page.getByRole("button", { name: "Agent 足迹", exact: true }).click();
  const k = data.results.find(
    (x) => x.scenario === "ocean-contract-fixed",
  ).result;
  await page.locator(`[data-run-id="${k.run_id}"]`).click();
  await page.getByRole("region", { name: "基于材料的知识微探索" }).waitFor();
  await shot("ocean-knowledge-history");
  assert.equal(posts, 0);
  assert.deepEqual(errors, []);
  await writeFile(
    "../.cache/rc-20261203/results-browser.json",
    JSON.stringify({ posts, errors, screenshots: 4 }, null, 2),
  );
} finally {
  await browser.close();
}
