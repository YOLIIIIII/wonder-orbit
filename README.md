# WonderOrbit · 星屿
**A Personal Curiosity Agent · 个人好奇心档案馆与微型体验 Agent**

## 当前统一探索（2026-12-03）

首页灵感直接进入微型探索，三种方式统一选星/灵感/新好奇，点击开始才消耗额度。最新普通Live为[127.0.0.1:5173](http://127.0.0.1:5173)，根目录两个终端分别执行`.venv/Scripts/python.exe scripts/explore_demo.py --mode live`及同命令追加`--web`；Mock改为`--mode mock`（5193）。独立合成库，不改.env。依赖、素材、真实输出、截图与剩余阻断见[最新交付](docs/CORE_EXPLORATION_DELIVERY.md)。本轮10请求28564Token，聆听/审批/合成反馈/偏好成功，新知识终态失败；最终新契约仅离线验过，**未标记v0.1.0-rc.1**。

## Live + RAG 阶段性基线（2026-12-01）

用户已完成人工体验，认可 AGENT-008、AGENT-009 与产品体验修复作为阶段性开发基线。[交付源码 CI](https://github.com/YOLIIIIII/wonder-orbit/actions/runs/46671354036) 已通过后端、前端与独立 PostgreSQL 检查。这是本地单用户版本的阶段性交付，仍有未验收与未实现能力，不代表全部产品功能最终完成。

- **全功能真实 Qwen**：Collect 整理、Explore 知识/微型体验、自主探索及主动接续共用百炼配置。CRUD、审批、反馈与偏好规则不调用模型；正式 Star/Quest 仍由用户确认 API 授权写入。
- **LangGraph 自主工具决策**：模型在白名单中选择浏览/搜索兴趣、读取 Star 详情、搜索公开资料或读取来源；真实工具结果以 ToolMessage 回流，再决定下一步。程序控制参数、权限、预算与停止条件，不给模型任意 SQL、命令或写入权限。
- **Tavily 联网检索与 Agentic RAG**：用户可直接提出知识问题，无须先粘贴材料。Agent 按需搜索并读取真实来源，再生成知识结果；用户材料路径继续保留。现已增加可选本地E5 Embedding与混合检索，安装/降级边界见本页后文。
- **来源、预算与足迹**：引文只接受实际已读来源；服务器按片段 ID 取原文并校验精确定位，拒绝未知/未读来源。原文默认折叠、按来源归组；兴趣关联只引用实际存在的 Star。足迹保存执行事件、结果、SDK 实际 usage 和脱敏错误，不保存密钥或隐藏推理。引用匹配不等于事实已经核实。

首页保留欢迎区、星球、三个原入口、统计与最近星星。“今天想找点灵感”按需展开现有探索组件；既可自由提问，也可从 Star 详情预填目标，再由用户明确提交。详细设置与技术信息默认折叠。

## 当前准确启动命令

已有本地 Python/Node 依赖和百炼/Tavily 配置时，先停止占用 8000/5173 的旧服务，在**两个 PowerShell 窗口**分别执行：

```powershell
# 窗口一：真实 Qwen + Tavily，后端 127.0.0.1:8000
Set-Location D:\Projects\wonder-orbit
powershell -NoProfile -File .\scripts\demo.ps1 -Live -Search
```

```powershell
# 窗口二：前端 127.0.0.1:5173
Set-Location D:\Projects\wonder-orbit
powershell -NoProfile -File .\scripts\demo.ps1 -Web
```

打开 [本机首页](http://127.0.0.1:5173)，确认“全功能 Live”；首页灵感进入微型探索，不自动请求模型。脚本读取现有本地 `.env` 或环境变量中的 `MODEL_PROVIDER=bailian`、`MODEL_API_BASE_URL`、`MODEL_API_KEY`、`MODEL_NAME`、`TAVILY_API_KEY`，不修改 `.env` 或打印凭据。缺少模型配置时启动失败，不回退 Mock。首次安装用 `uv sync --frozen`，并在 `frontend` 执行 `npm ci`；所需字段见 [.env.example](.env.example)，真实 Key 只填在本机。

Live 启动器每次创建并迁移新的 `.cache/live-demo/session-<ID>.db`，填充公开合成兴趣，仅监听本机、单 worker，不访问个人数据库。它是隔离体验入口；需要保留的会话库请留在本机，不能提交到 Git。

## Live、Mock 与历史证据

| 模式 | 后端命令 | 新生成行为 |
| --- | --- | --- |
| 全功能 Live + RAG | `powershell -NoProfile -File scripts/demo.ps1 -Live -Search` | 真实 Qwen，显式启用 Tavily，可能产生费用 |
| Live，无联网搜索 | `powershell -NoProfile -File scripts/demo.ps1 -Live` | 真实 Qwen，不能假装联网获取知识 |
| Mock | `powershell -NoProfile -File scripts/demo.ps1` | 本地规则/模拟决策，不代表真实模型效果，无需 Key |
| 历史证据 | `powershell -NoProfile -File scripts/demo.ps1 -LiveEvidence` | 查看已离线导入的真实历史 Run；新请求仍为 Mock，不重放真实请求 |

历史模式需要先按 [展示说明](docs/INTERNSHIP_DEMO.md) 离线导入公开证据。前端命令均为 `scripts/demo.ps1 -Web`。历史实验运行器的旧额度和授权窗口不能复用；本次交付没有新增 Qwen/Tavily 请求。

每自主 Run 最多5次模型请求、两次搜索，SDK零自动重试；调用前扣次，失败/未知不退，重复幂等请求不重新执行。新知识任务剩余不足完成检索、阅读、生成所需的3请求时提前停止。`LIVE_SESSION_RUNS`/`LIVE_SESSION_REQUESTS` 默认20 Run/60请求，属于当前产品进程，重启重置；搜索按合成会话独立计量，启动器限制10请求/20Credits。普通产品 Live 不读取历史开发 Qwen 账本。

`-Development` 仅用于另有调用授权的开发联调，并增加独立持久60请求门控；当前脚本对应 `.cache/quickfix-20261201/`，不会随重启恢复。历史批次与失败证据留存，不删除账本补用授权。它不是日常使用必需参数。

## 验证与仍未完成的工作

[验证记录](docs/VERIFICATION.md#live-rag-release-20261201) 区分本轮离线检查、历史真实证据与远程 CI；[AGENT-009 公开记录](docs/evidence/agent009-live-product.json)、[修复批次全部成功/失败 Run](docs/evidence/quickfix-20261201.json) 保留真实请求和失败。 [当前首页桌面](docs/assets/quickfix-home-connected-1440.png) · [手机](docs/assets/quickfix-home-connected-390.png)。

- 修复后的全部新联网场景尚未完成完整验收；已有真实缓存原文生成的成功复验，不能冒充全部新检索链路成功。
- 长期知识质量、稳定性与事实准确性仍需持续评估，来源门控不能取代语义判断。
- 本地Embedding/混合检索已实现并有真实检索证据，整体RETR-001仍待最终验收。
- 独立 PostgreSQL CI 只验证当前测试覆盖的数据库行为；完整 PostgreSQL/Compose 环境验收仍未完成。
- 单用户本机 MVP，没有登录、多用户隔离或公网部署防护。本次没有部署公网。

以下保留旧阶段记录，旧“仅自主Live/3次/尚无联网”等描述是当时快照，不能作为当前能力或启动说明。

## 历史阶段快照

2026-12-01 当前研发重点：**可实际使用的本地 Live Agent**。首页直接输入任意自然语言目标，模型自主选择既有只读工具，结果就地展示，并可查看本次真实工具参数、结果、请求数、Token 与耗时。保留紫色体系和旧工作流；INFRA-001/002 完整验收暂缓，SQLite 继续用于本地开发。

在两个新的 PowerShell 窗口分别运行（停止已有 8000/5173 服务后）：

```powershell
Set-Location D:\Projects\wonder-orbit
powershell -NoProfile -File .\scripts\demo.ps1 -Live
```

```powershell
Set-Location D:\Projects\wonder-orbit
powershell -NoProfile -File .\scripts\demo.ps1 -Web
```

打开 [本地首页](http://127.0.0.1:5173)，确认探索区显示“实时 Live · Qwen”，输入目标，按需修改时间/预算，点击“帮我找点灵感”。结果直接显示在当前区域，“查看本次执行过程”打开足迹。不解析目标中的数字为硬约束：修改目标中的时间/费用时也请同步数值字段。无相关档案时会说明不足或请求澄清，目前没有联网科学知识检索。

`-Live` 读取现有本地百炼 `MODEL_PROVIDER=bailian`、`MODEL_API_BASE_URL`（HTTPS）、`MODEL_API_KEY`、`MODEL_NAME` 配置，不修改 `.env` 或输出凭据；缺失即启动失败。每次生成新的 `.cache/live-demo/session-<随机ID>.db`，迁移并填充公开合成兴趣，不连接个人库。仅监听 127.0.0.1、单进程；只有自主探索开启 Live，Collect/Explore 保持 Mock，正式写入仍需审批。

**主动启用后可能产生模型费用。** 每次启动最多3个新 Live Run、合计9次请求，每 Run 最多3请求，SDK零重试、末轮收束、单步单工具。调用前扣次，失败/超时/未知请求不退还；相同幂等键不重启同一Run，并发不能突破额度。额度用完停止真实调用，页面提示。计数仅在当前服务进程有效，重启重置，不能作为跨重启费用保护；新启动使用新合成库，旧库留在缓存供本机审计。Token 未返回时显示未知，不估算费用金额。

省略 `-Live` 是默认 Mock；`-LiveEvidence` 仍仅查看保存的历史真实证据，新请求为 Mock，与实时 Live 互斥。本轮开发真实 Qwen 请求 **0**，Fake SDK/隔离浏览器通过不代表本轮真实模型效果已验证。[本轮测试与边界](docs/VERIFICATION.md#live-product-20261201) · [下一轮联网最小方案](docs/PROJECT_GUIDE.md#external-knowledge-next)。

以下带日期的展示/实验段落是历史记录，其“Live关闭/待授权”不代表上述新入口仍关闭。


2026-11-30实习展示版已获用户人工验收并正常交付origin/main。[实现提交](https://github.com/YOLIIIIII/wonder-orbit/commit/014ec9fc8bedb405d64b5cdb273f52163f776bca) · [CI通过（含独立PostgreSQL）](https://github.com/YOLIIIIII/wonder-orbit/actions/runs/46401403139)。这是本地可演示MVP交付，不是公网部署；单场景真实证据和所有限制继续保留。

**实习展示版：**[招聘方快速启动、模式区别、截图与可用简历表述](docs/INTERNSHIP_RELEASE.md)。公开合成库默认Mock，无需.env或Key；保存的Live足迹可离线查看，不会重放模型请求。用户已完成人工体验，本轮仅正式交付，不增加模型请求或公网部署。当前提交/CI实证见[交付记录](docs/VERIFICATION.md#internship-release-20261130)。

2026-11-30最新真实证据：已冻结final-v1海洋A实际3请求/3296 Token，Qwen选择search→detail，工具结果回流，第三次命名终态提交有档案依据的探索方向。结构/来源ID/时间预算检查通过，无正式Quest或档案修改；仅单场景，科学关键词未独立核实，人工体验待验收。[完整实际建议与审核](docs/AGENT007_FINAL_LIVE_REVIEW.md) · [公开执行证据](docs/evidence/agent007-final-v1.json)。旧A3请求3328Token无最终、B未执行的历史保持。默认新增请求仍Mock，查看真实足迹不增加模型调用。

2026-11-29最终收束：每轮明确剩余预算；前两次自主工具决策或提前结束，第三次只绑定命名终态工具，提交已有依据方向或说明不足。当前SDK本地HTTP假传输和真实图验证通过；本轮Qwen请求0，新策略尚无真实成功证据。旧A仍为3请求/3328 Token、无最终建议，B未执行。[收束策略/兼容性/新单场景待授权命令](docs/AGENT007_CLOSEOUT.md)。

实习展示入口：把“有空但不知道做什么”变成从真实兴趣档案找到一个可忽略的探索方向。新增独立、有预算的LangGraph只读自主子图；默认Mock，无需Key。两终端在仓库根目录运行 `powershell -File scripts/demo.ps1` 和 `powershell -File scripts/demo.ps1 -Web`，访问 http://127.0.0.1:5173 。固定使用专用合成演示库，不碰个人档案。首次依赖安装、截图、2–3分钟讲解与Live验证计划见[展示说明](docs/INTERNSHIP_DEMO.md)。

续轮真实结果：A实际search→detail，两次工具结果回流；第三请求仍选择browse，被预算挡住，没有最终建议。B未执行，实际3请求/3328 Token，不能称端到端自主探索成功。[审核报告](docs/AGENT007_LIVE_REVIEW.md)与[公开证据](docs/evidence/agent007-live.json)。日常自主Live API仍关闭，可离线查看真实足迹；新增操作仍Mock。

![自主探索实际足迹](docs/assets/demo-trace-1440.png)

```mermaid
flowchart LR
  UI[React / TypeScript / Vite] --> API[FastAPI / Pydantic]
  API --> W[确定性 Collect / Explore Workflow]
  API --> A[独立自主 StateGraph]
  A --> D[模型工具决策 / 程序阶段与剩余预算]
  D --> T[只读白名单执行器]
  T --> O[ToolMessage 观察]
  O --> D
  D --> F[方向 / 澄清 / 安全停止]
  T --> DB[(SQLAlchemy / Alembic)]
  W --> U[用户审批及约束校验]
  U --> DB
```

确定性Workflow由后端固定检索/生成/校验顺序；自主Agent由模型返回工具名/参数决定实际路径，下一次决策接收真实执行结果。每Run最多3次决策/3次只读执行、单步1调用、零重试；只输出基于已见Star的兴趣方向，不给模型正式写入权限。浏览不要求编造关键词。时间/预算/来源ID由程序校验，成本未知不视为0，不把档案当科学资料。

历史离线快照（2026-11-29首轮；续轮真实结果见上方）：[本轮自动化与浏览器证据](docs/VERIFICATION.md#internship-demo-20261129)验证Fake SDK驱动真实图和不同执行路径；Mock是模拟决策，真实Qwen自主决策尚未验证，API本轮关闭自主Live。单次[M-01](docs/AGENT004M_LIVE_RESULT.md)仅知识DTO协议/结构成功，存在语义审阅问题，不是自主Agent证据。既有CI证据见下文；本轮没有提交推送或触发新CI，不以CI配置证明通过。

星屿不是 To-do List，而是一个帮助人们收藏生活中的念头，在需要时重新发现它们，并逐渐展开一点点探索的 AI 伙伴。

兴趣、灵感、尚未实现的愿望、“以后想做”的念头，或暂时没有精力开始的方向，都可以先留在这里。念头不等于任务，允许搁置，也允许重新拾起。有方向时自主选择星星，没有方向时再请求引导；AI 帮你寻找有实际价值的下一小步，建议是否接受、是否继续，始终由你决定。

当前是个人、单用户、本地运行的 MVP。已实现 Star 档案、Quest 候选与确认、Reflection 反馈、显式审批和首页透明规则建议；单一 Qwen 服务的既定真实 collect→explore→模拟审批闭环已有验证证据，见 [验证记录](docs/VERIFICATION.md#agent-001-live-recheck-20261101)。这不代表已有正式固定集真实质量基线。

同一颗 Star 的直接关联探索/反馈历史已有最小切片；复杂渐进引导、长期个性化与融入小绿藻的正式 mascot 仍是候选愿景，见 [IDEA-016](docs/IDEA_LOG.md#idea-016) 和 [UI-002](docs/PRODUCT_BACKLOG.md#ui-002)。用户的星星是体验重心，小星球是陪伴者；本轮保留现有插画和占位形象，没有实现长期陪伴 Agent。

## 已实现的闭环

- Star 创建/查询/编辑/删除、类别和状态筛选、关键词搜索。所有星星查看入口默认显示只读详情，分开呈现原始文字与整理描述；点击“编辑星星”才进入表单。取消不保存，成功后展示服务端确认的最新详情，失败可继续编辑；删除仅在编辑中提供，状态仍可改为归档。
- 每次自然语言整理生成一张可编辑草稿；用户确认后写入 Star。来源区分手动、粘贴和参考链接；不抓取网页。
- 中文二元词组 / 英文词检索，返回真实 ID、原文片段、命中词和分数。关联页只展示实际共同标签或类别。
- 真实 LangGraph StateGraph：收集和探索走不同分支，调用八个经过 Pydantic 校验的受控工具。
- 根据真实星星和明确偏好生成 1–3 个候选。时间、预算、精力、引用 ID 在生成后和批准时再次验证；归档星星不参与推荐。
- 候选和草稿持久化于 AgentRun；候选属于 proposed 阶段，正式 Quest 只在确认后创建，初始状态 accepted。结果为 completed / skipped。
- 用户可修改/接受/放下候选，修改已接受体验，记录完成或未执行的真实反馈。被体验引用的星星只能归档，防止丢失依据。
- 偏好支持类别、时间、预算、精力和约束。明确偏好可编辑/删除；反馈中的明确“喜欢”形成可查看、确认或删除的候选摘要，确认后才加入明确偏好。
- 运行详情展示实际节点、工具状态、耗时、错误及结果。逐节点保存状态，生成失败可以重试；待确认结果重启后仍可从运行页打开。
- Mock 端到端，无 API Key 自动使用 Mock，并明确标注。真实服务通过 langchain-openai 的工具调用接口返回严格结构。
- 陪伴式首页 MVP：轻问候下始终提供“我有一个新念头”（现有收集/草稿确认）、“我想看看以前的星星”（现有档案）与“今天想找点灵感”（按需展开），每个邀请入口都有简短说明。零正式 Star 时建议记下念头；有未归档 Star 时按保存时间选择最近一颗，点击仅打开只读详情；仅归档时可继续收集或去档案，由用户编辑状态后才恢复；未连接不误报空档案。建议可以忽略，不强制问答、不自动生成探索或保存。这里是从功能入口向陪伴式首页靠拢，仍不代表完整引导式 Agent。草稿待确认/已放下/已保存的原有逻辑保持不变。
- 各页顶栏刷新旁的“使用指南”打开四步说明弹窗，正文不再放置指南。可用关闭按钮、Escape 或点击遮罩关闭，键盘焦点保留在弹窗内，关闭后回到帮助入口；不自动打开，也不新增永久引导状态。
- 收集/探索的新结果渲染且处理中状态结束后，一次性定位到本轮草稿、候选或澄清；尊重减少动画偏好，切页或打开弹窗时不抢焦点。保存后“查看这颗星星”按真实 ID 读取并打开只读详情、清除会隐藏目标的搜索/筛选；首页/档案卡片、轨道和探索引用也默认阅读。未知时间/预算/精力显示“尚未记录”，明确 0 元仍为零；参考链接仅 http/https 可点击。接受候选后“查看这次体验”仍按 quest_id 定位手记卡片，不自动填写反馈。
- 失败提示关联真实 run_id，可查看足迹详情；仅无决定的 failed 生成提供安全重试，返回新运行、保留原失败，不自动审批。running 不猜测超时或绕过后端保护；刷新后可从足迹重新读取并打开真实待确认结果，只有澄清时显示“查看澄清提示”。
- React 页面：首页、收集、档案、关联、探索、体验手记、Agent 足迹、偏好。原创 SVG 星球和可替换 CSS 陪伴形象，紫色/暖黄/奶油白布局。

Mock 使用固定主题词和免费的文字记录模板，不具备大模型语义理解能力；完整闭环仍使用真实数据库和真实 LangGraph。

## 快速启动：当前 Windows 工作目录

本次已在项目的忽略目录中安装 Python 3.12、uv、Node 22 和依赖。系统原有 Node 16 不兼容当前前端。下面脚本优先使用项目内工具。

终端一，在仓库根目录：

```powershell
cd D:\Projects\wonder-orbit
.\scripts\dev.ps1 -Sqlite
```

终端二，在仓库根目录：

```powershell
.\scripts\web.ps1
```

打开 [应用](http://127.0.0.1:5173) 和 [后端 API 文档](http://127.0.0.1:8000/docs)。首次档案为空，不自动放入演示数据。SQLite 数据保存于被忽略的 wonder.db；所有表通过 Alembic 初始化。若 PowerShell 执行策略限制脚本，可仅为此次启动使用 `powershell -ExecutionPolicy Bypass -File .\scripts\dev.ps1 -Sqlite`，前端同理。

## 标准开发环境：PostgreSQL

需要 uv、Python 3.12、Node 22.13+ 和 Docker Compose。

```powershell
# 仅首次创建 .env；已有配置时不要覆盖
if (-not (Test-Path -LiteralPath '.env')) { Copy-Item .env.example .env }
uv sync --frozen --python 3.12
docker compose up -d db
$env:PYTHONPATH='backend'
uv run alembic upgrade head
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

另一终端：

```powershell
cd frontend
npm ci
npm run dev
```

Linux/macOS 将 `$env:PYTHONPATH='backend'` 换成 `export PYTHONPATH=backend`。完整容器启动：创建 .env 后执行 `docker compose up --build`，应用在 [localhost:8080](http://localhost:8080)，后端自动执行迁移。数据库持久化到 wonder_data volume。默认开发数据库密码仅供本机使用；端口绑定 127.0.0.1。

本机没有可用 Docker / PostgreSQL，完整容器启动和 PostgreSQL 集成尚未在本机验证。[首次 GitHub Actions](https://github.com/YOLIIIIII/wonder-orbit/actions/runs/38140512844) 的前端、PostgreSQL 迁移/schema 检查通过，但普通 pytest 因缺少 .cache 父目录失败，后续独立 PostgreSQL 集成步骤未执行。2026-10-17 修复后的 [GitHub Actions](https://github.com/YOLIIIIII/wonder-orbit/actions/runs/39030090153) 两个 Job 均 success，独立 PostgreSQL 集成实际 1 passed；完整 Compose/Nginx、PG 回滚与并发仍未完成验收。

## 模型配置

在被忽略的 .env 中配置，勿填写到源码或 .env.example：

| 环境变量 | 说明 |
| --- | --- |
| DATABASE_URL | 默认 PostgreSQL；SQLite 开发替代为 sqlite:///./wonder.db |
| MOCK_MODE | 默认 true；设为 false 且有 Key 才启用真实模型；本阶段保持 true |
| MODEL_PROVIDER | 新增供应商选择，默认 openai-compatible；百炼填 bailian，只对 qwen3.8-flash 添加非思考参数 |
| MODEL_API_BASE_URL | 支持 OpenAI 格式的服务地址，通常以 /v1 结尾 |
| MODEL_API_KEY | 默认空，缺少 Key 时明确回退到 Mock |
| MODEL_NAME | 服务支持的模型名；示例 gpt-4o-mini 是配置占位 |
| MODEL_TIMEOUT | 单次调用超时秒数，默认 30 |
| MODEL_MAX_RETRIES | 日常默认 1；受限 Live runner 必须为 0，避免隐式追加请求 |
| MODEL_MAX_TOKENS | 输出 Token 配置，默认 2048；锁定 LangChain 实际发送 max_completion_tokens |
| CORS_ORIGINS | 允许的前端来源，逗号分隔 |

真实服务需支持 chat completions、function/tool calling、指定 tool_choice 和所用模型的 max_tokens 参数。不同“兼容”服务仍可能存在差异。输出通过 Pydantic 校验，超时、限流、不可用、非法工具/结构记录为失败，不能静默当作成功。用户已在百炼准备北京地域 Key/Host、免费额度和用完即停（用户确认，助手未读取或联网核验）。2026-10-25 只完成 Qwen3.8-Flash 接入准备与离线兼容测试，所有真实模型检查 not run；配置及下一阶段受限命令见 [evals](evals/README.md)。

本地北京配置：API Key 是私有鉴权凭据；API Host 是业务空间专属域名；Base URL 是 `https://{实际APIHost}/compatible-mode/v1`；Model ID 填 `qwen3.8-flash`。仅在本地 .env/环境变量填真实 Key/Host，不覆盖已有 .env、不贴到对话或 GitHub，.env.example 只放公开占位；继续 `MOCK_MODE=true`。未来真实请求前才按明确授权设置非 Mock 与 `MODEL_MAX_RETRIES=0`。

原 `bind_tools(..., tool_choice=tool_name)` 会变成指定函数对象；百炼 Qwen 的思考模式对该策略有限制，因此仅 `MODEL_PROVIDER=bailian` 且型号精确匹配时传 `extra_body={"enable_thinking": false}`。保留唯一工具与 Pydantic、来源/未知值、审批和幂等校验，不接受普通文本。离线测试用实际 LangChain/SDK 序列化加内存传输，验证最终 JSON，并不调用模型。下一阶段另获授权后才运行 `evals/run_live.py --allow-live --max-cases 1`：最多一个公开 collect、失败停跑、无 SDK 重试、无数据库写入；可能消耗输入/输出 Token，只保留真实 SDK usage，缺失为 null。完整初学者步骤与边界见 [evals/README](evals/README.md)。

2026-10-25 第二阶段新增隔离工作流入口 `evals/run_workflow_live.py --allow-live`：最多 collect/explore 各一次、零重试，通过现有 FastAPI/图/工具和模拟测试 decision，所有正式测试数据仅在新建 .cache SQLite；实际 engine/迁移/初始零记录检查先于模型，默认 pytest/CI 不执行。**本轮已运行一次 collect 后停止**：工具/结构/图生成通过，interest_reason 将主题复述为动机，严格空值检查失败；没有批准、没有 Star/Quest/Reflection，没有发起 explore。真实用量 1245 Token；后续新调用须另获授权，不使用本轮剩余次数补跑。入口/离线命令和边界见 [evals](evals/README.md)，[真实证据](docs/VERIFICATION.md#agent-001-workflow-20261025)；不是完整 Agent 闭环成功。

2026-10-25 动机语义离线修正：collect 生成后的 interest_reason 现在需同时满足原文证据和有限的明确个人因果句式，主题/问题/目标、否定或无充分依据时清为 null，并同步该字段 missing_fields；仅补 collect 提示，不改探索或审批。规则可能漏掉隐含/复杂动机，不是通用语义判断；30 项公开对照和隔离 API/图回归通过，本轮真实请求 0、真实审批/explore 仍待授权，历史失败不改写为真实通过。详见 [字段回归](evals/README.md#interest-reason-offline-20261025)。

Mock 草稿不会猜测兴趣原因、预算或精力。免费“写三个好奇问题”体验预算为 0，时间明确为估计值。约束取当前请求与已设置偏好的较严格上限。预算受限时未知预算会被拒绝；自由文本约束不会让模型自行宣称满足。

## 输入提示与实际规则

微型探索与我的偏好默认显示简短提示；点击“查看…规则”，或用键盘 Tab 定位后按 Enter/空格，可展开和收起完整说明。草稿里“尚不清楚”的中文项目表示信息待补充，可选项可留空，并非整理出错。

- 每次收集围绕一个兴趣，先填写原始文字；参考链接只保存来源，接受完整 http/https 地址，不读取网页。整理只生成一张草稿，确认后入档。
- 本次预算 0 是明确零预算；留空仍遵守偏好预算上限，都未设置则不额外限制，同时设置取更低上限。未知预计预算留空，不等于免费；有上限时未知成本不能通过检查。
- 时间为分钟（1–1440）：预计时间指所需时长，本次可用时间是上限（可选，留空沿用偏好最长时间）；仍需符合偏好最短/最长范围，冲突会澄清。精力按低/中/高取较低上限；未知或未设置不代表低精力。
- 标签、类别、约束、喜欢/不喜欢列表支持中英文逗号及换行解析；当前单行框建议逗号。步骤和不确定性一行一项。未知兴趣原因可留空，无需猜测；必填及范围见字段附近说明。
- 自由文本约束目前只支持原词“仅室内”“不购买”“不外出”，限定免费室内文字记录体验；其他约束需澄清，不代表模型能自动验证。

## 检查与测试

```powershell
New-Item -ItemType Directory -Path .cache -Force | Out-Null
uv run pytest -q
uv run ruff check backend evals
uv run ruff format --check backend evals
uv run alembic check
cd frontend
npm run format:check
npm run lint
npm run typecheck
npm test
npm run build
```

本机用已安装工具也可以运行 `.\.venv\Scripts\python.exe -m pytest -q`；前端先将项目的 Node 22 bin 加入当前终端 PATH，或直接使用它启动 node_modules 下的 CLI。

- 后端测试使用隔离 SQLite 数据库；临时文件在 .cache/pytest。pytest 的 basetemp 不自动创建父目录，全新检出必须先创建 .cache；CI 也在 pytest 前执行 mkdir -p .cache。设置 uv 的外部下载缓存不等于创建这个测试目录。
- 设置 TEST_POSTGRES_URL 后，test_postgres.py 在独立临时 schema 中检查 PostgreSQL JSON 和外键保护。
- 固定兴趣提取案例在 evals/cases.json；规则测试与真实模型评测分开。
- 可复现浏览器流程在 frontend/e2e/smoke.mjs。必须对专用临时数据库运行；E2E_ALLOW_WRITE=true 明确允许写测试数据，不能用于个人正式档案。先将后端 DATABASE_URL 设为 sqlite:///./.cache/e2e.db，迁移并启动后端，启动前端，再运行：

```powershell
cd frontend
npx playwright install chromium
$env:E2E_ALLOW_WRITE='true'
npm run test:e2e
```

浏览器测试覆盖空档案首次引导、待确认、拦截模拟保存失败、真实放下/批准、保存后基础导航不重复写入，以及搜索/关联、5 元偏好下空预算与 0 元、探索/修改/反馈/偏好/足迹闭环；检查八个页面在 1440px 与 390px 的顶栏指南、三种关闭方式与键盘焦点，并检查首页双按钮大小/权重及导航不增加 Star/Quest。探索/偏好的字段帮助仍按需展开。截图保存在 .cache/e2e，并包含明确由测试输入/批准形成的数据。脚本只检查 E2E_ALLOW_WRITE 授权，不会自动核验后端数据库地址；执行前必须确认目标服务使用专用临时数据库，否则可能写入个人档案。

实际检查结果和未执行项见 [验证记录](docs/VERIFICATION.md)。

UX-002 的追加浏览器检查在 e2e/results.mjs，由 smoke.mjs 调用，覆盖双尺寸结果定位、普通 Tab、减少动画、刷新恢复、切页取消、Star/Quest 精确 ID 与写入计数。默认不注入后端故障；只在已核验的专用启动器对文本 `UX002-E2E-FAIL-` 提供一次性 Mock timeout 时设置 E2E_INJECTED_FAILURE=true，才执行真实失败 run_id 与 retry 段，否则明确输出 SKIP。不在日常服务或真实模型上启用故障注入。本轮实际隔离启动器、数据库路径与重试证据见 VERIFICATION。

## 依赖与模块

实际安装的主要版本：Python 3.12.15、uv 0.13.0、FastAPI 0.143.0、Pydantic 2.14.0、LangGraph 1.2.14、langchain-openai 1.7.0、SQLAlchemy 2.1.4、Alembic 1.20.0、psycopg 3.3.6、pytest 9.1.1、Uvicorn 0.54.0；Node 22.23.3、React 19.3.0、TypeScript 5.8.3、Vite 6.4.4、Vitest 3.2.7、ESLint 9.39.5。完整精确依赖由 uv.lock / frontend/package-lock.json 锁定。接口与安装组合经过本地导入、测试和构建验证。

```text
backend/
  app/           API、配置、ORM、结构校验、检索、模型适配、工具和图
  migrations/    Alembic 初始迁移
  tests/         业务、安全边界和可选 PostgreSQL 集成
frontend/
  src/           页面、可编辑表单、SVG、样式、API 和组件测试
  e2e/           真实浏览器闭环
evals/           固定案例与可选真实模型运行器
docs/           架构、学习指南、开发计划与验证记录
scripts/        当前 Windows 环境启动脚本
.github/        CI
```

学习建议：先读 [学习指南](docs/LEARNING_GUIDE.md)，再读 schemas.py → workflow.py → tools.py → model_adapter.py → models.py → main.py → test_mvp.py。[架构](docs/ARCHITECTURE.md) 解释事务、审批和持久化边界；[路线图](ROADMAP.md) 区分后续阶段。

## 持续迭代记录

- [想法与决策](docs/IDEA_LOG.md)：保留用户反馈、来源、候选方案和暂缓/拒绝原因。
- [产品待办](docs/PRODUCT_BACKLOG.md)：稳定任务 ID、优先级、状态、依赖和验收标准，是正式任务的维护入口。
- [路线图](ROADMAP.md)：当前阶段与里程碑；[交付记录](CHANGELOG.md) 只记实际完成的改动；[验证记录](docs/VERIFICATION.md) 区分通过、跳过和未执行。
- [开发约定](AGENTS.md)：开始开发前读取和复评记录，结束后同步状态与实证。

历史快照（2026-10-25，后续进展见下段）：M1 本地 MVP 已交付；M2 的 UX-001/002 验收保留，UX-003 人工记录缺口与 UI-001 仍保留。M3 已推进 AGENT-001 第二阶段：用户已报告适配器 collect-only 成功，本轮一次真实 API/图 collect 因动机字段语义不满足而在批准前停止，explore/正式审批仍待验证。AGENT-001 保持 in_progress；PG 回滚/并发、完整 Docker 与 EVAL 基线未完成，下一步先明确主题/动机的离线规则，不自动增加真实调用。正式状态只在 Backlog 维护。

2026-11-01 当前进展：M1 已交付，当前处于 M3，同时穿插 M2 体验打磨。AGENT-001 既定真实闭环已完成；EVAL-001 离线评测及公开 capture 准备已在本地实现，尚无正式固定真实质量基线。UX-006 旧首页 MVP 已有远程成功 CI，邀请卡及本轮底色微调仍未提交；UX-003 人工缺口、INFRA-001/002 完整环境验收仍保留。上述旧快照保留失败过程，不作为当前状态，正式状态见 Backlog。

## 已知限制

- 单用户本地 MVP，没有登录、权限隔离或互联网部署防护。默认只监听回环地址。
- 检索是可解释的字面匹配：最多返回 20 条，中文使用二元词组。关联计算按配对遍历；未实现 Embedding、语义索引或分页。
- 每次收集生成一张草稿；尚未拆分多个兴趣。Mock 是规则演示，不代表真实模型效果。
- 可确定性验证的自由文本约束仅为“仅室内、不购买、不外出”的固定文字记录步骤。其他约束先要求澄清，未实现通用约束语义判断。
- 个性化排序只使用明确类别；历史反馈尚不做模型归纳，只从用户明确填写的喜欢形成候选摘要。它们不会自动成为事实。
- SQLite 仅供开发与规则测试；PostgreSQL 使用审批行锁和关系外键。SQLite 不保证多个并发审批者的锁行为，MVP 不面向多用户并发。
- 节点快照与待审批结果可以恢复查看；生成失败重试会新建运行，重新执行安全的读取/生成，不做 LangGraph checkpointer 的逐步续跑或后台驻留。进程中断的 running 记录需等待保护期后调用 retry。
- 每个 Quest 仅记录一次最终反馈；结果保存后不再编辑。模型生成的说明仍需用户核对，尚无自动文本事实核查。
- 没有网页爬取、日历、语音、社交、多 Agent 或 MCP Server。没有宣称模型准确率、性能提升或任务成功率。

历史交付记录（2026-10-17，非本轮操作）：已核对远程 main 的 CI 修复基线 172103d，Author/Committer 为 GitHub noreply 身份。历史身份修正、旧失败和后续成功证据分别保留在 [验证记录](docs/VERIFICATION.md)；本轮仅按用户授权普通推送，不改写远程历史，未连接 Codex Cloud。

历史实证（2026-11-01 真实复验轮，非本轮调用）：最新语义代码下仅执行一次现有工作流 runner，collect/explore 各一次全通过（共 2869 Token），原始动机 null、隔离库模拟批准/幂等/真实来源/约束/关联通过，最终 Star/Quest/Reflection=1/1/0。单一服务验收已具证，不代表模型质量基线或真实体验效果；历史失败保留。两次额度用完，本轮停止，任何新调用需新授权。详见 [最新实证](docs/VERIFICATION.md#agent-001-live-recheck-20261101)。


### AGENT-004-E：零预算知识探索与第二批采样准备（2026-11-13）

knowledge 且有效预算为0时，提示允许仅阅读/分析/比较/记录现有文字、无需购买/外部工具/设备/收费服务的建议明确估算0元；未知仍为null，后端继续拒绝有预算上限的未知成本。源材料仍未独立核实。

新版入口 `.venv/Scripts/python.exe -X utf8 evals/collect_learning_quality_v3.py`默认仅输出离线计划。固定CASE-01/02/04各两次、两批各最多三次、qwen3.8-flash、SDK零重试。**本轮真实调用0次；需人工验收及单独授权后才执行Live。** 独立v3报告和预算账本不能删除以重获额度；原v1批次保留不动。

执行协议、未来命令及证据分层见[采样说明](evals/README.md#learning-quality-v3)，实际检查见[本轮实证](docs/VERIFICATION.md#agent-004-e-20261113)。这只是离线准备，不证明真实零预算生成质量已改善。

## 2026-12-02 本地核心链路修复体验（未提交）

保留原八页与首页。微型探索优先选真实Star，可不重复输入主题；也可选“没有明确方向”或“新的好奇”。知识/动手/创意/未选方向及用户材料继续支持。澄清结果可补方向重新提交或让星屿选；每次都是新Run，保留选星和约束。

本轮正在运行的本机地址：[零模型费用Mock交互](http://127.0.0.1:5179)、[真实A/B结果与足迹](http://127.0.0.1:5178)（进入Agent足迹，最新两条completed）。真实会话累计11次Qwen/27859Token、Tavily2次/2Credits；余1次不足完成新知识链，已停止采样，不重置额度。Mock不代表真实模型语义质量。进程退出后地址失效，标准启动命令仍见前文；本轮缓存会话启动位置见[导航](docs/PROJECT_GUIDE.md#2026-12-02-核心探索链路agent-010)。

[公开全部尝试](docs/evidence/corefix-20261202.json) · [验证与语义缺口](docs/VERIFICATION.md#corefix-20261202)。B有实际已读引用，但部分机制解释超出所选引文的直接支持，不能把结构成功称为科学质量通过。


### 本地语义检索（2026-12-02 待最终验收增量）

可选安装：`uv sync --extra semantic --frozen`，然后运行 `python scripts/prepare_embedding.py`；官方站不可达时显式加 `--mirror`。模型固定为 intfloat/multilingual-e5-small 的 INT8 ONNX，权重118346824字节、tokenizer17082730字节；脚本和运行时均校验固定SHA256。无需GPU/Embedding API/向量数据库，无按次Embedding费用；Star文本仅在本机CPU处理。

正常启动仍用原README命令。无需修改.env；默认检查 `.cache/embedding/multilingual-e5-small`，可通过进程环境 `EMBEDDING_MODEL_DIR` 设置本地目录，`SEMANTIC_ENABLED=false`显式禁用。应用不会自动下载模型。缺包、缺文件、校验失败或编码失败时明确返回keyword/fallback_reason，不冒充语义成功。

首次有目标检索初始化当前库Star的内存索引；后续检索按内容哈希刷新编辑/新增，删除内容不再参与，归档/类别先过滤。重启重建，无新表/迁移/个人向量文件。长原文分块，title/description/original_text/tags/category参与；E5 query/passage前缀、mask mean pooling及384维L2归一化。关键词与余弦分数混排，明确类别偏好与实际体验喜欢/不喜欢仅作小幅排序调整，候选偏好不参与。

检索分数不是正确率。中文背景余弦可能很高，当前采用0.78最低分、0.015首两项差距或0.86强匹配、距最高0.02内候选的保守启发式；近似并列、多主题/单条档案及其他语言可能漏召回。公开四例只是烟雾验证，阈值需要后续真实反馈复评。离线重现：`PYTHONPATH=backend python scripts/verify_semantic.py`（只创建内存合成库、覆盖本轮检索证据JSON，不连接配置中的个人库）。

### 2026-12-03 常规Live / Mock / 开发足迹

根目录`.venv/Scripts/python.exe scripts/explore_demo.py --mode live`启动API8000，另一终端同命令加`--web`启动[5173](http://127.0.0.1:5173)。将live换mock得到[5193](http://127.0.0.1:5193)零模型费用；换evidence得到[5194](http://127.0.0.1:5194)本批真实成功/失败足迹。需先停止同端口旧服务。现有本地凭据无需修改.env；仅公开合成库。普通Live独立持久20请求/50000Token停止线、每Run5/零重试，Tavily5请求10Credits；用户主动生成才收费，重启不补额度，不能用于继续开发采样。完整结果、启动与未通过事项见[最新交付](docs/CORE_EXPLORATION_DELIVERY.md)。

2026-12-03 最新探索阅读与内容预览：[交付/入口/消耗/局限](docs/CORE_EXPLORATION_DELIVERY.md)、[验证](docs/VERIFICATION.md#content-value-20261203)。本批历史`--mode content`（8044/5197）已耗尽开发请求，不再采样；普通Live沿用旧独立持久账本。当前未标RC。


## 个人长期使用

独立空白个人档案与默认零调用预算：`.venv/Scripts/python.exe scripts/personal.py start`，地址 http://127.0.0.1:5180 。数据库、明确预算、备份恢复及演示入口见[个人使用说明](docs/PERSONAL_USE.md)。
