// Read-only replay of preserved public Live results; zero new model calls.
import { chromium } from "playwright";
import { readFile, writeFile } from "node:fs/promises";
import assert from "node:assert/strict";
const load = async (batch, scenario) => {
  const data = JSON.parse(
    await readFile(`../docs/evidence/${batch}-20261203.json`, "utf8"),
  );
  const row = data.results.find((x) => x.scenario === scenario);
  return row.result || row.run;
};
const runs = await Promise.all([
  load("closure", "free-creation"),
  load("rc", "preference-followup"),
  load("stability", "B"),
  load("content", "B2"),
]);
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1440, height: 1050 } });
let writes = 0;
const errors = [],
  checks = [];
page.on("pageerror", (e) => errors.push(e.message));
await page.route("**/api/**", async (route) => {
  const req = route.request();
  if (req.method() !== "GET") {
    writes++;
    return route.abort();
  }
  const path = new URL(req.url()).pathname;
  if (path === "/api/agent/runs") return route.fulfill({ json: runs });
  const run = runs.find((r) => path === "/api/agent/runs/" + r.run_id);
  if (run) return route.fulfill({ json: run });
  return route.continue();
});
try {
  await page.goto("http://127.0.0.1:5197");
  await page.getByRole("button", { name: "Agent 足迹", exact: true }).click();
  for (const [i, run] of runs.entries()) {
    await page.locator(`[data-run-id="${run.run_id}"]`).click();
    await page.waitForFunction(
      (id) => document.querySelector(".run-detail .mono")?.textContent === id,
      run.run_id,
    );
    const kind = [
      "creative-history",
      "activity",
      "knowledge-history",
      "inspiration-history",
    ][i];
    if (kind === "activity")
      await page
        .getByRole("button", { name: "打开待确认结果", exact: true })
        .click();
    for (const width of [1440, 390]) {
      await page.setViewportSize({ width, height: 1050 });
      const root =
        kind === "activity"
          ? page.locator(".proposal.exploration-result").first()
          : page.locator(".run-detail");
      await root.scrollIntoViewIfNeeded();
      const computed = await root.evaluate((el) =>
        [
          ...el.querySelectorAll(
            ".exploration-result p, .exploration-result li, .exploration-result h3, .exploration-result h4, .exploration-result button, p.exploration-result",
          ),
        ].map((e) => {
          const s = getComputedStyle(e);
          return {
            tag: e.tagName,
            text: e.textContent.slice(0, 40),
            size: s.fontSize,
            color: s.color,
            lineHeight: s.lineHeight,
          };
        }),
      );
      assert.ok(computed.length, kind);
      assert.ok(
        computed
          .filter((c) => c.tag === "BUTTON")
          .every((c) => c.size === "14px"),
        kind + " buttons",
      );
      if (kind === "activity")
        assert.ok(
          computed
            .filter((c) => c.tag === "LI")
            .slice(0, 4)
            .every((c) => c.size === "16px" && c.color === "rgb(57, 49, 79)"),
          "step contrast",
        );
      assert.ok(
        computed.some((c) => c.size === "16px"),
        kind,
      );
      assert.ok(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
      await page.screenshot({
        path: `../docs/assets/content/${kind}-${width}.png`,
        fullPage: true,
      });
      checks.push({ kind, width, computed });
    }
    if (kind === "activity")
      await page
        .getByRole("button", { name: "Agent 足迹", exact: true })
        .click();
  }
  assert.equal(writes, 0);
  assert.deepEqual(errors, []);
  await writeFile(
    "../docs/evidence/content-reading-20261203.json",
    JSON.stringify(
      {
        source:
          "Read-only replay of preserved public Live runs; not new generation evidence",
        writes,
        errors,
        checks,
      },
      null,
      2,
    ),
  );
} finally {
  await browser.close();
}
