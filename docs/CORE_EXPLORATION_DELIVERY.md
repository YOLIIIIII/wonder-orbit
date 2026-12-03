# 最新：2026-12-03 探索内容与阅读开发预览

实现SHA：`9858dfc42073e2980f889342c91ce8e9e7b44380`，已正常push；[本SHA新CI](https://github.com/YOLIIIIII/wonder-orbit/actions/runs/47122246456)两个Job及独立PG测试步骤通过。当前仍M3穿插M2，未标RC。

- 普通用户入口：[Live](http://127.0.0.1:5173)、[Mock](http://127.0.0.1:5193)；[本批历史](http://127.0.0.1:5197)、[上一批历史](http://127.0.0.1:5196)。仅本机；普通Live提交会消耗用户独立账本，查看历史不调用模型。
- 启动：根目录`.venv/Scripts/python.exe scripts/explore_demo.py --mode live`，另一终端同命令加`--web`；Mock用`--mode mock`；本批只读历史用`--mode content`及`--web`，额度已停不得开发补采。未改.env，未重置product旧账本。
- 阅读规范与浏览器实测：主标题23px、小节18px、正文/步骤16px、按钮14px、辅助13px；正文#39314f、行高1.8、宽度68ch，1440/390无溢出。关联Star不重复大段原文。[真实B2桌面](assets/content/B2-1440.png)、[移动](assets/content/B2-390.png)；其他历史结果为只读回放，非本轮生成。
- 程序读档案、过滤约束、小契约选方向和终态ID复验已实现；显式生成结构失败才提供标明程序降级的档案入口。没有新业务模块、事实核查模型、依赖或数据库结构变更。
- Qwen **6请求，11166输入+1607输出=12773Token**；Tavily **0请求/0Credits**，零重试。A首次2请求失败，B首次3请求失败，最终B2 1请求成功；C因只剩一槽不足以完成新检索/读取/回答而未执行。公开[原始结果](evidence/content-20261203.json)保留全部失败。
- B2有柔边/硬边的具体技法方向，但从“探索中”状态推断用户没找到抓手没有依据，不能算内容价值完整通过。最终有主题路径仅离线验，知识扁平契约保留历史成功与事实超出引文的边界；本轮不新增科学充分性通过声明。当前为可用开发预览，**不标RC**。
- 真实检查与学习见[本轮实证](VERIFICATION.md#content-value-20261203)。本轮结束后停止开发采样，转入用户真实使用；PG/Compose、长期生成质量评测保留独立待办。

---

# MVP 最终稳定性批 · 2026-12-03

**本批修复已离线验证，未标记 v0.1.0-rc.1。** 仍M3穿插M2；A短灵感语义与末槽修正Live证据仍阻断RC。任务状态仅见[Backlog](PRODUCT_BACKLOG.md)，本轮证据见[验证](VERIFICATION.md#stability-20261203)。下方旧交付为历史快照。

- [普通Live](http://127.0.0.1:5173)：API8000，已重启加载本轮代码；独立旧账本6请求/10011Token，余14，没有借用采样或重置。
- [Mock](http://127.0.0.1:5193)、[本轮真实足迹](http://127.0.0.1:5196)（API8043，仅查看，开发额度已停）、[上一批历史](http://127.0.0.1:5195)保留。
- 启动命令沿用下方；本批为两个终端分别运行 `.venv/Scripts/python.exe scripts/explore_demo.py --mode stability` 和同命令加 `--web`。固定stability-20261203隔离库与同名持久双账本，Qwen8/Run5/20000Token停新请求，Tavily2/4Credits，零重试。不改.env。

路由描述区分探索方式与方向，真实选星免重复检索；未加主题硬编码或额外分类请求。主要结果已有知识、活动或创意时不重复显示大块兴趣推荐；保留活动条件、确认与历史操作。三个方式按钮统一未选/选中/hover/focus。补动作包裹失败脱敏诊断；发现末槽档案灵感会错误使用活动生成契约，改为已有档案证据且无外部来源的inspiration末槽使用兴趣契约，早期仍自主选择知识/创作。最后修正仅离线验证。

完整[公开结果](evidence/stability-20261203.json)保留所有失败：

| 场景 | 实际结果 | Qwen / SDK Token |
| --- | --- | --- |
| A 海洋宽主题 | 动作包裹解析失败；旧分支无参数形状，不能推定根因；零联网 | 1 / 2254 |
| B 日全食与日冕新问题 | 真实search→read→扁平finish_knowledge→合法业务DTO与3段真实引用；协议通过，科学充分性未全通过 | 3 / 10354 |
| A2 同主题复验 | 真实混合检索→方向，关联demo-ocean、零联网；添加未验证生物学解释，语义不通过 | 2 / 5017 |
| A3 内容说明修订后复验 | 混合检索→末槽submit结果业务校验失败；无结果，零联网；后离线修正末槽契约 | 2 / 4754 |

累计 **8请求，20947输入+1432输出=22379Token**；Tavily **1 Search/1Credit、0 Extract**。第8次发起前累计19924，最后在途返回越过20000停止线；无未知usage、零自动重试，不再调用。未重跑已有Collect/绘画/聆听/创作/偏好案例。B使用维基条目，所选片段支持遮挡/全食带/99%仍亮等内容，但光球亮度核心引文与观测安全扩写没有被所选三个片段直接覆盖，不能把合法引用等同严格科学充分性通过，保留原输出而不美化。

最终后端644 passed/1 skipped/1既有warning（82.54s）；前端105项、lint/typecheck/build/format通过；Ruff、隔离SQLite upgrade/check通过。1440/390入口只读浏览器8图、0POST/0pageerror/无横向溢出；[桌面](assets/stability/inspiration-1440.png)·[手机](assets/stability/inspiration-390.png)。PG/Compose本机未执行，独立工程缺口不作为SQLite候选阻断；本次实际阻断是A及科学充分性。

用户需要：减少主题探索的错误联网与重复卡片；Agent解决：意图和入口区分、末槽生成契约与解析器同步、实际来源绑定与诊断；学到：档案路由成功、结构通过、科学依据充分和语义简洁必须分别验收，UI层次优化本身不提升模型能力。本轮冻结范围内修复已提交，不宣称M2/M3整体完成。下一项仅推荐在另有明确额度后复验A与知识充分性；不借普通Live开发。

---

# 核心探索统一交付 · 2026-12-03

**阶段交付，未标记 v0.1.0-rc.1。** 仍M3穿插M2；新知识合法终态和短灵感语义/效率存在实质验收阻断。任务状态见[Backlog](PRODUCT_BACKLOG.md)，本轮证据见[验证](VERIFICATION.md#rc-unified-20261203)。下面旧批记录均为历史，不覆盖或美化失败。

## 入口与操作

- [普通Live](http://127.0.0.1:5173)：API8000，原公开合成session-product.db与独立持久账本，已重启加载最终契约；本轮开发未用它采样。只读核实已用6请求/10011Token（用户旧体验），余14请求，非旧开发账本。启动/切页零模型请求。
- [Mock](http://127.0.0.1:5193)：API8041，独立Mock库；[本批真实足迹](http://127.0.0.1:5195)：API8042，session-rc-20261203.db，仅建议查看，开发本轮不再采样；旧5194/8040历史仍可按evidence启动。

根目录两个终端分别运行：

```powershell
.venv/Scripts/python.exe scripts/explore_demo.py --mode live
.venv/Scripts/python.exe scripts/explore_demo.py --mode live --web
```

Mock两处换为mock，旧证据换为evidence；本批换candidate（沿用同一12请求/30000Token账本，不能重开窗口）。端口已占用先停止对应旧服务。首次依赖用项目uv sync --frozen；Embedding另加--extra semantic并按scripts/prepare_embedding.py的--help显式初始化/核验素材，缺素材会降级关键词；frontend执行npm ci（Node22）。不修改.env。

## 本批实现与实际边界

首页欢迎区、插画、三入口、统计和最近收藏保留；灵感直接进入微型探索的“帮我找点灵感”，不生成。自主大表单移到足迹显式诊断。三模式上置，真实Star三张完整卡片/查看更多与搜索/名称无障碍选择保留；移除内部限高滚动，搜索并排，统一选中与按钮样式。知识、创意、活动审批保留，兴趣方向复用真实Star查看/继续/放下（继续仅预填，主动开始才消耗额度）。历史标题显示原问题，修复autonomous待审批结果不能从历史恢复的兼容缺口。

动作与参数通过oneOf绑定，知识只生成扁平KnowledgeAnswer，由服务器组装业务DTO；活动已选Star时不再生成已知ID。有限JSON对象字符串/单字段别名适配有事件审计，冲突/未知字段拒绝；未知费用不补0，rationale仍必填。末槽与实际生成契约同步，明确动手/创意不暴露知识终态；灵感入口允许知识真实意图，不按主题类别硬编码。最终扁平契约及灵感主题提示仅离线验证，不能称Live稳定。

本地普通库Run a3da510d-40cc-49fd-ab32-c64752bf6aac事件明确：finish_exploration缺star_ids、related_star_ids额外字段；2请求3443Token、零联网。新批首次检索model_type失败没有保存原始非法参数，不能断言其具体类型；补argument_type诊断及JSON包裹对象的严格适配，不重写该失败。

## 真实链路与消耗

完整公开输出：[rc-20261203.json](evidence/rc-20261203.json)。所有反馈为明确合成、未实际执行，不代表用户满意度。未重跑Collect、绘画或自由故事。

| 场景 | 结果 | Qwen / SDK Token |
| --- | --- | --- |
| 海洋灵感首轮 | 检索参数类型失败，保留 | 1 / 2202 |
| 海洋修订复验 | 真实混合search_stars→web_search→read_source→知识；关联demo-ocean，但转成长知识，超效率目标 | 4 / 13680 |
| 原公开聆听Star，5分钟/0元/低精力 | 单次真实候选→确认Quest→合成skipped反馈→历史→偏好确认 | 1 / 2558 |
| 已确认偏好后续探索 | 单次新候选，明确提及安静聆听与上一体验；偏好实际在请求上下文 | 1 / 2634 |
| 新题：月球脚印 | 搜索→读取航天来源→knowledge.take多字段拒收，无最终卡片 | 3 / 7490 |

累计 **10请求，26370输入+2194输出=28564Token**；Tavily **2 Search/2Credits，0 Extract**，无未知usage、零重试。未触30000停止线，但余2槽和1436Token不足以稳妥完成新知识链，本批主动停止；不是额度已耗尽。未估算货币费用。海洋知识结构成功不等于全部科学准确：包含细节、比喻及未经独立核验的扩写，不能作为短灵感通过。

## 截图与检查

- [首页](assets/rc/home-1440.png) · [手机](assets/rc/home-390.png)
- [我的星星](assets/rc/stars-1440.png) · [手机](assets/rc/stars-390.png)
- [帮我找点灵感](assets/rc/inspiration-1440.png) · [手机](assets/rc/inspiration-390.png)
- [新的好奇](assets/rc/free-1440.png) · [手机](assets/rc/free-390.png)
- [真实聆听候选](assets/rc/listening-result-1440.png) · [手机](assets/rc/listening-result-390.png)
- [真实海洋知识历史](assets/rc/ocean-knowledge-history-1440.png) · [手机](assets/rc/ocean-knowledge-history-390.png)

后端642 passed/1 skipped（本机PG未配）、前端102项与lint/typecheck/build/格式、Ruff通过；SQLite隔离库upgrade/check/downgrade base/upgrade/check通过。浏览器两尺寸12截图，0POST/0页面错误/无溢出。PG与完整Compose因本机没有对应工具未执行，不由配置存在或旧CI代替。

为什么用户需要：入口一致，收藏能直接成为探索起点，结果有真实关联与操作；属于产品交互工程。Agent解决什么：动作参数绑定、阶段生成契约与业务DTO分开、已知ID服务器补齐，减少结构漂移且保留来源与审批。学到什么：灵感入口放开知识意图后，单主题仍可能被模型过度扩写；正确检索、合法结构、语义价值、成本达标需要分别验证。聆听短路径可用，不代表知识稳定。下一项只推荐新授权后验最终知识契约与短灵感；其余P1 UX-003/INFRA-001/002/EVAL-001及RETR-001/AGENT-010原质量边界保留。

本地阶段提交：794c297、22a1aef、9ee54b7；正常push因GitHub连接重置/可用地址超时未成功，本次CI未触发。没有force或RC标签。网络恢复后执行git push origin main并核实新CI；旧CI不代替本轮检查。

---

## 上一批历史快照

# Live MVP 收尾阶段交付 · 2026-12-03

仍为M3穿插M2，**本轮不是完整MVP验收通过**。保留原未提交Embedding与整合成果；旧记录在下方，不修改失败历史。任务状态只看[Backlog](PRODUCT_BACKLOG.md)。

## 现在可体验

- [普通Live](http://127.0.0.1:5173)：API8000，公开合成`session-product.db`。独立持久20请求/50000Token停止线，单Run最多5，零重试；搜索5请求/10Credits。仅用户主动生成消耗额度。本轮开发从未用此会话采样，初始0请求。重启不补模型/搜索额度，不修改.env。
- [零费用Mock](http://127.0.0.1:5193)：API8041，独立`session-mock.db`，不调用供应商。
- [开发结果与足迹](http://127.0.0.1:5194)：API8040，`session-closure-20261203.db`。本批模型额度已停止；仅查看历史不收费。不可重开或借用普通Live做开发采样。

项目根目录启动，后端和前端各一个终端；本机已启动，重开前停止对应端口旧进程：

```powershell
Set-Location D:\Projects\wonder-orbit
.venv/Scripts/python.exe scripts/explore_demo.py --mode live
# 另一终端
.venv/Scripts/python.exe scripts/explore_demo.py --mode live --web
```

Mock将两处`live`换成`mock`；开发结果两处换成`evidence`。`development`是本批开发入口，沿用同一已耗尽账本，不会重置。常规源代码入口不依赖.cache专用脚本；需现有本地凭据及已安装依赖，前端使用项目Node22。

## 实际改动

卡片主入口、关键词/混合搜索保留；移除重复方式下拉，三种入口只保留一套，名称选择折叠作无障碍备选。选星后明确选填问题、保留四方向及折叠条件，卡片区域限高；默认灰色工具按钮统一配色。历史改短标题、真实时间、摘要和详情入口，区分知识与讨论/体验反馈，不以旧AI内容作为科学证据。

Agent先理解original_text、interest_reason、明确目标与条件，不按主题类别路由；短提示替换冗长知识指令，少量历史只送类别/标题/反馈，灵感观察后不再重复详情。多动作工具参数从描述文字转成原生Schema；已读知识小契约仍要求citations。零预算活动契约显式要求0费用；服务端仍严校验，未知费用不能自动补0。最后只剩一次请求时按可用结果收缩终态，不再给活动暴露知识字段。最后这两项契约修订仅离线验过，不能宣称Live稳定。

## 真实结果与消耗

[本批完整公开结果](evidence/closure-20261203.json)，包含所有失败。合计Qwen **20请求，43782输入+6729输出=50511Token**；Tavily **2 Search/2Credits，0 Extract**。最后在途响应越过50000停止线；0未知usage，零自动重试。未估算货币费用。

| 场景 | 实际结果 | 模型请求 / Token |
| --- | --- | --- |
| Collect → 用户确认保存 | 合成窗边聆听输入，真实草稿和Star保存成功 | 1 / 1404 |
| 从该Star默认探索 | 首轮未知费用不满足零预算、后续漏rationale，均拒收 | 1/2690；1/2825；1/2711 |
| 无Star自由创作 | 直接给旧唱片店与星星的故事，无Quest | 1 / 2269 |
| 档案灵感 | 初轮3请求6477；缩工具后2请求3783，后者185字，仍略超目标且含比较/推断 | 3/6477；2/3783 |
| 灵感接续 | 首轮漏活动字段失败；后续直接给创意脚本，仍偏活动说明且含未验证泛化 | 1/2927；1/2773 |
| 新雨后气味知识 | 两次均搜索→读取→终态多出knowledge.take字段，拒收，无知识交付 | 3/8271；3/8042 |
| 绘画Star默认探索 | 单次速写体验候选，无搜索；已批准Quest→合成skipped反馈→真实历史→确认偏好 | 1 / 2708 |
| 最后一槽聆听/偏好 | 剩余1请求进入宽终态，错误知识形状被拒收；后已离线缩契约 | 1 / 3631 |

反馈明确“公开合成、未执行”，不是用户实际活动或满意度。绘画结果仍假设纸笔，虽然uncertainties提及替代，不能称材料边界/自然表达全通过。偏好候选确认与明确字段保存已验证，后续影响因最后Run失败未获Live证明。没有把结构成功等同科学可靠或用户满意。

## 验证与截图

最终后端638 passed/1 skipped（本机未配PG）/既有warning，96.02s；Ruff通过。前端102项及lint/typecheck/build/格式通过。阶段提交0a782a9、c1c98bd、3202478、26d5d02已正常push；[26d5d02对应CI](https://github.com/YOLIIIIII/wonder-orbit/actions/runs/46950558090)两job为success，逐步骤元数据不完整，不单独宣称PG步骤验收。前端与最后静态核查见[本轮验证](VERIFICATION.md#closure-20261203)。双尺寸只读浏览器10张截图，0页面错误、0横向溢出、0POST；截图展示实际历史，不补造Live输出。

- [探索桌面](assets/closure/explore-1440.png) · [移动](assets/closure/explore-390.png)
- [关联历史桌面](assets/closure/history-1440.png) · [移动](assets/closure/history-390.png)
- [体验与合成反馈桌面](assets/closure/experience-1440.png) · [移动](assets/closure/experience-390.png)
- [普通Live桌面](assets/closure/product-live-1440.png) · [移动](assets/closure/product-live-390.png)
- [Mock桌面](assets/closure/mock-1440.png) · [移动](assets/closure/mock-390.png)

## MVP剩余阻断与复盘

AGENT-010/AGENT-004仍缺可靠聆听完整链、短灵感语义、最新知识终态及原生参数/最后一槽契约Live复验；预算已停止，不继续采样。RETR-001保留原真实向量/混合检索证据，未重复历史实验；阶段成果获认可不等于所有质量完成。其余P1 UX-003、INFRA-001/002、EVAL-001保留，无新增已证实P0。

为什么用户需要：减少收藏到探索的重复选择，看见真实反馈和接续；这些属于UI/UX工程。Agent解决什么：减少错误知识路由、重复读取与宽Schema，把意图、依据、候选和正式审批分开。学到什么：原生参数契约比描述中的JSON更可校验；短路径可省成本，但小Schema仍可能漂移，成功样例不代表稳定，最后剩一槽也必须按意图裁剪。下一项推荐是新授权后只验证这些实际失败，不能借普通Live补开发额度。

---

## 上一批阶段记录（2026-12-03，历史快照）

# 核心探索整合交付 · 2026-12-03

本轮基于0fe4af4与已有未提交RETR-001增量实现；仍为M3穿插M2。本地整合可审阅，**本批真实全场景验收未完成**。任务状态只见[Backlog](PRODUCT_BACKLOG.md)，不把离线夹具或有引用当作产品质量通过。

## 可体验版本

当前 [5190](http://127.0.0.1:5190) → API8030，公开合成库 `.cache/live-demo/session-integration-20261203.db`。从档案查看真实Star历史，足迹保留本批全部成功/失败。Qwen累计SDK Token已达停止线，新生成会停止；查看历史不请求模型。已有本机配置/素材即可恢复：

```powershell
Set-Location D:\Projects\wonder-orbit
.venv/Scripts/python.exe scripts/core_demo.py
```

前端另一窗口（先停止相同端口旧进程）：

```powershell
Set-Location D:\Projects\wonder-orbit
.tools/node/node_modules/node/bin/node.exe frontend/node_modules/vite/bin/vite.js preview --config .cache/integration-20261203/preview.config.mjs --configLoader native
```

`core_demo.py`固定本批数据库、模型及持久双账本，重启不补额度；不改.env。日常Mock仍用README的`demo.ps1`与`demo.ps1 -Web`；构建用前端npm scripts及项目Node22。缓存预览配置是本机验收入口，不是部署产物。

## 本地实现

- 八页面/首页欢迎区与配色保留。探索首屏展示最多8个未归档Star卡片，关键词/混合搜索复用`/api/search`；卡片区可滚动，明确选中。默认交给星屿，选星后问题选填，材料/时间预算精力折叠。预算未知仍null，零预算仍0。
- 保存草稿/手动星星、Star详情、灵感卡片、体验手记都以真实ID进入探索。统一入口清空旧问题、方向、材料和结果。灵感卡片可查看/探索/放下，点击仅预填，提交才建Run。知识接续仍保留父Run/原材料规则。
- 明确选星已由服务端读入，后续不暴露重复档案检索/详情工具；已读知识使用专用小契约。其他现代无自带材料请求可自主搜索、阅读或一次直接产出体验/纯创作；旧无mode调用与自带材料保留Workflow。未强制每次多轮。
- 新`activity`、`creative_response`与`knowledge`分开；知识方向拒绝用兴趣终态绕过来源，实际引文仍必须来自已读原文。自由创作无Star不建Quest、不虚构关联。体验生成先规则校验，确认API再次检查约束/真实Star与归档状态后才写Quest；反馈不自动写明确偏好。
- Star详情直接关联少量原始Run/已确认Quest/真实Reflection；模型仅取得短摘要。Run扫描最近200条、返回最多4条讨论及3条体验，超出窗口的旧关联可能暂不展示，这是最小切片边界。旧AI回答明确标为此前讨论，不能作为科学依据。未加表或迁移。
- SDK仍零重试、有界LangGraph、AIMessage/ToolMessage观察配对。新增白名单参数类型/长度、JSON解析分类/错误位置、截断标记；不存响应正文、密钥、隐藏推理。最终版本还记录工具Schema数、允许动作数和上下文字符。

## 本轮最终离线检查

后端634 passed/1 skipped（本机PG环境未配置）及Ruff通过；前端102项、lint/typecheck/build/格式通过；隔离Alembic upgrade/check无需新迁移；1440/390真实与离线浏览器、最终0POST只读复核通过。证据命令、耗时、初轮失败与原因见[验证记录](VERIFICATION.md#core-integration-20261203)。

## 真实UI结果与费用证据

[公开全部Run/每轮Token/耗时/来源/预算](evidence/core-integration-20261203.json)。仅合成库；无Mock补写Live结果。

| 场景 | 实际链路与结果 | Qwen | SDK input/output/total | 耗时 |
| --- | --- | ---: | --- | ---: |
| 绘画Star、不填问题 | web_search→read_source→finish_knowledge；云分类与绘画联想知识卡 | 3 | 13389/1074/14463 | 18.341s |
| 海洋知识问题 | web_search→read_source→finish_knowledge；腹面发光抹去剪影、匹配背景光 | 3 | 8042/1263/9305 | 20.899s |
| 从档案找灵感 | browse_stars→finish_exploration；关联真实demo-ocean卡片 | 2 | 5394/405/5799 | 8.741s |
| 灵感卡进入探索 | web_search→read_source→read_source→finish_knowledge；缺少knowledge.citations，拒收 | 4 | 21205/1053/22258 | 24.035s |
| 音乐轻体验 | 累计Token已达停止线；0次SDK、failed/session_budget_exhausted | 0 | 未调用 | 0.004s |
| 新好奇纯创作 | 同一账本停止；0次SDK，不造关联 | 0 | 未调用 | 0.005s |

合计**12次Qwen、48030 input+3795 output=51825 Token**；Tavily **3次Search/3Credits/0 Extract**。50,000是停止发起阈值，最后在途响应将累计量推过阈值；余8请求不能继续使用。本轮重启后账本仍停止。账号实际货币账单不可由SDK得到，不估算金额。

首段浏览器脚本写错首页按钮名称，已中断并从剩余场景接续，前两例没有重跑；所有请求共用一个账本。知识/灵感截图是实际Live时捕获；探索与Star海洋历史在最终构建后以只读UI重新捕获，不修改历史结果。

## 质量审阅与仍未解决

- closing旧失败只能证实SDK invalid_tool_calls/no_valid_tool_call，没有原始参数，不能断言是JSON截断。Fake SDK覆盖非法JSON/截断诊断；本批海洋路径专用知识契约成功一次，不能推导旧故障根因或稳定性已解决。
- 本批灵感接续失败是另一种已证实问题：合法工具调用缺少citations，后端正确拒收。最终离线修订将默认探索在读到来源后也改用小知识契约、移除Schema title冗余；未新增Live复验，不声称该失败已真实修复。
- 海洋核心解释与所选p4/p5有直接对应，来源为PMC实际论文正文；额外物种中文名称与用途推断未独立核验，不能把完整回答视为全部科学准确。绘画来源是转载科普，云高度/组成的绝对表述及绘画推论不能当成可靠通用规律。
- 灵感结果仍长、列了多项动作并贬低其他兴趣，不满足理想产品表达；最终Prompt收紧到80–180字的一条切入点、无作业/无兴趣评判，效果仅离线检查，尚未Live证明。
- 音乐确认/反馈/历史和无Star自由创作已有离线保护，但本批**Live质量未验证**。独立离线UI夹具验证确认→记录未执行→真实Star关联历史，标明Mock，不能替代Live结果。

## 实际截图

每项都有1440与390版本，均无页面脚本错误/横向溢出。

- [微型探索桌面](assets/core-integration/explore-1440.png) · [手机](assets/core-integration/explore-390.png)
- [首页灵感桌面](assets/core-integration/inspiration-1440.png) · [手机](assets/core-integration/inspiration-390.png)
- [真实知识桌面](assets/core-integration/knowledge-1440.png) · [手机](assets/core-integration/knowledge-390.png)
- [Star详情](assets/core-integration/star-history-1440.png) · [手机](assets/core-integration/star-history-390.png)
- [体验Live停止状态](assets/core-integration/experience-1440.png) · [离线候选确认流程桌面](assets/core-integration/experience-offline-1440.png) · [手机](assets/core-integration/experience-offline-390.png)
- [离线体验反馈关联历史](assets/core-integration/star-history-offline-1440.png) · [手机](assets/core-integration/star-history-offline-390.png)

## Git与建议提交分组

`git status --short`仍有已修改及未跟踪文件（含原有RETR-001增量、新历史模块/组件、测试、联调入口与证据），未commit/push/部署，.env未改，保留旧工作区与所有旧证据。建议验收后分为：①已有Embedding/混排与安装脚本；②探索上下文/契约/历史/诊断及后端测试；③探索UI/入口/卡片与前端测试；④真实证据、截图和文档。共享文件应按hunk分组，不机械整文件拆提交。本轮不触发CI。

## 复盘

为什么用户需要：收藏能直接成为下一次探索起点，减少重复输入，并能看见真实探索与反馈的连续性。UI卡片/折叠属于普通交互改进。

Agent解决什么：减少已知档案的重复读取，区分兴趣、旧AI讨论、实际来源和待审批活动；用阶段契约与确定性审批限制自由文本和写入。没有增加长期记忆或事实核查模型。

学到什么：有引用、工具成功、事实正确与用户获得帮助是不同层面的验收；同样3次调用的输入量可相差很大，默认任务也需要按实际读取阶段缩小Schema。Token阈值先于请求数耗尽是保护生效，不是场景验收完成。

下一项推荐：先用户审阅现有真实内容与本地UI，再在新明确额度下优先验音乐/自由创作和修订后的短灵感；不重复海洋题或重置本批账本。剩余P1仍AGENT-010、RETR-001、UX-003、INFRA-001/002、EVAL-001；无新增已证实P0。

2026-12-03 稳定性Git/CI补充：b2c40cf21512472f87047f20757cdb721e3539a9已正常push；[本提交CI](https://github.com/YOLIIIIII/wonder-orbit/actions/runs/47111873705)及backend/frontend两job均success。仍不标RC，核心阻断以本页顶部本批记录为准。此补充仅文档，无新增模型调用或应用测试。
