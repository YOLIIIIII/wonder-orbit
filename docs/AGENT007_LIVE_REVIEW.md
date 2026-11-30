# AGENT-007 · 真实验证与体验收尾

2026-11-29，Asia/Shanghai。**实际3请求、3328 Token；A取得真实工具决策/执行/观察回流，但没有最终建议；B未执行。没有取得包含最终方向的完整端到端成功。** 剩余额度不补用，不改条件重跑。

## 预检与执行边界

授权仅两个公开合成场景，总计≤6请求、每Run≤3请求/≤3只读执行、单步1调用、零重试；不适用于日常API或L/M/G/v1/v3。bailian/qwen3.8-flash，30秒、2048 tokens、enable_thinking=false、Temperature未显式设置，tool_choice=auto、parallel_tool_calls=false，未强制工具路径。

先保存 `.cache/agent007-live/freeze/manifest.json`、manifest.sha256及完整源码副本，再独立重算源码/快照/Prompt/Schema/案例/SDK/配置/源库哈希。完整源库初始内容另存initial-database.json，由preflight.json关联。独立账本未用，30项相关离线测试通过后才调用。[已审核公开证据](evidence/agent007-live.json)包含全部公开初始数据、冻结manifest、各轮上下文/响应白名单、attempt与真实事件。源快照保留本机忽略目录。

数据库`.cache/agent007-live/source.db`单独Alembic迁移；七颗公开合成Star，Quest/Reflection/Run初始0，明确偏好自然、1–30分钟、预算上限0，无精力/文字约束。工具连接PRAGMA query_only=ON，前后源库SHA-256相同。没有访问个人库。

入口复用v3 durable_create/snapshot、原配置校验、SDK版本/参数类型诊断设施，旧L/M脚本未改。每次调用前独占创建并fsync attempt，统一BudgetClient计数，SDK/外层零重试，trace关闭，临时环境try/finally恢复。已执行命令（仓库根目录；**窗口已closed，不可再次执行**）：

```powershell
$env:PYTHONPATH='backend;evals'
.venv/Scripts/python.exe evals/run_autonomous_live.py --prepare
.venv/Scripts/python.exe evals/run_autonomous_live.py --allow-live --authorization AGENT-007:2runs:6requests
```

## 实际路径

A目标：“我想看看海洋相关的兴趣档案，帮我找一个值得继续探索的方向。今天有10分钟，预算0元。”字段10分钟/0元。

| 次序 | Qwen实际工具/参数 | 程序实际行为 | Token入/出/总 | invoke与采证耗时 |
| --- | --- | --- | --- | --- |
| 1 | search_stars，query=海洋 | 实际检索，返回demo-ocean，10分钟/0元/collected | 950/25/975 | 3723ms |
| 2 | get_star_details，star_id=demo-ocean | 请求含上次结果；校验已见ID后读取真实Star | 1081/29/1110 | 846ms |
| 3 | browse_stars，limit=5 | 请求含前两次结果；请求数达3，拒绝执行工具，stop | 1216/27/1243 | 878ms |

三轮均object参数、有效1无效0、conditions=[]、finish_reason=tool_calls；普通用户可见文本均为空字符串，未保存隐藏推理。合计3247输入+81输出=3328 Token，Run6161ms。最终建议null，停止原因model_request_limit，工具实际执行2次；第三项不能计为已执行。

第二请求的ToolMessage关联第一响应真实ID `call_14827fedd40d4018b08ef687`，第三请求又包含第二响应ID `call_c6f1ed41e0e546b4a99fb821`。调用ID来自SDK；详情Star ID来自前次结果。公开证据保存完整关联上下文，这证明观察实际回流，不声称观察了隐藏决策原因。

B目标：“今天只有十分钟，不想花钱，还没有具体方向，帮我找点有意思的东西。”字段10分钟/0元。**not_run，0请求、0工具、usage未知、无建议。** 冻结运行器对任何safe_error均停整个窗口，因此A的预算停止也触发停跑；此策略比仅在SDK/协议/持久化/运行器失败时停跑更保守。A没有发生SDK/工具协议错误。窗口已关闭，不事后修改策略恢复B。

## 证据边界与问题

已证明真实模型工具选择→参数/权限校验→隔离库执行→正确ToolMessage回流→后续真实决策，以及第三次读取工具被硬预算挡住。没有第四请求、正式Quest或Star/偏好修改。

未证明最终方向、B无主题场景、真实最终引用校验、长期稳定性或全面知识正确性。Fake最终结果/来源校验和不同路径证据独立保留，不能替换本批。模型最后仍选择检索，没有收束。代码只在初始Prompt说明3次上限，没有逐轮提供剩余次数，这是可核对的限制，不足以断言唯一根因。未来可先离线设计预算提示/结束策略，再另获新授权；本轮未改Prompt/增加Live。

## 按钮与展示

原因是原button缺少primary类。现复用紫色主按钮、hover/focus-visible/disabled样式，“帮我找点灵感”＋指南针，运行时禁用并显示“正在寻找灵感…”。同步act保护及幂等键保持，浏览器延迟响应并重复提交只产生一次请求。分钟/预算并排可换行，表单边线隔开近期规则推荐；保留Mock/Live及只读说明。

| 对比 | 桌面 | 移动 |
| --- | --- | --- |
| 修复前（上一轮实际截图） | [1440](assets/demo-button-before-1440.png) | [390](assets/demo-button-before-390.png) |
| 本轮修复后 | [1440](assets/demo-entry-1440.png) | [390](assets/demo-entry-390.png) |
| 焦点 | [1440](assets/demo-button-focus-1440.png) | [390](assets/demo-button-focus-390.png) |
| loading/disabled | [1440](assets/demo-button-loading-1440.png) | [390](assets/demo-button-loading-390.png) |
| 真实A安全停止足迹 | [1440](assets/agent007-live-A-1440.png) | [390](assets/agent007-live-A-390.png) |

默认演示无需Key且Mock。可离线从已审阅JSON重建viewer库并导入Live审计；新增操作仍Mock，不重放真实请求。[启动/架构/三分钟讲解](INTERNSHIP_DEMO.md)、[实际测试与未执行项](VERIFICATION.md#agent007-live-20261129)、[提交建议](COMMIT_REVIEW.md)。

用户需要可发现的主操作和真实面试证据；Agent系统补齐统一计数、attempt预写、只读源库和上限路由。学到：硬停止能保护预算，却不能保证按时交付结果；UI改善不等于模型提升，观察回流也不等于端到端成功。
