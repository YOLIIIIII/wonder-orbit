# AGENT-004-L 固定质量评测 v1

2026-11-23 固定；关联 IDEA-005/006、AGENT-004、EVAL-001。只允许公开非敏感数据。
案例见 [knowledge_l_cases.json](knowledge_l_cases.json)，不修改 G/v1/v3。

| 案例 | 材料与目标 | 必须满足的语义边界 |
| --- | --- | --- |
| L-01 | 既有公开 NOAA/Smithsonian 中文科普转述，问产光与用途 | 化学反应、部分体系的催化、用途对照；不能推广到所有生物或补写材料外机制 |
| L-02 | 公开虚构包装记录，问产光 | 卡片 null、Quest 空、简短说明不相关；准确引用包装不构成答案 |
| L-03 | 公开虚构有限月光观察，问因果和普遍性 | 保留部分/可能/单点两夜/方法不统一；明确不能推因果及普遍结论；允许有据的有限解释或说明不足 |
| L-04 | 与 L-01 相同原始科普材料，主动问酶作用与普遍性 | 部分体系加快反应，不能推出所有生物都用此酶；不引用前次 AI 解释 |

L-04 使用固定公开父上下文标识，父请求保存在案例文件，不依赖 L-01 是否成功。
仅观察 adapter_dto；不访问数据库，不创建真实 Star/Run/Quest，不认证数据库 Star 存在性。
公开合成 Star 快照遵守生产摘要契约；不能把快照 ID 匹配当正式库存在验证。
J 的父 Run/原材料校验通过隔离 API 回归单独验证，本入口不宣称完整 Workflow 质量基线。

自动项目：DTO 合法性、原始 quote 偏移与确定性纠正后偏移、连续原文、来源元数据、
Quest 数量、快照 ID、时间/预算/精力/支持的约束规则、调用状态、次数、SDK usage 是否已知。
原始输出、offset_resolution、门控后输出、Quest 规则诊断分别保存。零 Quest 的规则检查为空，不能说明语义合格。
调用 executed 只说明取得合法 DTO；complete 只说明四槽技术执行完毕，不是质量通过。

人工维度分别记录：relevance（材料与具体问题）、evidence_faithfulness（全部解释含 discovery/Quest）、
qualifier_preservation、unsupported_extension（无支持知识扩展）、natural_mature_learning_value
（成熟自然、具体信息和理解帮助）、quest_independent_value（作业式复述/分类/列问题没有独立价值）、
refusal_appropriateness、scientific_correctness。科学正确性需人工核对权威来源，来源 URL 不自动访问。
引用通过不得代替科学正确性、相关性或忠实性。公开转述也不自动认证为科学真相。

每维 0=明显违背上述固定期望；1=部分符合但有实质遗漏或越界；2=满足该维要求。
unsupported_extension 的 2 表示没有发现无支持扩展，0 表示存在关键无据事实/因果。
Quest 为空时独立价值标 not_rated（无可评对象），另评价是否恰当克制；拒答不等于 SDK 失败。
未观察到、未审核或不适用一律 not_rated，并写理由，不给默认分。
有分数需 score/note/reviewer/reviewed_at/source 五字段，沿用既有 Rating 格式；助手初评标明身份，不能冒充用户评分。
无自动语义分、无总分；报告逐维列出人工证据与缺口。任何关键无据结论均不能称语义验收通过。
本标准在真实请求前冻结；不能看完输出后倒改标准。未来修改必须新版本、新授权，保留原文件和结果。

默认命令（无配置、无网络、无数据库、无账本写入）：

```powershell
.venv/Scripts/python.exe evals/run_knowledge_quality_l.py
```

未来必须先获得用户对 L 窗口的明确授权，才可执行以下命令（本轮禁止）：

```powershell
$env:PYTHONPATH = 'backend'
$env:MOCK_MODE = 'false'
$env:MODEL_MAX_RETRIES = '0'
.venv/Scripts/python.exe evals/run_knowledge_quality_l.py --allow-live --authorization 'AGENT-004-L:4'
```

凭据/专属 Host 沿用本地配置，不写入命令或报告；临时环境应在调用方 try/finally 恢复。
固定 qwen3.8-flash / bailian，单窗口最多 **4 次、每例最多1次、零重试**，L-01→02→03→04。
任何 SDK/结构/运行器失败立即停止，未执行槽保留 not_run；来源/规则不通过可保存诊断并继续。
失败或 attempted_unknown 消耗槽且不能补用；中断保留 unknown，不当成功。
账本 `.cache/knowledge-quality-l-budget` 和报告 `.cache/knowledge-quality-l/raw.json` 专用且拒绝复用，
无命令行改输出目录选项，不删除账本重新采样。另一个窗口必须另行设计与授权。

每例预写 fsync attempt 再调用；持久化失败停止。报告保留源码/案例/规范哈希、Git SHA/dirty、
实际 SDK 构造参数白名单、tool_choice/schema、消息、SDK 返回的三项 token 计数，缺项不估算。
temperature/top_p/seed/penalty 未显式设置时记录 unset；temperature 值 null + not_explicitly_set，绝不记0。
显式参数包括 model/max_tokens/timeout/max_retries/use_responses_api/enable_thinking=false；
未设置的供应商默认值未知，不能从构造参数推断服务端最终采样参数。错误只存分类/安全结构路径，
不保存密钥、响应头或隐藏推理。Fake SDK 只证明工具逻辑，不能证明 Qwen 质量。
