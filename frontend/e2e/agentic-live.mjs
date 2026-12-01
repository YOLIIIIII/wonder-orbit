// Explicitly opt-in real integration. Never included in npm test/smoke.
import assert from "node:assert/strict";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { chromium } from "playwright";
if (process.env.E2E_LIVE_ALLOW !== "true")
  throw Error("Explicit real-model integration authorization required");
const expected =
  "sqlite:///" +
  (await readFile("../.cache/agent009/active-database.txt", "utf8")).trim();
if (process.env.DATABASE_URL !== expected)
  throw Error("Current synthetic session required");
const base = process.env.E2E_BASE_URL || "http://127.0.0.1:5173";
const artifact = "../.cache/agentic-live-review";
await mkdir(artifact, { recursive: true });
const browser = await chromium.launch();
try {
  const page = await browser.newPage({
    viewport: { width: 1440, height: 1050 },
  });
  page.setDefaultTimeout(180000);
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  const health = await (await page.request.get(base + "/api/health")).json();
  assert.equal(health.unified_live, true);
  assert.equal(health.mock_mode, false);
  assert.ok(
    (health.live_budget.development_batch?.remaining ??
      health.live_budget.max_requests - health.live_budget.requests) >= 5,
  );
  await page.goto(base);
  await page
    .getByRole("button", { name: "今天想找点灵感", exact: true })
    .click();
  await page.getByText("实时 Live · Qwen", { exact: true }).waitFor();
  await page
    .getByLabel("本次开放目标")
    .fill(
      "深海里为什么常见蓝绿色的生物发光？请查公开资料，读一个来源后用几句话解释，说明证据范围与未知。",
    );
  const response = page.waitForResponse(
    (r) =>
      r.url().endsWith("/api/agent/autonomous") &&
      r.request().method() === "POST",
  );
  await page.getByRole("button", { name: "帮我找点灵感", exact: true }).click();
  const reply = await response;
  assert.equal(reply.status(), 201);
  const run = await reply.json();
  await writeFile(
    "../.cache/agent009/browser-rag.json",
    JSON.stringify(run, null, 2),
  );
  assert.equal(run.mode, "live");
  assert.equal(
    run.status,
    "succeeded",
    JSON.stringify({ error: run.error_type, summary: run.summary }),
  );
  assert.ok(run.state.learning_card);
  assert.ok(run.state.citations.length);
  assert.ok(run.state.autonomous.model_requests <= 5);
  const result = page.getByRole("region", { name: "本次自主探索结果" });
  await result.getByText("从公开资料中发现").waitFor();
  for (const width of [1440, 390]) {
    await page.setViewportSize({ width, height: 1050 });
    await result.getByText("查看原文与说明", { exact: true }).click();
    for (const ref of run.state.citations)
      assert.ok(await result.locator(`a[href="${ref.url}"]`).count());
    await page.screenshot({
      path: `${artifact}/agent009-live-home-${width}.png`,
      fullPage: true,
    });
    assert.ok(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
    await result.getByText("查看原文与说明", { exact: true }).click();
  }
  await result.getByRole("button", { name: "查看本次执行过程" }).click();
  await page
    .getByRole("region", { name: "自主探索结果", exact: true })
    .waitFor();
  for (const width of [1440, 390]) {
    await page.setViewportSize({ width, height: 1050 });
    await page.screenshot({
      path: `${artifact}/agent009-live-trace-${width}.png`,
      fullPage: true,
    });
  }
  assert.deepEqual(errors, []);
  console.log(
    JSON.stringify({
      result: "PASS real Qwen + Tavily browser",
      run_id: run.run_id,
      requests: run.state.autonomous.model_requests,
      tools: run.events.filter((e) => e.kind === "tool").map((e) => e.name),
      usage: run.state.autonomous.usage,
    }),
  );
} finally {
  await browser.close();
}
