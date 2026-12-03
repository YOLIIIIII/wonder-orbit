import { chromium } from "playwright";
import { mkdir, writeFile } from "node:fs/promises";
import assert from "node:assert/strict";
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
const errors = [];
let posts = 0;
page.on("pageerror", (e) => errors.push(e.message));
await page.route("**/api/**", (r) => {
  if (r.request().method() !== "GET") {
    posts++;
    return r.abort();
  }
  return r.continue();
});
await mkdir("../docs/assets/rc", { recursive: true });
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
  await page
    .getByRole("button", { name: "今天想找点灵感", exact: true })
    .waitFor();
  await shot("home");
  await page
    .getByRole("button", { name: "今天想找点灵感", exact: true })
    .click();
  assert.equal(
    await page
      .getByRole("button", { name: "帮我找点灵感", exact: true })
      .getAttribute("aria-pressed"),
    "true",
  );
  await shot("inspiration");
  await page.getByRole("button", { name: "我的星星", exact: true }).click();
  await shot("stars");
  assert.equal(
    await page
      .getByLabel("探索星星卡片")
      .evaluate((e) => getComputedStyle(e).overflowY),
    "visible",
  );
  await page.getByRole("button", { name: "新的好奇", exact: true }).click();
  await shot("free");
  assert.equal(await page.getByLabel("探索星星卡片").count(), 0);
  assert.equal(posts, 0);
  assert.deepEqual(errors, []);
  await writeFile(
    "../.cache/rc-20261203/browser.json",
    JSON.stringify(
      { posts, errors, widths: [1440, 390], screenshots: 8 },
      null,
      2,
    ),
  );
} finally {
  await browser.close();
}
