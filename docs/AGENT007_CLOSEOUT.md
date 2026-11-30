# AGENT-007 · 最小收束策略与待授权单场景

2026-11-29。本轮真实Qwen请求 **0**，真实Token用量无新增。首次Live仍为3请求/3328 Token：A搜索与详情读取、观察回流成功，第三次browse被预算拒绝，无最终建议；B未执行，旧窗口closed。原[报告](AGENT007_LIVE_REVIEW.md)、[公开实证](evidence/agent007-live.json)、冻结/账本/源库均不重写、不补跑。

## 最小策略

每次决策以新的首条SystemMessage明确程序控制信息：used_requests、remaining_requests_including_current、request_number、stage。只替换首条系统消息；原AI工具请求/ToolMessage及真实调用ID保持顺序，不能由用户或模型修改预算。输入与输出均不保存隐藏推理。

| 请求 | 已用/剩余（含本次） | 模型可用工具/选择 |
| --- | --- | --- |
| 1 | 0 / 3 | 原3只读工具＋finish_exploration/ask_clarification，auto，自主选择或提前结束 |
| 2 | 1 / 2 | 同上，观察上轮结果后自主选择或提前结束 |
| 3 | 2 / 1 | 仅submit_exploration_result，named-function，不能检索 |

终态工具为可校验的提交协议，不执行外部操作、不计只读工具次数、不赋予审批权限。direction+非空star_ids与insufficient_reason二选一：前者复用已有最终结果与Star存在性/已见依据/预算/状态校验；后者不带方向/ID，复用原question/clarification_required状态说明依据不足。没有自动填入建议。错误工具、纯文本、无/多/invalid调用、缺ID、非法结构/冲突字段、未见/失效依据仍拒绝。程序最大3请求、零重试，最后一轮异常也不再补请求；通常最多执行2次读取，原工具硬上限3保持。

```mermaid
flowchart TD
  START --> decide
  decide --> phase{程序计算剩余请求}
  phase -->|剩余3或2| autonomous[auto: 只读工具或提前终态]
  autonomous -->|读取| execute_tool
  execute_tool -->|原ToolMessage与真实ID| decide
  autonomous -->|提前结束| validate[来源与结构校验]
  phase -->|仅剩1| terminal[只暴露命名终态提交工具]
  terminal --> validate
  validate -->|方向且来源有效| END
  validate -->|依据不足| clarify[说明不足并结束]
  clarify --> END
  decide -->|已达硬上限| stop
  terminal -->|协议或结构错误| stop
  validate -->|无效依据| stop
  execute_tool -->|工具错误| stop
  stop --> END
```

## 契约核查与离线证据

已检查实际安装langchain-openai 1.7.0、langchain-core 1.6.9、openai 3.28.0、pydantic 2.14.0。ChatOpenAI.bind_tools将工具名称字符串转成`{"type":"function","function":{"name":"submit_exploration_result"}}`；本地SDK源码也将any转required，因此不能把any当兼容替代。

百炼官方Function Calling文档列有Qwen3.8-Flash，并说明非思考Qwen的required不能保证调用；文档提供named-function对象格式，同时提示思考模式与该格式不兼容。本实现继续enable_thinking=false，选择单一named终态工具，未改Temperature/模型/超时/Token/重试或切Responses API。[供应商原文](https://help.aliyun.com/zh/model-studio/qwen-function-calling)。这些文档与SDK检查不能保证当前业务空间的真实服务行为。

[当前SDK本地HTTP假传输证据](evidence/agent007-closeout-sdk.json)：生产PhaseDecisionClient→安装的LangChain/OpenAI SDK→httpx.MockTransport→合成响应→真实StateGraph与隔离SQLite。三轮请求体包含阶段/预算、第一二轮auto、第三轮只有1个终态工具和正确named-function对象；最终请求含sdk-1/sdk-2两份真实测试执行ToolMessage。响应字段/usage均为合成测试数据，不是Qwen新响应或真实Token用量。未持久化HTTP头/Key/原始SDK对象，无网络fallback。

## 新独立窗口（已准备，未授权/未执行）

复用 `evals/run_autonomous_live.py`，增加受限`--window final-v1`，固定选择原A完整目标：“我想看看海洋相关的兴趣档案，帮我找一个值得继续探索的方向。今天有10分钟，预算0元。”同七颗公开合成Star、明确偏好和约束；未改变原案例文件。首两轮不强制搜索/浏览路径，允许提前结束；最后必须提交有依据方向或不足说明。

独立路径`.cache/agent007-final-v1/`：source.db、freeze/manifest.json及SHA/完整21文件快照、initial-database.json、preflight.json已实际保存并重新计算通过。runtime冻结两阶段工具Schema/tool_choice、终态版本agent007-terminal-v1、预算日程、案例、配置/端点哈希/SDK依赖版本与源库哈希。源库7合成Star、偏好1、Quest/Reflection/Run均0。**budget目录、results.json均不存在，attempt0。** 不使用旧agent007-live账本。旧窗口CLI的prepare/live操作明确拒绝，历史文件原样保留。

本轮只执行过prepare和本地预检；它们没有构建或invoke真实模型客户端。未来准确命令（根目录；必须先获得新的明确授权，本轮不执行）：

```powershell
$env:PYTHONPATH='backend;evals'
.venv/Scripts/python.exe evals/run_autonomous_live.py --window final-v1 --allow-live --authorization AGENT-007-FINAL-v1:1run:3requests
```

未来授权精确范围：仅此公开A单场景，最多3次Qwen请求、每Run≤3只读工具、单步1调用、零重试、任何SDK/协议/工具/持久化/运行器错误停止、不补跑；最多2048 tokens/请求、30秒、固定qwen3.8-flash，前两轮auto，第三轮named终态。可能提前少于3次。入口自动重新校验冻结/配置/源库、独占创建账本，统一BudgetClient预写attempt/fsync后才SDK invoke，源库query_only=ON。无需修改.env，进程临时配置try/finally恢复。授权标记不是用户授权本身。

## 回归、提交判断与演示

本轮完整后端570 passed / 1 skipped / 1 warning；前端96项及lint/typecheck/build/format通过。新增覆盖两工具+终态、提前结束、最后不能检索、无依据、非法终态协议/结构/来源、观察进入最终上下文、硬预算、独立窗口和5类冻结篡改；完整Collect/Explore/审批/J/K回归未排除。隔离浏览器结果和实际命令见[本轮验证](VERIFICATION.md#agent007-closeout-20261129)。PG无独立环境跳过，不当通过；无新CI/真实最终结果。

可提交判断：**离线收束增量可以在用户授权后提交**，依据为自动检查、分组审阅、冻结和历史保护；不能将它提交/宣传成“Qwen最终闭环已成功验证”的里程碑。AGENT-007保持in_progress，仍等待新真实验证及人工验收。建议分组见[提交审阅](COMMIT_REVIEW.md)，不包含.env、数据库、缓存、密钥或原始SDK数据。本轮未暂存/commit/push。

三分钟讲解继续用[演示说明](INTERNSHIP_DEMO.md)：先展示旧真实A的搜索/详情/回流与预算停止，再说明新阶段策略及本地SDK证据，明确第三轮收束尚待真实验证。默认启动命令和Mock标记保持，不额外扩产品。

用户需要的是在有限演示成本内得到最终方向；Agent系统解决的是显式预算感知与终态工具权限收缩。学到：硬上限只保证停止，结束协议与模型输出质量仍要分别验证；离线SDK序列化通过不等于供应商真实成功。本轮没有UI新增或模型质量提升实证。
