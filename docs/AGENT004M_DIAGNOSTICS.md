# AGENT-004-M · 工具协议诊断离线交付

日期：2026-11-24（Asia/Shanghai）；来源 IDEA-005/006，任务 AGENT-004 / EVAL-001。真实Qwen请求 **0**。M3穿插M2仍未整体完成；任务状态只在 Backlog 维护。

## 结论与证据边界

**目前无法确定 L-01 根因。** 已只读核对 config、adapter、L采样器、L冻结快照、raw报告、attempt/result/plan账本与此前审核报告。已存 model_messages/model_payload/tool_schema/tool_options/actual_parameters/sdk_usage 是请求与计数，不是失败响应。未发现此前漏用的 tool_calls、invalid_tool_calls、参数正文或 finish_reason 响应证据；495输出Token不能恢复。不能判定Qwen、SDK、Prompt或Schema为根因。

锁定与实际安装一致：langchain-openai 1.7.0、langchain-core 1.6.9、openai 3.28.0、pydantic 2.14.0；未改依赖。当前安装 SDK 的 `langchain_openai/chat_models/base.py` 239–248 行逐条解析工具调用，解析异常进入 invalid_tool_calls；这只说明可观测接口，不证明L的异常原因。已使用其 `_convert_dict_to_message` 离线验证合法JSON、非法JSON和Schema不符三个层次。

## 最小生产改动

[model_adapter.py](../backend/app/model_adapter.py) 的 `last_tool_diagnostics` 仅保存在适配器实例内存，每次 request 清空；不增加日志、数据库或API响应内容。原有三项拒绝判断及 Pydantic 校验保持，诊断捕获异常仅标 unavailable，继续原判断。

[tool_diagnostics.py](../backend/app/tool_diagnostics.py) 采用显式白名单：

| 字段 | 含义/限制 |
| --- | --- |
| expected_tool_name | 预期工具名，仅已知工具名可明文 |
| conditions | sdk_invalid_tool_calls / no_valid_tool_call / multiple_tool_calls / tool_name_mismatch，可并存 |
| valid_tool_call_count / invalid_tool_call_count | SDK有效、无效调用数量；“有效”仅指SDK解析，不等于Schema合法 |
| calls[].group/name | 分组及安全名称；未知名字统一 `<redacted>`，避免模型把隐私放在名字里 |
| calls[].arguments_present/arguments_type | 是否存在 args 键及 object/array/string/integer/number/boolean/null/unknown |
| finish_reason | 仅 stop/length/tool_calls/function_call/content_filter；缺失或未知为null |
| sdk_usage | 实际非负整数 input/output/total_tokens；缺失为null，不估算 |
| sdk_versions | 四个SDK/校验库实际版本 |

对外 failure_type 仍为 invalid_tool_call；参数结构错误仍为 invalid_model_output。既不忽略多调用/错误名称，也不把普通文本JSON作为工具结果。未知工具名的原文无法从脱敏字段反推，这是默认生产隐私边界。

## 公开实验专用采证

[run_tool_diagnostic_m.py](../evals/run_tool_diagnostic_m.py) 是独立M入口；复用L固定案例/配置预检与v3 durable_create/snapshot，不修改旧采样器。必须同时提供新明确授权标记与 public-materials-only 标记，代码仅接受内置L-01公开上下文，没有任意输入或输出目录CLI参数。

允许保存：固定公开请求、生成参数白名单、工具Schema/选项、安全协议诊断，以及 `public_evidence`。其中仅筛选Schema已知字段的参数值；非法JSON只保留字符数及解析失败位置/行列，不保存其未审查正文或SDK错误原文。可保存SDK content为普通字符串时的用户可见输出；内容块全部舍弃，敏感标记字符串脱敏并限长。未知字段名/值丢弃。该策略有意损失未知字段及非法JSON正文，下一轮仍可能需要另行设计采证，不能保证定位所有供应商内部原因。

禁止复制完整SDK对象、additional_kwargs、响应头、Key、reasoning_content或隐藏推理块。合法DTO只记 structure_valid，不另存绕过筛选的完整DTO。采证失败会停止窗口，不以诊断失败放行候选。它不是生产日志开关。

## 模拟预期与实际

[24项M测试](../backend/tests/test_tool_diagnostics_m.py) 全为合成响应/本地SDK转换，**不是L-01真实响应的还原**；不调用Workflow、审批API或写入业务数据库。GuardSchema断言协议错误不能进入候选结构校验。

| 模拟情况 | 预期 | 实际 |
| --- | --- | --- |
| 1个正确名且参数合法 | 返回ProposalResult，conditions=[] | 通过 |
| 无工具但有普通文本 | invalid_tool_call / no_valid_tool_call | 一致，不解析文本兜底 |
| 多工具 | invalid_tool_call / multiple_tool_calls | 一致 |
| 名称错误 | invalid_tool_call / tool_name_mismatch | 一致，名称脱敏 |
| invalid_tool_calls非空 | invalid_tool_call / sdk_invalid_tool_calls | 一致 |
| 正确名、参数不符Schema | invalid_model_output，协议conditions=[] | 一致，实验保留Schema错误路径/类型 |
| 多条件 | 无效SDK调用+多调用+错名，或无效SDK调用+零有效调用 | 全部条件同时保留，拒绝 |
| 无usage/finish_reason | null，原合法/拒绝行为不变 | 一致 |
| 敏感字段 | 不进入持久化诊断/公开采证 | canary、未知名字、headers、reasoning_content、隐藏块均未保存 |

补充：诊断自身抛异常仍拒绝；实际安装SDK转换覆盖3例；独立单槽、失败停止、中断状态、存储失败、不可重启、配置错误、冻结缺失/源码变化/快照篡改/manifest篡改/SDK版本变化均有测试。测试库只使用conftest隔离SQLite，不访问个人库。

## 新窗口的精确条件（尚未执行）

唯一变量是诊断/证据采集能力。新独立窗口 M-01，最多1次、SDK与外层重试0、失败/中断/存储失败不补跑，与L三余槽无关。固定问题“海洋生物怎样产生光？发光有什么用途？”，材料、模拟Star、偏好完整复用 `contexts()[0]`；详见[离线计划](../.cache/agent004m/offline-plan.json)。

bailian / qwen3.8-flash；timeout=30秒、max_tokens=2048、use_responses_api=false、enable_thinking=false，tool_choice=generate_quest_proposal；Temperature/top_p/seed/penalties均不显式设置，服务端默认未知。不改Live Prompt、ProposalResult、知识/Quest策略。当前Fake调用产生的 messages、工具Schema、tool_options和构造参数与L-01已存请求逐项相同，见[输入一致性检查](../.cache/agent004m/evidence-check.json)。仅adapter_dto，不运行规则门控/Workflow/审批，不评价科学质量。

已创建[23文件调用前准备快照](../.cache/knowledge-diagnostic-m-freeze/manifest.json)及manifest SHA-256、完整源码副本、SDK版本，verify_freeze通过。它是2026-11-24的M准备基准，不伪装为旧L冻结。未来调用前还必须重新校验当前源码、快照与版本；改变文件应先说明并重新准备，不能临场绕过。

正式独立路径：`.cache/knowledge-diagnostic-m-budget`（排他创建整窗口及M-01.attempt.json，SDK invoke前预写）；`.cache/knowledge-diagnostic-m/raw.json`。本轮两目录均不存在，无槽消耗。默认命令仅打印计划；`--freeze`单独冻结，不能与采样合并；未来唯一授权字符串为 `AGENT-004-M:1`，还需 `--allow-live --public-materials-only`。**参数字符串不是用户授权，本轮禁止运行真实入口，待新的明确用户授权。** 不提供自动恢复/重置/补槽功能。

## 保护与学习

[112份L原始证据、冻结目录文件及旧审核报告](../.cache/agent004m/protected-before.json)前后逐字节SHA-256相同；G/v1/v3等22份历史证据检查通过。不重放、不重新要求旧源码与当前生产源码一致；旧L采样器和冻结快照保持。K基线仍为5978d72fb4143174f99e95b84d0b35d259d8db0c，原未提交L改动保留。

教学示例：

```python
# 协议层：SDK必须交回恰好一个正确名的、可解析的工具调用
if message.invalid_tool_calls or len(message.tool_calls) != 1:
    raise ModelFailure("invalid_tool_call")
if message.tool_calls[0]["name"] != expected:
    raise ModelFailure("invalid_tool_call")
# 参数层：例如 {"proposals": "不是列表"} 是JSON，却不符合模型
result = ProposalResult.model_validate(message.tool_calls[0]["args"])
# ValidationError 被适配器转换为 invalid_model_output
```

为什么用户需要：避免下一次花费真实额度仍只得到笼统失败。Agent系统解决什么：让模型→SDK解析→协议校验→参数校验的边界可观测，保留fail closed和用户审批边界。学到什么：Token计数/请求快照不能恢复缺失响应；SDK解析成功也不等于Schema/语义成功。这是Agent可靠性与评测证据改进，没有UI改动，也没有模型能力或知识质量提升的实证。

完整本轮命令、检查结果、初次失败原因与未验证范围见[VERIFICATION](VERIFICATION.md#agent-004-m-20261124)。本地离线诊断交付后停止；下一项仅建议在新授权后运行M-01。剩余P1为UX-003、INFRA-001/002、EVAL-001；无新增已证实P0。
