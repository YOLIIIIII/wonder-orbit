# 实习展示版 · AGENT-007

2026-11-29。M1已交付，当前M3穿插M2，近期改为可运行Agent展示切片，M2/M3整体未完成。任务状态只看[Backlog](PRODUCT_BACKLOG.md#agent-007)。

## 2026-11-30最终真实验证

海洋A取得完整工具决策→执行→观察回流→最终方向证据：3请求、2只读执行、3296 Token。完整建议/参数/逐轮阶段与耗时见[正式审核](AGENT007_FINAL_LIVE_REVIEW.md)；人工体验仍待，知识关键词不是已核实事实。以下首轮/续轮失败描述均保留历史语境，不能覆盖本次结果。

## 运行

Windows PowerShell，Python 3.12、Node ≥22.13；已有依赖可直接运行。首次安装使用 `uv sync --frozen --python 3.12` 与 `cd frontend; npm ci`（在各自终端执行）。无需Key，不修改.env。

```powershell
# 终端1，仓库根目录：只迁移/填充专用合成演示库
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/demo.ps1
# 终端2，仓库根目录
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/demo.ps1 -Web
```

打开 http://127.0.0.1:5173 。脚本默认Mock，数据库固定为 `.cache/intern-demo/demo.db`，Alembic迁移现有结构，无新表。七颗公开合成Star包含自然/创作/音乐/生活、5–120分钟、0–80元、归档和未知估算。种子幂等且拒绝其他数据库；不会清空或连接个人库。若端口8000/5173占用，先停止占用服务再启动，不要把前端代理到个人服务。

首页「今天想找点灵感」→开放目标、明确分钟/预算→紫色「帮我找点灵感」→原有Agent足迹。空档案先引导收藏；API空档案支持澄清。自然语言约束没有单独做实体抽取，以表单明确数值为准；修改目标中的数字需同步修改字段。

![首页入口](assets/demo-entry-1440.png)
![实际执行足迹](assets/demo-trace-1440.png)

移动截图：[入口](assets/demo-entry-390.png)、[足迹](assets/demo-trace-390.png)。

## 当前收束策略（2026-11-30已有单场景真实证据）

每次模型请求明确已用/剩余次数、当前阶段。前两轮保留自主只读选择与提前结束，第三轮仅暴露submit_exploration_result命名终态工具，方向与真实Star依据/不足说明二选一，仍做参数/来源/约束校验。11-29的SDK本地HTTP假传输验证与11-30的真实单场景成功分别保留。旧失败审计不被覆盖，最新成功审计独立展示。[离线策略历史](AGENT007_CLOSEOUT.md) · [正式结果](AGENT007_FINAL_LIVE_REVIEW.md)。

## 实际图与权限

```mermaid
flowchart TD
  START --> decide
  decide -->|一个合法只读工具| execute_tool
  execute_tool -->|关联真实 tool_call_id 的 ToolMessage| decide
  execute_tool -->|错误| stop
  decide -->|前两轮提前结束 / 第三轮命名终态| finalize
  decide -->|ask_clarification| clarify
  decide -->|协议/参数/预算错误| stop
  finalize --> END
  clarify --> END
  stop --> END
```

生产实现为 `AutonomousExplorer.graph`，真实 StateGraph，独立于原 Workflow。模型返回工具名和参数决定执行分支，工具结果进入下一轮SDK上下文；后端没有预先固定Live路径。3次决策请求/3次只读执行/每步1个调用，零自动重试；当前前两轮auto；第三轮只绑定命名终态工具并接收方向或不足说明，若仍返回检索则拒绝，绝不执行第四请求，不额外申请“收尾请求”。终止/澄清工具是结构化决策，不计只读工具执行。重复同名同参、未知工具、非法参数、缺调用ID、多/无/invalid调用、未见/失效Star、模型失败都关闭执行。

开放工具只有browse_stars/search_stars/get_star_details，另两个终止协议工具finish_exploration/ask_clarification。搜索复用既有检索与只读Registry；浏览/详情统一投影必要字段（文本≤400字符，最多8颗）。详情仅允许本Run已观察ID。时间/预算/精力/归档由程序过滤；成本未知不当0。明确偏好的最短时间、上限及精力参与过滤；自由文字约束缺乏档案可验证信息时不放行依据，等待用户调整。原文/旧AI内容不能作为科学事实；最终只是可忽略的兴趣方向，没有知识卡、Quest或接受按钮，不会调用审批。正式写入仍走既有用户API与规则。

模型消息仅在内存，不保存SDK对象、隐藏推理或Key。Run只存公开结果、白名单参数、工具摘要/Star ID、节点和工具耗时、调用计数、实际SDK usage（缺失unknown）和停止原因。新Run请求幂等，终止后可在足迹刷新读取；没有续跑/checkpointer。

续轮Qwen A已实际search→detail→请求browse，前两项执行并观察回流，第三项预算拒绝，缺最终建议；B未执行。[审核](AGENT007_LIVE_REVIEW.md)。以下为首轮离线交付边界：MockDecision是明确的三步模拟：浏览→详情→兴趣方向。`live_client`准备了SDK自动工具选择与零重试配置，但本轮API拒绝Live自主请求，额度0；没有验证Qwen真实自主选择。Fake通过只证明图/执行器/契约可工作。[两种Fake路径证据](evidence/autonomous-paths.json)来自真实隔离SQLite与StateGraph测试，不是生产模型响应。

## 离线查看真实审计（无Key、无额外Live）

在根目录执行下列命令；若8000已有默认Mock服务，先停止该服务。脚本仅从已审核公开JSON迁移/填充viewer库，故不依赖忽略目录内的旧原始响应即可重建。

```powershell
$env:PYTHONPATH='backend'
.venv/Scripts/python.exe scripts/prepare_live_demo.py --final-evidence
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/demo.ps1 -LiveEvidence
# 另一终端
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/demo.ps1 -Web
```

进入Agent足迹选择最新成功的“真实场景A”，看Live标签、3请求/2执行、3296 Token、完整最终建议与submit_exploration_result；旧A失败仍单独保留。此处是已保存的真实证据回放，不是新Live运行；首页新请求仍Mock，B没有伪造Run。当前本机已启动这一viewer服务。

![真实A足迹](assets/agent007-live-A-1440.png)

## 三分钟最终展示流程（2026-11-30）

1. 0:00–0:25：介绍“念头不是待办”，展示公开合成Star与10分钟/0元约束。
2. 0:25–0:55：首页紫色“帮我找点灵感”展示入口及Mock说明；若现场点击，明确那是模拟演示，不是本次Live重跑。
3. 0:55–1:45：打开最新成功Live足迹，展示海洋目标→search(海洋)→demo-ocean→details；展开两份真实结果与Star ID，说明后续模型确实收到观察。
4. 1:45–2:25：读完整最终方向，指出第三次仅命名终态工具、3请求/2读取、3296真实Token、来源/预算程序校验。对比旧A第三轮仍想browse被拒绝，但不据两次单样本宣称稳定提升。
5. 2:25–3:00：解释确定性Workflow与自主选工具的区别、只读权限/审批/硬预算；指出科学关键词仍待核实、B未验证、人工体验未验收。提到本机回放不新增Live请求，停止不现场补跑。

![最新真实最终方向](assets/agent007-final-v1-A-1440.png)

移动截图：[最新足迹390px](assets/agent007-final-v1-A-390.png)。

## 首轮历史演示提纲（保留当时边界）

1. 0:00–0:25：兴趣念头可以先保存、搁置，需要时再靠近。展示不同估算/预算/归档Star，说明这是公开合成档案。
2. 0:25–1:10：首页输入“今天只有十分钟，不想花钱，帮我找点有意思的东西”，字段10分钟/0元。运行并展示Mock标签与最终方向；没有强迫生成任务。
3. 1:10–1:55：展开browse_stars真实结果和详情Star ID，按决策→工具→观察→下一次决策讲解；指出超时/收费/归档/未知估算未进入结果，Token unknown不估算。
4. 1:55–2:35：在Live审计库打开真实A，讲解search→detail及ToolMessage回流，第三次browse被程序挡住，没有最终建议，B未执行；这比宣称“全面成功”更能说明证据意识。首轮Fake对照仍可查看：解释确定性Workflow固定Collect/Explore路径；自主图由模型工具调用决定路径。打开Fake路径证据，一条browse、一条search，不同模型请求确实执行不同工具。强调Fake不是Qwen实证。
5. 2:35–3:00：补充当前每轮预算与最终阶段仅终态工具策略，展示本地SDK请求证据，明确新策略未真实调用；随后说明程序预算、只读白名单、消息关联、来源保护、审批与局限；M单次结构成功但语义仍有问题，体现证据边界意识。

## 历史首轮授权建议（续轮已授权并关闭，不能再执行）

只用此七颗公开合成Star的新隔离库，无个人数据。两个新Run：A“今天十分钟、零预算找点灵感”（预期browse→detail→finish）；B“十分钟、零预算，海洋方向”（预期search→detail→finish）。路径是预期而非强制断言；真实选择不同也如实记录。每Run最多3次SDK请求、每步1个工具、最多3次只读执行，总计最多6次Qwen请求；可能因澄清/错误提前少于6，零重试，任何未知尝试计入预算，不补跑。qwen3.8-flash，30秒/2048 tokens/请求，enable_thinking=false、Temperature未显式设置，tool_choice=auto、parallel_tool_calls=false。若需此SDK选项适配，先离线验证并报告，不能临时用Live探针。

授权应明确“AGENT-007独立两Run、合计最多6请求、零重试、失败不补跑、仅公开合成库”。执行前另交付冻结输入/Prompt/Schema/参数、独立不可重用账本和准确命令供审阅；本轮没有构建/执行额外Live运行器，也不复用M或历史余槽。证据范围：公开输入/受控参数、实际调用与ToolMessage关联校验结果、工具结果/ID、usage/finish_reason及安全协议诊断、图路径/停止原因；不保存隐藏推理/Key，不评价统计准确率，不做正式审批写入。

## 价值与学习

用户需要：能向招聘方实际运行并解释一个可控Agent闭环。Agent系统解决：选择工具与执行观察解耦、程序预算和真实执行审计；这是执行架构与可靠性改进。首页表单和足迹呈现属于UI工程，不是模型能力提升。学到：引用/Schema通过不等于语义正确；缺成本估算不能视为免费；Fake能证明动态路由却不能证明Qwen真实决策质量。完整本轮结果与限制见[验证](VERIFICATION.md#internship-demo-20261129)，M内容见[完整实际输出](AGENT004M_LIVE_RESULT.md)。
