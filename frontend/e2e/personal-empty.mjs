// Read-only verification against the isolated personal test server (never official data).
import { chromium } from "playwright";
import assert from "node:assert/strict";
import { fileURLToPath } from "node:url";
import { mkdir, writeFile } from "node:fs/promises";
const destination = fileURLToPath(
  new URL("../../data/private-evidence/personal-first-use", import.meta.url),
);
await mkdir(destination, { recursive: true });
const health = await (await fetch("http://127.0.0.1:8051/api/health")).json();
assert.equal(health.personal_mode, true);
assert.equal(health.live_budget.personal.requests, 0);
assert.equal(health.live_budget.personal.limit, 0);
const stats = await (await fetch("http://127.0.0.1:8051/api/stats")).json();
assert.deepEqual(stats, { stars: 0, quests: 0, completed: 0, categories: [] });
const browser = await chromium.launch();
const errors = [],
  checks = [];
let writes = 0;
try {
  const page = await browser.newPage();
  page.on("pageerror", (e) => errors.push(e.message));
  await page.route("**/api/**", (route) => {
    if (route.request().method() !== "GET") {
      writes++;
      return route.abort();
    }
    return route.continue();
  });
  const names = [
    "我的星屿",
    "收集星星",
    "星星档案",
    "兴趣轨道",
    "微型探索",
    "体验手记",
    "Agent 足迹",
    "我的偏好",
  ];
  for (const width of [1440, 390]) {
    await page.setViewportSize({ width, height: 1050 });
    await page.goto("http://127.0.0.1:5181");
    await page.getByText("个人档案 · Live", { exact: true }).waitFor();
    for (const [index, name] of names.entries()) {
      await page
        .getByRole("navigation", { name: "主导航" })
        .getByRole("button", { name: new RegExp(name) })
        .click();
      await page.waitForTimeout(150);
      if (name === "微型探索") {
        await page
          .getByRole("button", { name: "帮我找点灵感", exact: true })
          .click();
        await page
          .getByText("档案还是空的。先收藏第一个好奇", { exact: false })
          .waitFor();
        await page
          .getByRole("button", { name: "新的好奇", exact: true })
          .click();
        await page
          .getByText("个人模型预算尚未启用", { exact: false })
          .waitFor();
      }
      const text = await page.locator("body").innerText();
      assert.ok(!/合成用户|测试夹具|开发报告|demo-ocean/.test(text));
      const overflow = await page.evaluate(
        () => document.documentElement.scrollWidth > innerWidth,
      );
      assert.equal(overflow, false, `${name}/${width}`);
      await page.screenshot({
        path: `${destination}/${index}-${width}.png`,
        fullPage: true,
      });
      checks.push({ name, width, overflow });
    }
  }
  assert.equal(writes, 0);
  assert.deepEqual(errors, []);
  const final = await (await fetch("http://127.0.0.1:8051/api/health")).json();
  assert.equal(final.live_budget.personal.requests, 0);
  assert.equal(final.tavily_budget.requests, 0);
  await writeFile(
    fileURLToPath(
      new URL("../../.cache/personal-tests/browser.json", import.meta.url),
    ),
    JSON.stringify({ checks, errors, writes, qwen: 0, tavily: 0 }, null, 2),
  );
} finally {
  await browser.close();
}
