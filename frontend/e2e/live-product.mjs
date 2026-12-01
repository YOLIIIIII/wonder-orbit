import assert from "node:assert/strict";
import { mkdir } from "node:fs/promises";
import { chromium } from "playwright";
if (
  process.env.E2E_ALLOW_WRITE !== "true" ||
  process.env.DATABASE_URL !== "sqlite:///./.cache/release-20261201/browser.db"
)
  throw Error("Isolated database required");
const base = process.env.E2E_BASE_URL || "http://127.0.0.1:5173";
const artifact = "../.cache/release-20261201/browser";
await mkdir(artifact, { recursive: true });
const browser = await chromium.launch();
try {
  const page = await browser.newPage();
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  const health = await (await page.request.get(base + "/api/health")).json();
  assert.equal(health.autonomous_mode, "mock");
  const saved = await page.request.post(base + "/api/stars", {
    data: {
      title: "公开合成：音乐与云",
      original_text: "想听器乐曲，也想画云。",
      category: "创作",
      tags: ["音乐", "云"],
      estimated_minutes: 5,
      estimated_budget: 0,
      energy_level: "low",
    },
  });
  assert.equal(saved.status(), 201);
  const quests = await (await page.request.get(base + "/api/quests")).json();
  for (const width of [1440, 390]) {
    await page.setViewportSize({ width, height: 1050 });
    await page.goto(base);
    await page
      .getByRole("button", { name: "今天想找点灵感", exact: true })
      .click();
    const form = page.getByRole("region", { name: "自主探索", exact: true });
    await form.getByText("Mock 模拟 · 非真实模型").waitFor();
    await form
      .getByRole("button", { name: "想从音乐兴趣找一个放松的方向" })
      .click();
    assert.match(await page.getByLabel("本次开放目标").inputValue(), /音乐/);
    let count = 0;
    await page.route("**/api/agent/autonomous", async (route) => {
      count++;
      await new Promise((r) => setTimeout(r, 400));
      await route.continue();
    });
    const response = page.waitForResponse(
      (r) =>
        r.url().endsWith("/api/agent/autonomous") &&
        r.request().method() === "POST",
    );
    await form.getByRole("button", { name: "帮我找点灵感" }).click();
    assert.equal(
      await form.getByRole("button", { name: "正在寻找灵感…" }).isDisabled(),
      true,
    );
    await page.locator(".autonomous-form").evaluate((f) => {
      f.requestSubmit();
      f.requestSubmit();
    });
    const run = await (await response).json();
    assert.equal(count, 1);
    assert.equal(run.mode, "mock");
    await page.unroute("**/api/agent/autonomous");
    const result = page.getByRole("region", { name: "本次自主探索结果" });
    await result.waitFor();
    assert.ok(run.state.autonomous.final || run.state.autonomous.question);
    await result.scrollIntoViewIfNeeded();
    await page.screenshot({
      path: `${artifact}/live-product-home-${width}.png`,
      fullPage: true,
    });
    assert.ok(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
    await result.getByRole("button", { name: "查看本次执行过程" }).click();
    await page
      .getByRole("region", { name: "自主探索结果", exact: true })
      .waitFor();
    await page.getByText("实际工具结果与 Star ID").first().click();
    await page.screenshot({
      path: `${artifact}/live-product-trace-${width}.png`,
      fullPage: true,
    });
    assert.equal(
      (
        await page.request.post(
          base + `/api/agent/runs/${run.run_id}/decision`,
          { data: { approved: true } },
        )
      ).status(),
      409,
    );
  }
  assert.deepEqual(
    await (await page.request.get(base + "/api/quests")).json(),
    quests,
  );
  assert.deepEqual(errors, []);
  console.log(
    "PASS: homepage goal, examples, real Mock HTTP, duplicate prevention, inline result, trace, desktop/mobile screenshots, no overflow or Quest writes. No Live requests.",
  );
} finally {
  await browser.close();
}
