import { describe, expect, it } from "vitest";
import { clarificationQuestions } from "./App";
import type { Run } from "./types";

// User supplied real outcome fields; no fabricated full Qwen response or live replay.
const outcome = {
  next_action: "clarify",
  stop_reason: "clarification_required",
  question: "海洋里你更想了解什么？",
  safe_error: null,
};
describe("真实Autonomous澄清结构兼容", () => {
  it("读取新question并兼容去重旧questions", () => {
    const run = {
      status: "succeeded",
      state: { autonomous: outcome, questions: [] },
    } as unknown as Run;
    expect(clarificationQuestions(run)).toEqual([outcome.question]);
    run.state.questions = [outcome.question];
    expect(clarificationQuestions(run)).toEqual([outcome.question]);
  });
});
