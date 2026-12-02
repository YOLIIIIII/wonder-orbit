// Explicit opt-in: fixed public database and shared persistent batch in core_demo.py.
import assert from "node:assert/strict";
import { mkdir, writeFile, readFile } from "node:fs/promises";
import { chromium } from "playwright";
if (process.env.CORE_LIVE_ALLOW !== "true")
  throw Error("Explicit Live opt-in required");
const base = "http://127.0.0.1:5190";
const out = "../.cache/integration-20261203";
await mkdir(out, { recursive: true });
await mkdir("../docs/assets/core-integration", { recursive: true });
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1440, height: 1050 } });
page.setDefaultTimeout(180000);
const resume = process.env.CORE_LIVE_RESUME === "true";
const errors = [],
  results = resume
    ? JSON.parse(await readFile(out + "/live-runs.json", "utf8"))
    : [];
page.on("pageerror", (e) => errors.push(e.message));
const health = await (await page.request.get(base + "/api/health")).json();
assert.equal(health.unified_live, true);
assert.equal(health.live_budget.development_batch.limit, 20);
assert.equal(health.live_budget.development_batch.token_limit, 50000);
if (!resume)
  assert.equal(
    health.live_budget.development_batch.requests,
    0,
    "Do not rerun this batch script",
  );
async function shot(name) {
  for (const width of [1440, 390]) {
    await page.setViewportSize({ width, height: 1050 });
    await page.screenshot({
      path: `../docs/assets/core-integration/${name}-${width}.png`,
      fullPage: true,
    });
    assert.ok(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
      name + " horizontal overflow",
    );
  }
  await page.setViewportSize({ width: 1440, height: 1050 });
}
async function submit(name, button, endpoint = "/api/agent/runs") {
  const response = page.waitForResponse(
    (r) => r.url().endsWith(endpoint) && r.request().method() === "POST",
  );
  await button.click();
  const reply = await response;
  assert.equal(reply.status(), 201);
  const run = await reply.json();
  results.push({ scenario: name, run });
  await writeFile(out + "/live-runs.json", JSON.stringify(results, null, 2));
  await page
    .getByRole("status")
    .filter({ hasText: "星屿正在整理" })
    .waitFor({ state: "hidden" });
  return run;
}
async function selectStar(title) {
  await page.getByRole("button", { name: "微型探索", exact: true }).click();
  await page
    .getByLabel("探索星星卡片")
    .getByRole("button", { name: new RegExp(title) })
    .click();
}
try {
  await page.goto(base);
  await page.getByText("全功能 Live", { exact: true }).waitFor();
  if (!resume) {
    await selectStar("画一张窗边的云");
    await shot("explore");
    await submit(
      "selected-star-auto",
      page.getByRole("button", { name: "开始探索", exact: true }),
    );
    await shot("auto-result");

    await selectStar("海洋微光");
    await page.getByRole("radio", { name: /想了解一点知识/ }).check();
    await page
      .getByLabel("今天想靠近哪份好奇？")
      .fill(
        "海洋动物的反照明为什么能帮助隐藏轮廓？请查公开科学资料，解释一个有直接原文支持的机制，不扩写没有依据的细节。",
      );
    await submit(
      "ocean-knowledge",
      page.getByRole("button", { name: "开始探索", exact: true }),
    );
    await shot("knowledge");
  }

  await page.getByRole("button", { name: "我的星屿", exact: true }).click();
  await page
    .getByRole("button", { name: "今天想找点灵感", exact: true })
    .click();
  await page
    .getByLabel("本次开放目标")
    .fill("从已有兴趣档案挑一个今天值得重新拾起的方向，不需要科学知识解释。");
  const inspiration = await submit(
    "archive-inspiration",
    page.getByRole("button", { name: "帮我找点灵感", exact: true }),
    "/api/agent/autonomous",
  );
  await shot("inspiration");
  if (inspiration.state.autonomous?.final?.star_ids?.length) {
    await page
      .getByRole("button", { name: "从这颗星星开始探索", exact: true })
      .first()
      .click();
    assert.equal(
      await page.getByLabel("选择一颗星星").inputValue(),
      inspiration.state.autonomous.final.star_ids[0],
    );
    await submit(
      "inspiration-to-exploration",
      page.getByRole("button", { name: "开始探索", exact: true }),
    );
  }

  await selectStar("听一首陌生风格");
  await page.getByRole("radio", { name: /想动手试试看/ }).check();
  await page
    .getByLabel("今天想靠近哪份好奇？")
    .fill(
      "不需要设备和材料，想做一个用自己声音轻哼、感受节奏的小体验，免费，五分钟以内。不需要外部事实。",
    );
  const music = await submit(
    "music-activity",
    page.getByRole("button", { name: "开始探索", exact: true }),
  );
  await shot("experience");
  if (music.state.proposals?.length) {
    const response = page.waitForResponse(
      (r) => r.url().includes("/decision") && r.request().method() === "POST",
    );
    await page
      .getByRole("button", { name: "接受这个体验", exact: true })
      .first()
      .click();
    const decision = await (await response).json();
    await page
      .getByRole("button", { name: "查看这次体验", exact: true })
      .first()
      .click();
    await page
      .getByRole("button", { name: "记录体验感受", exact: true })
      .first()
      .click();
    await page.getByLabel("这次的结果").selectOption("skipped");
    await page
      .getByLabel("没有执行的原因（可选）")
      .fill("公开合成联调：已确认候选，尚未实际体验。");
    const feedbackReply = page.waitForResponse(
      (r) =>
        r.url().includes("/reflections") && r.request().method() === "POST",
    );
    await page
      .getByRole("button", { name: "保存真实反馈", exact: true })
      .click();
    const feedback = await feedbackReply;
    assert.equal(feedback.status(), 201);
    results.push({
      scenario: "synthetic-confirm-feedback",
      quest_id: decision.quest_id,
      result: await feedback.json(),
    });
  }
  await page.getByRole("button", { name: "星星档案", exact: true }).click();
  await page
    .getByRole("button", { name: /听一首陌生风格/ })
    .first()
    .click();
  await page.getByRole("region", { name: "这颗星星的探索记录" }).waitFor();
  await shot("star-history");
  await page
    .getByRole("dialog")
    .getByRole("button", { name: "关闭弹窗", exact: true })
    .click();
  await page.getByRole("button", { name: "微型探索", exact: true }).click();
  await page.getByRole("button", { name: "探索新的好奇", exact: true }).click();
  await page.getByRole("radio", { name: /想发挥一点创意/ }).check();
  await page
    .getByLabel("今天想靠近哪份好奇？")
    .fill(
      "想象一座会随着影子移动的小镇，写一段100字以内的开场。纯虚构，不关联已有星星，不生成活动任务。",
    );
  await submit(
    "new-curiosity-fiction",
    page.getByRole("button", { name: "开始探索", exact: true }),
  );
  await shot("new-curiosity");
} finally {
  const finalHealth = await (
    await page.request.get(base + "/api/health")
  ).json();
  await writeFile(
    out + "/browser.json",
    JSON.stringify({ errors, results, health: finalHealth }, null, 2),
  );
  await browser.close();
}
