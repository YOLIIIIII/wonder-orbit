import { fileURLToPath } from "node:url";
process.chdir(fileURLToPath(new URL("..", import.meta.url)));
import assert from "node:assert/strict";
import { mkdir, writeFile } from "node:fs/promises";
import { chromium } from "playwright";
const base = "http://127.0.0.1:5194";
const dir = "../docs/assets/closure";
await mkdir(dir, { recursive: true });
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
const errors = [];
let blocked = 0;
page.on("pageerror", (e) => errors.push(e.message));
await page.route("**/api/**", (route) => {
  if (route.request().method() !== "GET") {
    blocked++;
    return route.abort();
  }
  return route.continue();
});
async function shot(name) {
  for (const width of [1440, 390]) {
    await page.setViewportSize({ width, height: 1000 });
    await page.screenshot({
      path: `${dir}/${name}-${width}.png`,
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
  await page.goto(base);
  await page.getByRole("button", { name: "微型探索", exact: true }).click();
  await page
    .getByLabel("探索星星卡片")
    .getByRole("button", { name: /画一张窗边的云/ })
    .click();
  await shot("explore");
  await page.getByRole("button", { name: "星星档案", exact: true }).click();
  await page
    .getByRole("button", { name: /画一张窗边的云/ })
    .first()
    .click();
  await page.getByRole("region", { name: "这颗星星的探索记录" }).waitFor();
  await page
    .getByRole("region", { name: "这颗星星的探索记录" })
    .locator("details")
    .first()
    .locator("summary")
    .click();
  await shot("history");
  await page
    .getByRole("dialog")
    .getByRole("button", { name: "关闭弹窗", exact: true })
    .click();
  await page.getByRole("button", { name: "体验手记", exact: true }).click();
  await shot("experience");
  for (const port of [5173, 5193]) {
    await page.goto(`http://127.0.0.1:${port}`);
    await page.getByRole("button", { name: "微型探索", exact: true }).click();
    await page
      .getByRole("heading", { name: "一次刚刚好的微型探索", exact: true })
      .waitFor();
    await shot(port === 5173 ? "product-live" : "mock");
  }
  assert.deepEqual(errors, []);
  assert.equal(blocked, 0);
  await writeFile(
    "../.cache/closure-20261203/browser.json",
    JSON.stringify(
      { errors, blocked, ports: [5194, 5173, 5193], screenshots: 10 },
      null,
      2,
    ),
  );
} finally {
  await browser.close();
}
