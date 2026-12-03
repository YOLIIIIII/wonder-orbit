// Explicit opt-in, no replay: dedicated public synthetic content batch only.
import { chromium } from "playwright";
import { readFile, writeFile, mkdir } from "node:fs/promises";
import assert from "node:assert/strict";
if (process.env.CONTENT_LIVE_ALLOW !== "true")
  throw Error("Explicit opt-in required");
const scenario = process.argv[2];
assert.ok(["A", "B", "B2", "C"].includes(scenario));
const file = "../docs/evidence/content-20261203.json";
const data = await readFile(file, "utf8")
  .then(JSON.parse)
  .catch(() => ({ results: [] }));
assert.ok(
  !data.results.some((x) => x.scenario === scenario),
  "Never replay a scenario",
);
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1440, height: 1050 } });
page.setDefaultTimeout(180000);
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));
await mkdir("../docs/assets/content", { recursive: true });
try {
  const health = await (
    await page.request.get("http://127.0.0.1:5197/api/health")
  ).json();
  assert.equal(health.live_budget.development_batch.limit, 6);
  assert.equal(health.live_budget.development_batch.token_limit, 15000);
  assert.ok(health.live_budget.development_batch.remaining > 0);
  await page.goto("http://127.0.0.1:5197");
  await page.getByRole("button", { name: "微型探索", exact: true }).click();
  await page
    .getByRole("button", {
      name: scenario === "C" ? "新的好奇" : "帮我找点灵感",
      exact: true,
    })
    .click();
  if (!scenario.startsWith("B"))
    await page
      .getByLabel("今天想靠近哪份好奇？")
      .fill(
        scenario === "A"
          ? "器乐曲"
          : "为什么白天有时也能看见月亮？请查可靠公开资料，直接解释关键原因，只说已读片段直接支持的内容。",
      );
  if (scenario === "C")
    await page.getByRole("radio", { name: /想了解一点知识/ }).check();
  const response = page.waitForResponse(
    (r) =>
      r.url().endsWith("/api/agent/runs") && r.request().method() === "POST",
  );
  await page.getByRole("button", { name: "开始探索", exact: true }).click();
  const reply = await response;
  const result = await reply.json();
  data.results.push({ scenario, http_status: reply.status(), result });
  data.health = await (
    await page.request.get("http://127.0.0.1:5197/api/health")
  ).json();
  await writeFile(file, JSON.stringify(data, null, 2));
  await page.getByRole("region", { name: "本次探索结果" }).waitFor();
  const checks = [];
  for (const width of [1440, 390]) {
    await page.setViewportSize({ width, height: 1050 });
    await page
      .getByRole("region", { name: "本次探索结果" })
      .scrollIntoViewIfNeeded();
    checks.push(
      await page.evaluate(() => ({
        width: innerWidth,
        overflow: document.documentElement.scrollWidth > innerWidth,
        typography: [
          ...document.querySelectorAll(
            ".exploration-result h3, .exploration-result h4, .exploration-result p, .exploration-result button",
          ),
        ].map((e) => {
          const s = getComputedStyle(e);
          return {
            tag: e.tagName,
            text: e.textContent.slice(0, 80),
            size: s.fontSize,
            color: s.color,
            lineHeight: s.lineHeight,
          };
        }),
      })),
    );
    await page.screenshot({
      path: `../docs/assets/content/${scenario}-${width}.png`,
      fullPage: true,
    });
  }
  data.results.at(-1).browser = { errors, checks };
  await writeFile(file, JSON.stringify(data, null, 2));
  assert.deepEqual(errors, []);
  assert.ok(checks.every((c) => !c.overflow));
  console.log(
    JSON.stringify(
      {
        scenario,
        status: result.status,
        final: result.state?.autonomous?.final,
        health: data.health,
      },
      null,
      2,
    ),
  );
} finally {
  await browser.close();
}
