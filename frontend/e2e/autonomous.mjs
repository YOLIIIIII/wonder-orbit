import assert from "node:assert/strict";
import { mkdir, writeFile } from "node:fs/promises";
import { chromium } from "playwright";

if (
  process.env.E2E_ALLOW_WRITE !== "true" ||
  ![
    "sqlite:///./.cache/intern-demo/demo.db",
    "sqlite:///./.cache/agent007-live/viewer.db",
  ].includes(process.env.DATABASE_URL)
)
  throw new Error("Dedicated demo database required");
const base = "http://127.0.0.1:5173";
const artifact = new URL("../../docs/assets/", import.meta.url);
await mkdir(artifact, { recursive: true });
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
  const evidence = [];
  for (const width of [1440, 390]) {
    await page.setViewportSize({ width, height: 1050 });
    await page.goto(base);
    await page.getByRole("button", { name: "今天想找点灵感" }).click();
    const primary = page.getByRole("button", { name: "帮我找点灵感" });
    assert.ok((await primary.getAttribute("class")).includes("primary"));
    await primary.hover();
    await page.waitForFunction(
      () =>
        getComputedStyle(document.querySelector(".autonomous-form .primary"))
          .backgroundColor === "rgb(104, 76, 150)",
    );
    assert.equal(
      await primary.evaluate((e) => getComputedStyle(e).backgroundColor),
      "rgb(104, 76, 150)",
    );
    await primary.focus();
    await page.keyboard.press("Tab");
    await page.keyboard.press("Shift+Tab");
    assert.equal(
      await primary.evaluate((e) => getComputedStyle(e).outlineStyle),
      "solid",
    );
    await page.screenshot({
      path: new URL(
        `demo-button-focus-${width}.png`,
        artifact,
      ).pathname.replace(/^\/([A-Z]:)/, "$1"),
      fullPage: true,
    });
    await primary.blur();
    await page
      .getByRole("button", { name: "帮我找点灵感" })
      .scrollIntoViewIfNeeded();
    await page.screenshot({
      path: new URL(`demo-entry-${width}.png`, artifact).pathname.replace(
        /^\/([A-Z]:)/,
        "$1",
      ),
      fullPage: true,
    });
    const responsePromise = page.waitForResponse(
      (r) =>
        r.url().endsWith("/api/agent/autonomous") &&
        r.request().method() === "POST",
    );
    let submissions = 0;
    await page.route("**/api/agent/autonomous", async (route) => {
      submissions++;
      await new Promise((resolve) => setTimeout(resolve, 700));
      await route.continue();
    });
    await page.getByRole("button", { name: "帮我找点灵感" }).click();
    const loading = page.getByRole("button", { name: "正在寻找灵感…" });
    assert.equal(await loading.isDisabled(), true);
    await page.locator(".autonomous-form").evaluate((form) => {
      form.requestSubmit();
      form.requestSubmit();
    });
    await page.screenshot({
      path: new URL(
        `demo-button-loading-${width}.png`,
        artifact,
      ).pathname.replace(/^\/([A-Z]:)/, "$1"),
      fullPage: true,
    });
    const response = await responsePromise;
    assert.equal(response.status(), 201);
    assert.equal(submissions, 1);
    await page.unroute("**/api/agent/autonomous");
    const run = await response.json();
    const state = run.state.autonomous;
    assert.equal(state.stop_reason, "completed");
    assert.equal(state.model_requests, 3);
    assert.equal(state.tool_executions, 2);
    assert.deepEqual(
      run.events.filter((e) => e.kind === "tool").map((e) => e.name),
      ["browse_stars", "get_star_details"],
    );
    assert.ok(
      state.evidence.every(
        (s) =>
          s.estimated_minutes <= 10 &&
          s.estimated_budget === 0 &&
          s.status !== "archived",
      ),
    );
    await page.getByRole("region", { name: "自主探索结果" }).waitFor();
    await page.getByText("实际工具结果与 Star ID").first().click();
    await page.screenshot({
      path: new URL(`demo-trace-${width}.png`, artifact).pathname.replace(
        /^\/([A-Z]:)/,
        "$1",
      ),
      fullPage: true,
    });
    assert.ok(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
    assert.equal(
      (
        await page.request.post(
          base + `/api/agent/runs/${run.run_id}/decision`,
          { data: { approved: true } },
        )
      ).status(),
      409,
    );
    evidence.push(run);
  }
  assert.deepEqual(
    await (await page.request.get(base + "/api/quests")).json(),
    before,
  );
  assert.deepEqual(errors, []);
  await writeFile(
    new URL("../../.cache/intern-demo/browser.json", import.meta.url),
    JSON.stringify(
      { database: process.env.DATABASE_URL, errors, runs: evidence },
      null,
      2,
    ),
  );
  console.log(
    "Dedicated Mock browser: desktop/mobile passed, no Quest writes, no overflow or page errors",
  );
} finally {
  await browser.close();
}
