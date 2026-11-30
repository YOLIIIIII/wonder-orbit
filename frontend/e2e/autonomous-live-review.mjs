import assert from "node:assert/strict";
import { readFile, writeFile } from "node:fs/promises";
import { chromium } from "playwright";
if (process.env.DATABASE_URL !== "sqlite:///./.cache/agent007-live/viewer.db")
  throw new Error("Dedicated audit viewer required");
const base = "http://127.0.0.1:5173";
const publicEvidence = JSON.parse(
  await readFile(
    new URL("../../docs/evidence/agent007-live.json", import.meta.url),
    "utf8",
  ),
);
const browser = await chromium.launch();
try {
  const page = await browser.newPage();
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  assert.equal(
    (await (await page.request.get(base + "/api/health")).json()).mock_mode,
    true,
  );
  const stars = await (await page.request.get(base + "/api/stars")).json();
  assert.equal(stars.length, 7);
  assert.ok(stars.every((s) => s.id.startsWith("demo-")));
  const before = await (await page.request.get(base + "/api/quests")).json();
  const actual = publicEvidence.results.cases.A;
  for (const width of [1440, 390]) {
    await page.setViewportSize({ width, height: 1050 });
    await page.goto(base);
    await page
      .getByRole("navigation", { name: "主导航" })
      .getByRole("button", { name: /^Agent 足迹/ })
      .click();
    const runs = await (
      await page.request.get(base + "/api/agent/runs")
    ).json();
    await page
      .locator(".run-list button")
      .nth(runs.findIndex((r) => r.run_id === actual.run_id))
      .click();
    await page.getByRole("heading", { name: "自主探索 · Live" }).waitFor();
    await page.getByText(/已达到本次决策上限/).waitFor();
    await page.getByText("实际工具结果与 Star ID").first().click();
    assert.equal(
      runs.find((r) => r.run_id === actual.run_id).state.autonomous.usage
        .total_tokens,
      3328,
    );
    assert.ok(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
    await page.screenshot({
      path: new URL(
        `../../docs/assets/agent007-live-A-${width}.png`,
        import.meta.url,
      ).pathname.replace(/^\/([A-Z]:)/, "$1"),
      fullPage: true,
    });
  }
  // Mock empty result: actual isolated API graph, no model service.
  const emptyResponse = await page.request.post(
    base + "/api/agent/autonomous",
    {
      data: {
        text: "只剩一分钟，零预算找点灵感",
        available_minutes: 1,
        budget: 0,
      },
    },
  );
  assert.equal(emptyResponse.status(), 201);
  const empty = await emptyResponse.json();
  assert.equal(empty.mode, "mock");
  assert.equal(empty.state.autonomous.stop_reason, "clarification_required");
  assert.equal(empty.state.autonomous.final, null);
  await page.reload();
  await page
    .getByRole("navigation", { name: "主导航" })
    .getByRole("button", { name: /^Agent 足迹/ })
    .click();
  await page.locator(".run-list button").first().click();
  await page.getByText("需要你补充一点信息", { exact: false }).waitFor();
  // Failure rendering uses an explicitly Mock fixture; no extra Live request or business write.
  const fixture = structuredClone(empty);
  fixture.run_id = "mock-ui-failure-fixture";
  fixture.status = "failed";
  fixture.error_type = "model_failure";
  fixture.summary = "Mock界面失败夹具";
  Object.assign(fixture.state.autonomous, {
    stop_reason: "model_failure",
    safe_error: "model_failure",
    question: null,
  });
  await page.route("**/api/agent/runs", (route) =>
    route.fulfill({ json: [fixture] }),
  );
  await page.route("**/api/agent/runs/mock-ui-failure-fixture", (route) =>
    route.fulfill({ json: fixture }),
  );
  await page.goto(base);
  await page
    .getByRole("navigation", { name: "主导航" })
    .getByRole("button", { name: /^Agent 足迹/ })
    .click();
  await page.locator(".run-list button").first().click();
  await page.getByText("模型请求失败，本次已停止", { exact: false }).waitFor();
  assert.deepEqual(
    await (await page.request.get(base + "/api/quests")).json(),
    before,
  );
  assert.deepEqual(errors, []);
  await writeFile(
    new URL("../../.cache/agent007-live/review-browser.json", import.meta.url),
    JSON.stringify(
      {
        live_run_id: actual.run_id,
        empty_mock_run: empty.run_id,
        failure: "mock UI fixture",
        widths: [1440, 390],
        errors,
        extra_live_requests: 0,
      },
      null,
      2,
    ),
  );
  console.log(
    "Live audit readback + budget stop, Mock empty/failure UI passed; zero extra Live requests",
  );
} finally {
  await browser.close();
}
