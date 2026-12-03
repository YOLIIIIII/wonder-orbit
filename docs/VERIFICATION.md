# 实际验证记录

日期：2026-10-11（Asia/Shanghai）。所有开发和应用数据输出位于 D:\Projects\wonder-orbit。没有 git commit/push，也没有连接 Codex Cloud。未启用真实模型。

## 开发阶段记录

以下保留开发阶段的实际结果；本轮验收重跑结果单独记录在文末，不能将旧记录视为本轮重新执行。

| 检查 | 实际结果 |
| --- | --- |
| Python / 模块导入 | 项目内 Python 3.12.15，FastAPI app 导入成功 |
| uv 依赖锁 | uv lock --check --offline 成功，解析 69 包 |
| Alembic SQLite 初始化 | 在新的 .cache/release-check.db 上 upgrade head 成功 |
| Alembic schema 差异 | alembic check：No new upgrade operations detected |
| 后端 pytest | 42 passed, 1 skipped；最后执行耗时 4.50s，不作为性能基准 |
| Ruff | backend 与 evals 检查通过，代码已格式化 |
| 前端 Vitest | 3 个测试文件、9 项通过 |
| TypeScript | npm run typecheck 通过；最新 npm run build 同时执行 tsc -b |
| ESLint | 通过，包含浏览器 E2E 脚本 |
| Prettier | format:check 通过 |
| Vite 生产构建 | 成功生成 frontend/dist |
| API / 页面服务 | /api/health 返回 ok 和 mock_mode=true；前端首页 HTTP 200 |
| 浏览器闭环 | Chromium 实际通过收集→编辑草稿→批准→搜索→关联→建议接受→修改体验→反馈→候选偏好确认→运行详情 |
| 浏览器尺寸 | 1440px 桌面、390px 移动端；无 pageerror，无移动端横向溢出；截图已检查 |
| 配置文件 | Compose 与 GitHub Actions YAML 可解析；未实际执行远程 CI |

后端测试重点：未知信息留空、拒绝空步骤和无效参数、实际引用/搜索依据、未批准写入被拒、约束和当前偏好二次验证、同一审批不重复创建、请求幂等冲突、超时失败审计与重试、真实反馈持久化、候选不自动进入明确偏好、归档不推荐、UTC 时间戳。

截图位于被忽略的 .cache/e2e/：home-before.png、home-after.png、explore.png、run.png、mobile.png。截图中的兴趣和反馈由浏览器测试实际提交，保存于独立 release-check.db，属于 Mock 测试数据，未放入个人 wonder.db。

## 修复的可复现问题

- 环境 Python 3.10 / Node 16 不满足所选依赖：项目内安装 Python 3.12 / Node 22，并保留锁文件。
- 安装初始失败：沙箱限制及失效代理；经工具批准联网下载到项目缓存。
- pytest 默认临时目录访问失败：使用项目 .cache/pytest，并在所需权限下执行。
- Testing Library 缺少 DOM 同级依赖：显式补充依赖并更新锁文件。
- 搜索结果被刷新覆盖：完整档案与搜索 ID 筛选分开。
- 标签输入时尾随逗号被清除：表单保留原始输入，同时更新结构化数组。
- 编辑正式 Quest 时传入多余数据库字段：编辑器只提交 Proposal 字段。
- 反馈失败审计被 rollback 清掉：回滚后恢复失败事件并保存运行状态。
- SQLite 时区丢失：序列化时统一补 UTC。
- 浏览器测试“喜欢”标签误匹配“不喜欢”：改为 exact 选择器并复验成功。
- E2E 浏览器上下文在 ESLint 中被当作纯 Node：显式声明对应执行环境。

## 未执行与限制

- PostgreSQL 集成测试因未提供 TEST_POSTGRES_URL 跳过。没有本机 Docker / PostgreSQL，未运行完整 Compose 或 PostgreSQL 的迁移/回滚。CI 已配置，未运行远程工作流。
- 未调用真实模型或运行 live eval，不报告模型准确率、效果或真实调用速度。
- 没有多用户并发压力测试；SQLite 的并发审批语义不等于 PostgreSQL 行锁。
- 没有 checkpointer 逐节点续跑；重试是新运行安全重跑生成。
- 本次浏览器测试以开发服务器验证 UI；生产静态资源构建通过，Nginx 容器尚未运行。
- 候选偏好目前支持查看、确认和删除；可在确认后编辑明确类别，尚无候选摘要单独编辑 API。

## MVP 验收复查（2026-10-11）

本轮阅读 README、本文、LEARNING_GUIDE 和 ROADMAP，检查 Git 可提交文件、配置及 Agent 审批/异常路径。只修复可复现问题，没有增加业务功能，没有暂存、提交或推送文件。

| 本轮检查 | 实际结果 |
| --- | --- |
| 后端 pytest | 47 passed, 1 skipped（2.85s，仅记录耗时，不作为性能基准） |
| PostgreSQL 集成测试 | 跳过：未设置 TEST_POSTGRES_URL；不计入通过数 |
| Ruff lint / format | backend、evals 通过；21 个 Python 文件符合格式 |
| uv 锁文件 | uv lock --check --offline 通过，解析 69 包 |
| SQLite 迁移 | 新建独立 .cache/acceptance-<随机 ID>.db，upgrade head / current 成功，版本 0001 (head) |
| SQLite schema 差异 | alembic check：No new upgrade operations detected |
| 前端 ESLint / TypeScript | lint、typecheck 通过；使用项目内 Node 22 |
| 前端 Vitest | 3 个测试文件、9 项通过 |
| 前端构建 / 格式 | build（含 tsc -b 和 Vite）、format:check 通过 |
| PowerShell 实际解析器 | Windows PowerShell 5.1.26100.9444 与 PowerShell 7.6.5 均检查两个启动脚本，语法错误数均为 0 |
| 脚本编码 | web.ps1 为 UTF-8 with BOM；dev.ps1 全 ASCII，可供两个版本读取；本轮未修改脚本 |
| Git 忽略规则 | 用 git check-ignore 逐项验证环境文件变体、SQLite 及附属文件、虚拟环境、缓存、依赖、构建与日志被忽略；.env.example、锁文件和固定评测案例可提交 |
| 配置凭据 | .env.example 的 MODEL_API_KEY 为空；数据库用户名/密码为明确标注的本地 wonder 占位值；当前不存在 .env |
| 可提交文件扫描 | 61 个 UTF-8 文本文件未命中常见 API Key、GitHub Token、AWS Key、私钥及 Bearer Token 格式；这是限定模式扫描，不能保证识别所有可能的秘密 |
| 个人数据库 | 只检查 wonder.db 存在且被 Git 忽略，未读取其内容、迁移或写入；测试和迁移使用独立数据库 |
| Git 状态 | main 尚无提交；git ls-files --stage 为空；61 个项目文件未跟踪，无运行数据库、缓存、日志或 node_modules 出现在可提交清单 |

初次 pytest 因沙箱无法访问既有项目内 pytest 临时目录而报错，Vitest 首次启动因子进程 spawn EPERM 失败；随后在工具获准的权限下实际重跑成功。初次失败没有计入通过，也没有用修改业务代码绕过环境限制。

### 发现并修复的问题

- 原 .gitignore 未排除 .env.local 等环境变体、SQLite 的 .sqlite/.sqlite3 扩展及 journal 附属文件。补齐这些规则和轮转日志规则，显式保留 .env.example；实际个人 wonder.db 原本已经被忽略。
- 同一失败请求的幂等键重放错误返回 201，可能让前端误以为生成或反馈保存成功。新增回归测试先复现两项失败，再在 begin_run 中将失败重放改为 409，附原运行 ID 和错误类型；不重复执行模型、不增加正式记录、不覆盖失败审计。
- 新增三项模拟服务异常测试，分别验证超时、限流、不可用分类，且不将原异常详情返回给用户；没有调用真实服务。
- ROADMAP、学习指南修正候选偏好可编辑的表述；README 明确 E2E_ALLOW_WRITE 不能自动证明数据库隔离，浏览器测试前仍须核对目标服务的 DATABASE_URL。

### 审批与运行记录核对

- 草稿和候选生成只持久化 AgentRun，不创建正式 Star/Quest；批准由用户决定 API 提供，模型不能设置后端的 approved 上下文。
- 工具允许列表及 Pydantic 校验拒绝未知工具、额外参数、未经审批的正式写入。批准时重新校验引用 ID、当前偏好、时间、预算和精力；相关拒绝路径已在 pytest 中执行。
- 请求键与摘要、审批指纹、Quest 候选唯一键及 Reflection 唯一约束共同防止重复写入；已测试顺序重复提交和冲突，未证明并发压力场景。
- 节点/工具状态与耗时、运行模式/模型、公开状态快照、错误类型和结果摘要保存于 AgentRun；模型异常保存失败记录，生成重试创建新运行。未保存隐藏推理或原始服务异常消息。

### 本轮未执行

- Docker 命令不可用，未运行 Compose、Nginx 容器和 PostgreSQL 迁移/回滚；PostgreSQL 行锁及并发提交仍未验收。
- 未调用真实模型或运行 live eval，模拟服务异常通过不代表真实服务兼容性通过。
- 未运行远程 GitHub Actions；本轮未重跑浏览器 E2E 或重新启动 Web 服务，开发阶段浏览器记录保留在上文。

可创建第一个本地 MVP 提交：当前 Mock + SQLite 的规则/API 与前端检查通过，已知验收问题已修复，运行数据被忽略。此结论不代表 PostgreSQL、容器部署、真实模型或生产并发已通过验收。不要使用 git add -f 加入运行数据；未来新增测试产物也应放入被忽略的目录。

## 需求管理文档建立（DOC-001）

日期：2026-10-11（Asia/Shanghai）。本轮仅整理管理文档，没有前后端业务、脚本、依赖、数据库变更，没有执行 git commit/push 或云连接。此节与上轮应用验收分开记录。

### 范围与证据来源

- 实际阅读 README、AGENTS、ROADMAP、本文、LEARNING_GUIDE 和历史 IMPLEMENTATION_PLAN，核对 evals/README 及项目目录。
- 检查 frontend/src/App.tsx、components.tsx、styles.css，核对 backend/app/schemas.py、tools.py 的输入/验证规则与 semantic.py 预留接口。确认已有步骤提示、单草稿、空预算仍受偏好上限约束等真实行为；没有修改这些实现。
- 实际查看既有 .cache/e2e/home-after.png 与 mobile.png（2026-10-11 16:43 的历史截图），作为视觉候选方案依据；没有重新启动浏览器，也没有据此声称新设计通过验收。
- 新建 [IDEA_LOG](IDEA_LOG.md)、[PRODUCT_BACKLOG](PRODUCT_BACKLOG.md)、[CHANGELOG](../CHANGELOG.md)；更新 AGENTS、README、ROADMAP、LEARNING_GUIDE、IMPLEMENTATION_PLAN 的相关规则/导航，以及本节。历史 MVP 与验收记录继续保留。

### 实际执行的文档检查

使用项目内 Python 3.12 执行内联检查（.venv/Scripts/python.exe -c），结合 git ls-files --others --exclude-standard 和变更前 SHA-256 快照；未新增检查脚本或依赖。

| 检查 | 实际结果 |
| --- | --- |
| 唯一记录 | 12 个 IDEA ID、25 个正式任务 ID，定义不重复 |
| 任务字段和索引 | 所有任务具备统一字段，索引与详情的优先级/状态一致，值属于定义集合 |
| 双向关联 | 每条想法引用的任务存在，每个任务能回指原想法 |
| 前置依赖 | 引用的任务全部存在，依赖图无循环 |
| 文档导航 | 本轮管理文档的本地 Markdown 文件链接及稳定 ID 锚点检查通过 |
| 基本格式 | 文档可按 UTF-8 读取、标题存在，无尾随空白 |
| 修改范围 | 仅 9 个管理文档新增/修改；55 个其他原文件 SHA-256 与本轮起始快照一致，包含业务代码、脚本、锁文件和配置；未删除原文件 |
| 状态 | 仅 DOC-001 done；10 planned、10 proposed、4 deferred，无业务任务 in_progress/done，未完成 P0 为 0、P1 为 8 |
| Git | 暂存区为空、未创建提交；64 个可提交项目文件未跟踪，新增 3 个管理文档；个人 wonder.db 仍被忽略 |

检查过程中补齐 RETR 检索任务前缀的校验与 AGENTS ID 约定，复检通过；没有将第一次检查失败当作通过。DOC-001 仅在文档及修改范围检查通过后标记 done，交付记录见 CHANGELOG。

### 本轮没有执行

- 没有重跑 pytest、前端 lint/typecheck/Vitest/build 或浏览器 E2E：本轮纯文档且代码/依赖哈希未变；旧 47 passed / 1 skipped 与前端 9 passed 是历史应用验收结果。
- 没有执行 PostgreSQL、Docker、真实模型/live eval、远程 CI 或并发验证，仍由相应 P1/P2 待办跟踪。
- 没有实现流程引导、输入文案或视觉优化，也没有新的可用性/对比度测量结果；其验收条件是后续目标，不是本轮结果。

当前状态：M1 本地 MVP 基线已交付；M2 体验修整准备阶段，推荐 UX-003 → UX-001 → UX-002；工程路径保留 INFRA-001/002/003、AGENT-001、EVAL-001。正式状态/优先级以 PRODUCT_BACKLOG 为准，本节为本轮历史快照。

## 2026-10-17：Git 身份与首次 CI 故障修复（INFRA-007 / INFRA-003）

本节是本轮实际执行记录；上文 2026-10-11 的“无提交/未运行远程”等说法是历史快照，不代表当前状态。范围仅 Git 元数据、CI 父目录准备与相关文档；未改业务、数据模型、测试、依赖或 UI，未直接查看个人数据/私有配置内容，未修改个人 wonder.db 或真实 .env。测试显式使用隔离数据库、Mock 和空模型 Key，未启用真实模型。

### Git 身份与历史修正证据

- 初始为实际 main，工作区/暂存区干净，origin 为 https://github.com/YOLIIIIII/wonder-orbit.git；HEAD 与 origin/main 均为唯一根提交 0fcb300ed9d06d7321b16354cb6f8ab5347bdbb3，无父提交。
- git config --local 没有 user.name/user.email；git var 和根提交实际 Author/Committer 为 YOLIII <12766407+yoliii@user.noreply.gitee.com>。仅在 local 设置 user.name=YOLIIIIII、user.email=143058454+YOLIIIIII@users.noreply.github.com；没有更改全局 Git 或换行配置。
- git ls-remote 在沙箱及获准权限下均失败：既有代理 127.0.0.1:7897 无法连接。未修改代理；改用 GitHub 连接器读取 main 提交，实际 SHA 与上述本地根提交相同，因此确认远程 main 当时也没有其他新增提交。
- 写 .git/config 首次因沙箱拒绝失败，获准权限下重试成功；确认实际身份后才继续。创建 backup/main-before-author-fix-20261017，指向旧根提交，然后在再次检查工作区/暂存区干净后执行 git commit --amend --no-edit --reset-author。
- 本地新根提交为 **5583c8bd2de9718b035ad16f5c5eeeadeb74599f**。git show -s --format=fuller HEAD 显示 Author 与 Committer 均为 YOLIIIIII <143058454+YOLIIIIII@users.noreply.github.com>；比较新旧 HEAD^{tree} 相同，文件内容没有因 amend 改动。
- 仅本地 main 历史已修正。origin/main 和 GitHub main 仍为旧 SHA；备份分支故意保留原始元数据。main 相对 origin/main ahead 1 / behind 1 是根提交 SHA 改写所致，不是完成了远程同步。
- 本轮没有创建 CI 修复提交，没有暂存、push、force push、合并或发布；后续提交使用已确认的 local GitHub 身份。INFRA-007 只验收本地范围；远程发布和 CI 仍由 INFRA-003 跟踪。

### 已读取的远程失败证据

原始运行：[GitHub Actions 38140512844](https://github.com/YOLIIIIII/wonder-orbit/actions/runs/38140512844)，commit 为 0fcb300ed9d06d7321b16354cb6f8ab5347bdbb3；运行发生于 2026-10-11，本轮于 2026-10-17 通过 GitHub 连接器读取 jobs/steps 及 backend 完整日志。普通网页抓取失败，没有将失败抓取当作日志证据。

| 原始远程检查 | 实际结果 |
| --- | --- |
| frontend job | passed：npm ci、format:check、lint、typecheck、Vitest、build 步骤 success |
| backend 安装/迁移/schema/Ruff | passed：uv sync --frozen、alembic upgrade head/check、Ruff lint/format 步骤 success |
| backend 普通 pytest | failed：12 passed、1 skipped、35 errors，进程退出 1 |
| 独立 PostgreSQL 测试步骤 | skipped：前一个 pytest 失败，默认成功条件阻止后续步骤执行，不能计为集成通过 |
| 修复后的远程 run | not run：本轮未推送修复，也没有以重跑旧 SHA 冒充新配置验证 |

根因链：pyproject.toml 固定 addopts="--basetemp=.cache/pytest"；conftest.db 依赖 tmp_path，进而触发 pytest 临时目录创建。实际日志中 pathlib.mkdir 的 parents=False，尝试创建 /home/runner/work/wonder-orbit/wonder-orbit/.cache/pytest 时抛 FileNotFoundError。全新 checkout 不含被 .gitignore 排除的 .cache；setup-uv 的 UV_CACHE_DIR 是 runner 的外部路径，不会自动创建仓库内的 .cache。35 项依赖数据库 fixture 的测试因此在 setup 报错，未到业务断言；不依赖它的测试仍可通过。

唯一 CI 改动为在 Ruff 之后、普通 pytest 之前增加：

```yaml
- name: Prepare pytest cache parent
  run: mkdir -p .cache
```

保留 Python 3.12、Node 22、uv 0.13.0、PostgreSQL 16、锁文件、测试/断言及现有两个 pytest 命令。顺序仍为 PG 迁移/schema → Ruff → 创建测试父目录 → 普通 Mock/SQLite 测试 → 独立 PG 集成。TEST_POSTGRES_URL 仅在最后一步明确注入，conftest 不会覆盖它；普通测试跳过 PG 用例是有意分组，最后一步必须真正执行且 1 passed 才算集成验证。未用 continue-on-error、忽略异常或删除测试绕过失败。

### 本轮本地执行与结果

项目内 Python 3.12.15、uv 0.13.0、Node 22.23.3；npm CLI 通过该 Node 显式启动 D:/Soft/Node/node_modules/npm/bin/npm-cli.js，避免全局旧 Node/npm.cmd。缓存/日志/临时检出均放被忽略的 .cache。使用现有安装依赖与锁文件，未添加依赖。

| 本轮检查 | 状态 | 命令/实际证据 |
| --- | --- | --- |
| 冻结 Python 安装 | passed | 项目内 uv sync --frozen：Checked 66 packages；首次沙箱解释器查询拒绝访问，获准权限重试成功 |
| 干净源码检出复现 | failed（预期复现） | git archive HEAD 解压到 .cache/ci-clean-ead12d642f07，确认其中无 .cache；用共享已安装 .venv 和绝对 UV_CACHE_DIR 执行 uv run --offline pytest：12 passed / 1 skipped / 35 errors，退出 1，与远程一致 |
| 同一检出只补父目录 | passed / skipped | 在该检出创建 .cache，再执行相同 uv run --offline pytest：47 passed / 1 skipped，退出 0；没有修改任何测试或测试配置 |
| 根目录回归 | passed / skipped | uv run pytest：47 passed / 1 skipped；日志 .cache/ci-root-tests.log；PG 跳过不是通过 |
| 后端 lint | passed | uv run ruff check backend evals：All checks passed! |
| 后端格式 | passed | uv run ruff format --check backend evals：21 files already formatted |
| SQLite 迁移 | passed | DATABASE_URL 指向新 .cache/ci-fix-c28d8b40d49a42a685b39322464ce897.db，uv run alembic upgrade head / check / current：No new upgrade operations detected、0001 (head) |
| 本机 PostgreSQL 迁移/集成 | not run | 未发现可用 Docker/psql/postgres 或 PostgreSQL 安装；WSL 也不可用。未提供 TEST_POSTGRES_URL，普通 pytest 的该用例为 skipped |
| 前端锁安装 | passed | Node 22 启动 npm ci：added 267 packages；首次沙箱 mkdir EPERM 失败，获准权限重试成功，保留锁文件 |
| 前端格式 | passed | npm run format:check：All matched files use Prettier code style! |
| 前端 lint | passed | npm run lint：退出 0 |
| 前端类型 | passed | npm run typecheck：退出 0 |
| 前端测试 | passed | npm run test（脚本等同 npm test）：3 files、9 tests passed |
| 前端构建 | passed | npm run build：tsc -b 与 Vite 成功；1581 modules transformed |
| 浏览器闭环/容器/真实模型 | not run | 本轮未更改这些实现，不用历史结果冒充本轮执行 |

干净检出验证的是“源码没有预置 .cache”的场景，复用已安装 Python 环境及依赖缓存，**不等于**新 Linux runner 的完整安装/PG/CI 已验收。原失败/修复后日志分别保存在 .cache/ci-clean-before.log、ci-clean-after.log；这些运行产物不提交。npm 报了既有依赖 deprecated 提示，本轮不借机更新依赖。

交付前静态核对：工作流 YAML 可解析，创建父目录/两次 pytest 的顺序和独立 PG 环境变量符合预期；CI diff 仅新增上述两行，frontend、backend/app、测试、迁移、脚本、pyproject 和两个锁文件内容保持不变。8 个预期文件变更，暂存区为空；本地文档文件链接/任务锚点、26 个唯一任务与 13 个唯一想法、任务索引/状态一致，未完成 P1 为 8。README/PROJECT_GUIDE/本记录中共 22 段 PowerShell 示例经实际 5.1 与 7 解析器检查，均无语法错误，仅解析未执行发布命令。修正新增记录的一处末尾多余空行后重新检查通过，git diff --check 通过，没有以初次格式失败当作通过。

### 待用户确认的发布步骤（本轮未执行）

改写 Author/Committer 会改变根提交 SHA；普通 fast-forward push 无法将远程旧根提交替换为新根提交。备份引用保留在本地，不能自动一并推送。先审阅本轮八个文件，确认后可创建本地修复提交：

```powershell
Set-Location -LiteralPath 'D:\Projects\wonder-orbit'
git add -- .github/workflows/ci.yml README.md ROADMAP.md CHANGELOG.md docs/IDEA_LOG.md docs/PRODUCT_BACKLOG.md docs/PROJECT_GUIDE.md docs/VERIFICATION.md
git diff --cached --check
if ($LASTEXITCODE -ne 0) { throw 'Fix staged whitespace before committing' }
git diff --cached --stat
git commit -m "fix: prepare pytest cache for clean CI checkouts"
if ($LASTEXITCODE -ne 0) { throw 'Local fix commit failed' }
git show -s --format=fuller HEAD
```

**仅在用户明确批准覆盖远程 main 后**，在 Git 网络/认证正常的环境执行以下命令。若网络查询失败或远程 SHA 已变化则停止，不能把 fetch 的新值直接当作允许覆盖的值；不要用无条件 --force：

```powershell
Set-Location -LiteralPath 'D:\Projects\wonder-orbit'
$expectedRemote = '0fcb300ed9d06d7321b16354cb6f8ab5347bdbb3'
if ((git branch --show-current) -ne 'main') { throw 'Expected local main' }
if (git status --porcelain) { throw 'Review and commit local fixes first' }
if ((git config --local user.name) -ne 'YOLIIIIII') { throw 'Unexpected Git name' }
if ((git config --local user.email) -ne '143058454+YOLIIIIII@users.noreply.github.com') { throw 'Unexpected Git email' }
git fetch origin
if ($LASTEXITCODE -ne 0) { throw 'Fetch failed; do not push' }
if ((git rev-parse origin/main) -ne $expectedRemote) { throw 'Remote main changed; stop and reassess history' }
git merge-base --is-ancestor 5583c8bd2de9718b035ad16f5c5eeeadeb74599f HEAD
if ($LASTEXITCODE -ne 0) { throw 'Corrected root not in current history' }
git push --force-with-lease="refs/heads/main:$expectedRemote" origin HEAD:refs/heads/main
if ($LASTEXITCODE -ne 0) { throw 'Lease push rejected; do not use force' }
```

这个 lease 同时防止核对后出现的远程竞态。若服务器保护规则拒绝，不绕过保护；保留备份并重新讨论发布方案。不要把旧备份分支 merge 回 main，否则错误邮箱根提交会重新进入主线历史。

发布后记录新的 run URL/commit SHA，确认 backend/frontend 均 success，且独立 PostgreSQL step 实际运行、输出 1 passed 而非 skipped，再更新 INFRA-003；PG 回滚/并发和完整容器仍按 INFRA-001/002/004 各自验收。当前 M1 基线保持，M2 未实施；未完成 P0 为 0、P1 为 8，本次只先收尾已确认的 CI 故障。


## 2026-10-17：M2 首轮输入文案校准（UX-003）

开发前核对：main / HEAD 与远程 main 均为 172103d3bc03c28c093db3cbe6ef863c936a887b；工作区干净；Author/Committer 配置为 YOLIIIIII <143058454+YOLIIIIII@users.noreply.github.com>。普通远程查询因本机 127.0.0.1:7897 代理不可用失败，获准联网重试后，命令级禁用代理成功核对，未更改全局配置。本轮只实施 UX-003，附带已授权的 INFRA-003 文档收尾。

<a id="ux-003-fields"></a>
### 开发前字段对照与验收映射

| 原有文案/问题 | 实际规则（源码） | 本轮新文案方案 | 对应验证 |
| --- | --- | --- | --- |
| 探索预算“元，留空不限” | tools.validate_quest_proposal / ModelAdapter.proposals 取非空预算最小值；0 有效 | 本次预算（元，可选）；0 为零预算；空值仍受偏好上限、都空不额外限制、同时设置取更低值 | App 预算提示及 null/0 请求；后端 5 元偏好回归 |
| 海洋、星空、深海生物多主题示例 | DraftResult 仅一份 StarInput，批准前不创建 Star | 单主题“深海生物为什么会发光”；一次一张可编辑草稿，确认后才入档 | App 收集可见提示、草稿审批边界；隔离示例流程 |
| 参考链接 https://… | valid_url 只接受带主机的 http/https；不抓取网页，text 必填 | 完整 https://example.com/notes；链接仅保存来源，仍需原始文字 | App/StarEditor 链接说明、格式及 required；后端 URL 校验 |
| 标签/类别/约束/反馈“逗号分隔” | split 支持英文逗号、中文逗号及换行；ListInput 为单行 input | 可选；支持中英文逗号或换行分隔（单行框建议逗号） | 组件 split、连续输入、中英文逗号；App 偏好/反馈说明 |
| 步骤/不确定性“每行一项” | 按换行切分；步骤 1–10 项且每项 1–1000 字；不确定性至多 20 项 | 一行一项；步骤必填并给范围，不确定性可选 | ProposalEditor 可见提示与换行 payload |
| 原因仅 placeholder 提示可空 | 原因、Star 时间/预算/精力允许 null，不能把未知预算变 0 | 明确选填和未知留空，不猜原因；0 表示无需花费 | StarEditor 清空/提交 null；ProposalEditor null 与 0 |
| 分钟/可用时间/偏好最短最长含义不清 | 预计分钟 1–1440；本次/偏好时间上限取较低值，仍需达到偏好下限 | 预计所需时长；本次可用上限；偏好每次体验范围，冲突会澄清 | 表单 required/min/max、App 辅助说明；后端已有约束测试 |
| 精力“轻轻一点/刚刚好/充满能量” | low/medium/high 有序上限；Star 未知、偏好未设置是 null | 低/中/高＋原温柔称呼；说明所需/可用/上限及未设置含义 | 编辑器/偏好/探索选项及 null 断言 |
| 偏好有限约束说明独立于字段 | SUPPORTED_CONSTRAINTS 精确三项；其他要求澄清，支持项限定免费室内文字步骤 | 字段附近说明仅室内、不购买、不外出；其他约束需澄清 | App 偏好可见说明；后端已有支持/不支持约束测试 |

### 上一轮 INFRA-003 远程成功证据补记

通过 GitHub 连接器核对 [运行 39030090153](https://github.com/YOLIIIIII/wonder-orbit/actions/runs/39030090153)：frontend job 117388639008 与 backend job 117388639211 均 completed / success。backend checkout 日志 SHA 为 172103d3bc03c28c093db3cbe6ef863c936a887b；Ubuntu 24.04 / Python 3.12 / PostgreSQL 16，锁安装、upgrade head、alembic check、Ruff 均成功。普通 pytest 为 47 passed / 1 skipped；独立 `uv run pytest backend/tests/test_postgres.py --override-ini addopts=` 实际为 **1 passed in 0.20s**。这是上一轮远程结果的补记，不是本轮测试重跑。保留前述首次失败与 skipped 记录；此证据不涵盖完整 Compose/Nginx、PG downgrade/upgrade 回滚或并发验证。

### 本轮修改与逐项验收证据

修改文件：frontend/src/App.tsx、components.tsx、styles.css、App.test.tsx、components.test.tsx；frontend/e2e/smoke.mjs；backend/tests/test_mvp.py；README.md、ROADMAP.md、CHANGELOG.md、docs/IDEA_LOG.md、PRODUCT_BACKLOG.md、PROJECT_GUIDE.md、VERIFICATION.md。未修改 backend/app、Schema、预算计算、依赖/锁文件、迁移或 CI 配置。

- 预算：App 参数化用例验证偏好上限 5 元、本次空/0/8 元分别提交 null/0/8，界面明确仍受偏好上限。后端新增四组 API 回归验证空/0/3/8 元请求实际限额为 5/0/3/5；未知成本或超额在确认 API 被拒，边界值可以确认。另验证都无预算上限时未知成本保持 null。
- 单草稿/链接：App 可见说明与 accessible description 断言，原始文字 required、maxlength=12000；只有链接不能发起整理。http/https（含大写 scheme）可用，ftp 被拒；示例为完整地址，编辑器说明来源用途。已有草稿不自动写正式 API 的测试继续通过。
- 分隔/未知字段：StarEditor 提交中英文逗号标签；原 split 的换行解析单独断言，明确 HTML 单行输入会移除换行，未声称新增多行控件。清空已知原因/分钟/预算/精力提交 null，0 元提交 0；偏好未设置保留 null。步骤/不确定性按换行提交，步骤中的逗号保持同项；required/min/max/maxlength 与 Schema 对照。
- 时间/精力/有限约束：组件检查各处关联说明，偏好低/中/高和空值含义清楚；探索可用时间从前端错误必填改为可选，与 AgentRequest 的可空语义一致，空值沿用偏好最长时间。只补既有边界，不新增解析或改变后端规则。

### 实际环境、命令和自动化结果

Windows / PowerShell，项目内 Python 3.12.15、Node 22.23.3，复用现有已安装依赖。下表以最终实际完成结果为准，失败/中止记录另列，不用旧测试冒充本轮。

| 检查 | 实际命令与环境 | 结果 |
| --- | --- | --- |
| 后端 pytest | `.venv/Scripts/python.exe -m pytest -q -rs --basetemp=.cache/ux003-pytest`；conftest 强制 Mock/空 Key，每例独立 SQLite | passed：52 passed；skipped：1 项 PG，未设置 TEST_POSTGRES_URL |
| Ruff lint | `.venv/Scripts/ruff.exe check backend evals` | passed：All checks passed |
| Ruff format | `.venv/Scripts/ruff.exe format --check backend evals` | passed：21 files already formatted |
| 前端格式 | `npm run format:check` | passed |
| 前端 lint | `npm run lint` | passed |
| 前端类型 | `npm run typecheck` | passed |
| 前端 Vitest | `npm run test` | passed：3 files / 17 tests（App 8、components 7、api 2） |
| 前端构建 | `npm run build` | passed：tsc -b 与 Vite 6.4.4，1581 modules |
| 隔离浏览器 | Node 22 执行 `e2e/smoke.mjs`；E2E_ALLOW_WRITE=true，E2E_BASE_URL=http://127.0.0.1:5178，PLAYWRIGHT_BROWSERS_PATH=项目/.cache/browsers，E2E_ARTIFACT_DIR=项目/.cache/ux003-e2e-final | passed：完整收集→审批→搜索/关联→探索→接受/修改→反馈→偏好确认→足迹；无 pageerror，三个表单页 1440/390px 无横向溢出 |
| 本轮本机 PostgreSQL / Docker / 真实模型 | 未配置本机 PG/Docker，未授权真实模型调用额度；代码没有改变相关能力 | not run；不以本地 PG skipped 或上一轮 CI 冒充本轮执行 |
| 用户人工体验验收 | 需要用户本人按下述步骤体验 | not run；UX-003 保留 in_progress |

前端命令实际由项目 `.tools/node/node_modules/node/bin/node.exe` 启动 `D:/Soft/Node/node_modules/npm/bin/npm-cli.js run <script>`，PATH 优先项目 Node 22、npm 缓存限定 .cache/npm。最后完整顺序 format:check → lint → typecheck → test → build 退出 0，无依赖变更。

失败与重试：首次 pytest 在沙箱内长时间无输出，主动中止（未计通过），改用获准权限与新的 basetemp 后完整通过。首次 Vitest 因 realpath EPERM 没有运行测试；获准权限后通过。首次 typecheck 发现新增测试误用了 Playwright 的 exact 参数，修正后完整前端检查通过。首次 build realpath EPERM，获准权限重跑通过。E2E 首次访问本机被 ERR_NETWORK_ACCESS_DENIED 拒绝，单独提升浏览器后因沙箱服务不可达超时；前后端均在获准权限下监听专用端口后业务闭环完成，但新增截图循环中“收集星星”精确名称与原导航可访问名称不一致而超时，修正定位并换另一份新库完整重跑通过。原失败产物 .cache/ux003-e2e 保留，不以其部分截图当成功结果。一次匿名 GitHub REST 查询遭 IP rate limit，改由现有 GitHub 连接器核对真实 run，不记录任何认证信息。

### 浏览器隔离与视觉核对

测试启动器（被忽略的 .cache/ux003_server.py）启动前断言新 DB 不存在、绝对路径位于项目 .cache 内，强制 DATABASE_URL、MOCK_MODE=true、空 MODEL_API_KEY，并从应用实际 engine.url.database 再次核对目标路径后才迁移/启动。最终目标为 **D:/Projects/wonder-orbit/.cache/ux003-browser-20261017c.db**；专用后端 127.0.0.1:8018，临时 Vite 127.0.0.1:5178 的 /api 明确转发 8018，不复用日常 8000/5173。早先隔离尝试的无后缀/b 库保留在 .cache，不删除个人数据。

运行前后仅对个人 wonder.db 做文件 SHA-256 对照，均为 FDBE6D81BB9ABF6684E06AD0D0A79F73F6795293748EB264CA0E869E1F243950；未查询其业务内容，也未向其写入测试数据。截图位于 .cache/ux003-e2e-final（忽略、不提交）。已查看“微型探索-390.png”“我的偏好-1440.png”“收集星星-1440.png”：字段附近说明可读，无覆盖/截断，维持原配色与布局。这是开发检查，不是用户本人验收。

### 待用户依次体验

1. 打开“我的偏好”，先记下原设置，将预算上限设为 5 元并保存；查看时间范围、精力未设置、列表格式和三种有限约束说明。
2. 打开“收集星星”，输入“我想了解深海生物为什么会发光，想先记下几个好奇的问题。”，参考链接可填 https://example.com/notes；确认只产生一张可编辑草稿。原因、预计时间/预算、精力未知时保留空值，确认后才加入档案；检查标签“深海，微光,观察”。可先试仅填链接、留空原文，确认不能整理。
3. 打开“微型探索”，输入档案中确有的关键词“深海”，可用时间 10 分钟、本次预算留空：说明应明确仍遵守 5 元上限；再填 0 元生成，说明应明确是零预算。当前 Mock 模板本来就免费，不能仅凭候选免费推断 5 元规则已验证；非零边界由后端 API 回归证明。
4. 点击候选“修改”，检查预计分钟、预算未知/0、精力必选、步骤必填与不确定性可选的“一行一项”说明。可以取消，不必保存测试体验；如接受并记录反馈，检查喜欢/不喜欢的格式说明。
5. 窄屏（约 390px）再次打开收集、探索、偏好，核对阅读和操作；体验后按需恢复原偏好，反馈是否有难懂或过长的说明。

风险/剩余：用户体验尚未执行；Mock 不能证明真实模型质量；PG 回滚/并发、完整容器仍待各自验收。本轮仅 UX-003 与 INFRA-003 文档收尾，下一项建议在用户体验通过后实施 UX-001，不继续开发。当前 M2，未修 P0 无已知实证，未完成 P1 七项见 Backlog。

本轮远程 CI 结果在提交推送后核对，并在最终交付中提供链接、SHA、两个 Job 与独立 PG 实际输出；按用户要求留待下轮补记，不为写入本次 CI 结果额外触发一次构建。

提交前静态复核：运行被忽略的 .cache/ux003_doccheck.py，265 个本地 Markdown 文件链接/锚点存在，26 个任务 ID 与索引/详情状态一致，13 个 IDEA ID 未重复，UX-001/002/UI-001 保持 planned，未完成 P1 七项；变更限定上述 14 个文件，backend/app、依赖锁文件与个人 DB 未纳入。已审阅 git diff、git diff --check 通过；重新 fetch origin main 后确认远程与本地基线仍为 172103d，无未知远程变更。测试临时前后端已停止，隔离库/截图保留在忽略目录供复核。


<a id="ux-003-feedback-20261018"></a>

## 2026-10-18：UX-003 人工反馈修正

### 来源、基线与范围

用户于 2026-10-18 实际使用后反馈五项问题，并描述截图中的 snake_case 字段名；本轮未收到可读取图片文件，来源按用户文字描述记录，未冒称查看原截图。已读 AGENTS/ROADMAP/IDEA_LOG/Backlog/VERIFICATION/CHANGELOG/导航，核对本地 main 为 a04b35efaebe9c90474a2f8af96b4455515d0838、工作区干净、仓库本地身份正确。GitHub 连接器读取 branches/main 确认远程同 SHA；Git 命令沙箱 DNS 失败，获准权限后直连仍超时，现有本机 7897 代理未运行；已请用户恢复现有代理，用户回复“我会启动现有代理”，继续推进本地工作，不改全局网络配置。

只实施 UX-003 默认短提示/完整规则按需展开、草稿未知字段中文展示。未改后端计算、Schema、原始/结构化数据、API、依赖、迁移、审批/提交调用链；未增加自动滚动/焦点定位、新手引导、统计面板、足迹重设计或真实模型接入。ROADMAP 核对后不变：仍为 M2，开发顺序未调整。

### 五项反馈归档与范围边界

| 用户真实反馈（2026-10-18） | 想法 / 任务 | 本轮处置 |
| --- | --- | --- |
| 1. 草稿生成后要下滑找结果，希望自动定位 | IDEA-001 / UX-002 | 记录后续候选定位验收，本轮未实现自动滚动 |
| 2. 探索/偏好说明长且重复，希望短提示、按需帮助并与引导分工 | IDEA-002 / UX-003；IDEA-001 / UX-001 | 本轮精简与折叠；后续引导未开发 |
| 3. 担心记录增多难找，希望概览、状态与关键词 | IDEA-009 / DATA-001、UX-004 | 首页统计/档案搜索筛选已有；分页仍待评估，体验记录查找新列 P2 候选，未实施 |
| 4. 整体闭环不流畅、不清楚，感受不到真正 AI 的作用 | IDEA-001 / UX-001/002；IDEA-005 / AGENT-001、EVAL-001 | 保留真实体验感受，不当作模型评测结论；本轮不接入模型或宣称增强 |
| 5. 不理解足迹价值，希望通俗解释并保留技术详情 | 新 IDEA-014 / UX-005 | 与已实现事件审计和 IDEA-010 保留策略区分，P2 候选，未重设计 |

草稿未知字段的附加反馈合并 IDEA-002 / UX-003。新增任务为 UX-004/005，新增想法仅 IDEA-014；旧 ID/依赖保留，全部未完成项含 deferred 已复评，优先级和当前顺序未变，无新 P0 证据，未完成 P1 仍为 7 项。

### 前后文案与验收映射

| 原表现 | 本轮表现 | 自动化证据 |
| --- | --- | --- |
| 探索字段下多行完整规则 | 时间/预算/精力各一句短提示；预算关键语义始终可见，范围与冲突规则在默认收起的帮助中 | App 参数化空/0/8 元请求不变，说明关联输入；帮助默认关闭、可展开/收起 |
| 偏好通用规则重复展开、类别标签较长 | 简短常用提示与类别标签；完整范围/严格上限/约束/列表数量在“查看偏好填写规则”中 | 偏好 null、列表和 required/min/max 原提交断言继续通过 |
| 未知字段直接 join 内部 key | 中文显示并说明不是整理出错、可选项可补充或留空；未知 key 通用中文，重复兜底合并 | App 草稿模拟含四个真实 key、未来 key、constructor，中文可见且无原始 key；未自动审批的断言保留 |
| 详情无按需访问层次 | 原生 details/summary，键盘/点击可访问，无浮层；14px 帮助文字和草稿字段说明 | 浏览器 Enter 展开、Space 收起、点击切换；1440/390px 收起/展开均无横向溢出 |

### 本轮实际执行

Windows / PowerShell，复用项目 Python 3.12.15、Node 22.23.3 和已安装锁定依赖。下表是本轮实际检查；2026-10-17 结果仅在独立补记中引用。

| 检查 | 实际命令 / 环境 | 结果 |
| --- | --- | --- |
| 后端 pytest | `.venv/Scripts/python.exe -m pytest -q -rs --basetemp=.cache/ux003-feedback-pytest-final`；conftest 强制 Mock/空 Key/每例独立 SQLite | passed：52 passed；skipped：本机无 TEST_POSTGRES_URL，PG 1 项跳过 |
| Ruff lint | `.venv/Scripts/ruff.exe check backend evals` | passed |
| Ruff format | `.venv/Scripts/ruff.exe format --check backend evals` | passed：21 files already formatted |
| 前端格式 | `npm run format:check` | passed |
| 前端 lint | `npm run lint` | passed |
| 前端类型 | `npm run typecheck` | passed |
| 前端 Vitest | `npm run test` | passed：3 files / 19 tests（App 10、components 7、api 2） |
| 前端构建 | `npm run build` | passed：tsc -b / Vite，1581 modules |
| 独立库浏览器 | `node e2e/smoke.mjs`，E2E_ALLOW_WRITE=true、E2E_BASE_URL=http://127.0.0.1:5178、PLAYWRIGHT_BROWSERS_PATH=项目/.cache/browsers、E2E_ARTIFACT_DIR=项目/.cache/ux003-feedback-e2e | passed：原闭环与空预算/0 元、草稿中文、帮助键盘/点击，三页 1440/390px；无 pageerror，展开后也无横向溢出 |
| 本机 PG / Docker / 真实模型 | 环境/服务与调用额度未具备，本轮范围不包含 | not run；本机 PG skipped 不计通过 |
| 本轮修正后用户人工体验 | 必须由用户实际使用确认 | not run；UX-003 保持 in_progress |

前端 npm 命令实际由项目 `.tools/node/node_modules/node/bin/node.exe` 执行 `D:/Soft/Node/node_modules/npm/bin/npm-cli.js run <script>`，PATH 优先项目 Node 22、npm 缓存位于 .cache/npm。初次 pytest 沙箱无输出被主动中止，首次 Vitest 无测试执行（realpath EPERM），首次 build 因 realpath EPERM 失败；按权限流程重跑完整前端检查与独立 basetemp 后通过。失败/中止不计通过；未删除测试或降低要求。没有安装或更改依赖。

### 隔离与视觉检查

被忽略的 .cache/ux003_server.py 启动前断言 DB 文件为新文件、解析路径位于项目 .cache，强制 DATABASE_URL / MOCK_MODE=true / 空 Key，从应用实际 engine.url.database 再核对目标。使用 **D:/Projects/wonder-orbit/.cache/ux003-feedback-browser-20261018.db**，专用后端 8018，临时 Vite 5178 明确代理至 8018，不复用个人应用服务。个人 wonder.db 仅做运行前后 SHA-256 对照，均为 DB295A97ED21302CDA24B9C8809BCEFC8A8B56A4935ADA294C4221AC13A27A20；未查询业务内容或写入测试数据。

截图保留在忽略目录 .cache/ux003-feedback-e2e。已查看微型探索-390.png、我的偏好-help-390.png、draft-fields.png：短提示与完整帮助分层、原有焦点样式可见、中文字段可读，无浮层覆盖。浏览器脚本还保存 1440px 与 390px 的收起/展开截图并检查页面宽度；开发截图复核不替代用户人工验收。

### 上一轮成功 CI 独立补记

本轮通过 GitHub 连接器重新核对 [运行 39033400335](https://github.com/YOLIIIIII/wonder-orbit/actions/runs/39033400335)：提交 a04b35efaebe9c90474a2f8af96b4455515d0838，backend（117398324488）/frontend（117398324780）均 completed / success。backend 日志确认普通 pytest 52 passed / 1 skipped；单独 `uv run pytest backend/tests/test_postgres.py --override-ini addopts=` 为 **1 passed in 0.18s**。这是上一轮远程证据，不是本轮重跑，不代表完整 Docker、PG 回滚或并发验收。

### 新一轮待用户体验

1. “微型探索”：常态下查看三项短提示，尤其预算空值仍受偏好上限、0 元明确零预算、同时设置取更低上限；键盘 Tab 到“查看时间、预算和精力规则”，Enter 展开、Space 收起。
2. “我的偏好”：检查时间、预算、精力、约束说明是否够短；打开完整规则确认范围/有限约束可查。保留原偏好，必要时用 5 元上限试空预算和 0 元，体验后恢复。
3. “收集星星”：输入单兴趣示例并整理，手动下滑到结果，检查“兴趣原因、预计时间、预计预算、所需精力”中文及可补充/留空说明；确认原审批/保存行为。此轮没有自动定位。
4. 约 390px 窄屏复核上述页面的收起和展开状态，反馈是否仍过长、重复或难懂；无须测试新手引导/统计/足迹重设计/真实模型，这些尚未实施。

本轮 CI 在普通推送后核对并于最终汇报给出链接与真实 Job/PG 结果，后续反馈轮再补记，避免为写入同一次 CI 结果额外触发构建。当前 M2；剩余 P1 为 UX-001/002/003、INFRA-001/002、AGENT-001、EVAL-001，待本轮用户体验后按原顺序推进，修正后人工验收不能先记完成。

提交前复核：.cache/ux003_feedback_doccheck.py 通过 283 个本地 Markdown 链接/锚点、28 个任务索引/详情状态及 14 个 IDEA ID 检查；变更限定 10 个预期文件，后端/Schema/依赖/迁移/ROADMAP 未修改。已审阅代码 diff，git diff --check 通过；最后浏览器截图补充后重跑 format:check/lint 均通过。临时测试前后端已停止，个人数据库哈希保持不变。GitHub 连接器再次确认远程 main 仍为 a04b35e；普通 Git 网络仍待现有代理恢复，不用连接器文件写入替代普通推送。


<a id="ux-001-20261018"></a>

## 2026-10-18：UX-001 首次使用与状态引导

### 开发前基线、反馈与范围

本地 main、HEAD 与实际 fetch 后的 origin/main 均为 1614dc47cef684fffa5c126e747ecd78e8ca64d1，工作区干净，Git 身份为 YOLIIIIII <143058454+YOLIIIIII@users.noreply.github.com>。沙箱访问用户提供的 12450 代理失败，获准权限后命令级代理 fetch 成功；不改全局配置。

UX-003 用户最新原话：“感觉这次改动之后可读性还可以，等我之后多用用再感受一下，我们先继续接下来的开发吧。”记录为可读性达到愿意继续推进的阶段性反馈，未推断用户做过键盘/预算/完整示例测试。代码/规则映射、组件、浏览器、远程 CI 已有证据，但验收标准中“人工按示例提交并记录结果”尚无具体记录，因此 Backlog 保留 in_progress；本轮明确授权不阻塞独立 UX-001。旧测试不是本轮重跑。

唯一业务范围 UX-001：真实状态的基础引导、可反复打开的使用指南、实际保存成功后的普通页面入口。UX-002 的自动定位/精确跳转/失败恢复/跨页面待审批恢复，以及 UX-004/005、模型/数据结构扩展均不实施。AGENTS 同步新增三问复盘约定。

### 实施前状态—页面行为对照

| 真实状态与来源 | 本轮目标行为 | 验收边界 |
| --- | --- | --- |
| refresh 七类数据尚未成功连接 | 不将初始空数组当作确定的空档案，不显示假成功/首次引导 | 连接错误仍可见，不宣称已有数据 |
| /stars 返回 0 个正式 Star（不含草稿） | 首页主入口“收集第一颗星星”，解释星星与探索依据；复用原空状态，不重复堆入口 | 不生成演示记录，不增加统计 |
| 有 status 非 archived 的实际 Star | 首页主入口微型探索，说明依据真实收藏和明确偏好；仍可继续收集 | 不强制顺序，不预言关键词一定有匹配 |
| 只有 archived Star | 说明归档不参与推荐，先查看档案恢复兴趣或继续收集 | 依据 retrieval.search/include_archived=False，不误称无星星 |
| collect / awaiting_decision，含 draft，且没有 star 决定 | 结果附近明确草稿已生成未入档，可检查/修改/确认/放下 | 正式计数不变；不实现自动滚动 |
| collect 决定 approved=False | 显示已放下、未加入档案，不给保存后的下一步 | 不创建 Star |
| 明确审批成功且返回实际 star_id，或手动 POST /stars 成功返回 id | 提供查看档案/开始探索的基础页面入口 | 导航不调用写 API，不做精确 ID 深链 |
| 生成或保存请求失败 | 不显示本次已保存或虚假下一步 | 保留现有错误/API/审批边界，失败恢复仍归 UX-002 |
| 任意页面，Mock/模型/未连接 | 原生可收起指南“星屿怎么使用”，简述四步及接受后去手记 | 不强制观看，不写永久状态；Mock 仅为规则模拟，不重复 UX-003 范围/预算帮助 |


### 实际实现与测试证据

修改：frontend/src/App.tsx、styles.css、App.test.tsx、frontend/e2e/smoke.mjs；AGENTS.md、README.md、ROADMAP.md、CHANGELOG.md、docs/IDEA_LOG.md、PRODUCT_BACKLOG.md、PROJECT_GUIDE.md、VERIFICATION.md。仅前端引导与文档/测试，不更改后端/API/Schema/依赖/迁移；无新重要源码文件。UsageGuide/SavedStarNextStep 留在 App 内，普通切页不调用正式写 API。

| 本轮检查 | 实际命令/环境 | 结果 |
| --- | --- | --- |
| 后端 pytest | `.venv/Scripts/python.exe -m pytest -q -rs --basetemp=.cache/ux001-pytest`；conftest 强制 Mock/空 Key，每例独立 SQLite | passed：52 passed；skipped：本机 TEST_POSTGRES_URL 未配置，PG 1 项跳过 |
| Ruff lint | `.venv/Scripts/ruff.exe check backend evals` | passed |
| Ruff format | `.venv/Scripts/ruff.exe format --check backend evals` | passed：21 files already formatted |
| 前端格式/lint/类型 | `npm run format:check` / `npm run lint` / `npm run typecheck` | passed |
| 前端 Vitest | `npm run test` | passed：3 files，30 tests（App 21、components 7、api 2） |
| 前端构建 | `npm run build` | passed：tsc -b + Vite，1581 modules |
| 浏览器闭环 | Node 22 执行 `e2e/smoke.mjs`，E2E_ALLOW_WRITE=true，base=http://127.0.0.1:5178，artifact=项目/.cache/ux001-e2e，PLAYWRIGHT_BROWSERS_PATH=项目/.cache/browsers | passed：新库为空→待确认→浏览器拦截一次批准模拟 503（后端未写）→真实放下→正式计数仍 0→重新生成并批准→下一步普通导航计数仍 1→搜索/关联/探索接受/修改/反馈/偏好/足迹；无 pageerror |
| 桌面/窄屏 | 同一闭环 1440/390px，首页/收集/探索/偏好；原生指南 Enter 展开、Space 收起及已有关联帮助 | passed：收起/展开均无横向溢出，截图保存于上述忽略目录 |
| 本机 PG / Docker / 真实模型 | 服务环境与调用额度未具备，亦不在本轮范围 | not run；本机 PG skipped 不计通过 |
| 用户 UX-001 首次使用体验 | 必须由用户本人体验 | not run，Backlog 保留 in_progress |

Windows / PowerShell，复用项目 Python 3.12.15、Node 22.23.3 和锁定依赖；npm 由项目 Node 启动 D:/Soft/Node/node_modules/npm/bin/npm-cli.js，PATH 优先 Node 22、缓存 .cache/npm。首轮前端 28 passed / 2 failed：新增查询同时命中隐藏指南/首页文案，模型模式标签也与实际既有文本不一致；修正查询定位后完整 format/lint/typecheck/test/build 通过 30 项，未删除断言或降低要求。首轮失败后 build 因前置测试退出未运行，最终轮 build 已实际执行；不把失败轮部分结果计为通过。

组件覆盖：空档案、已收藏/探索中的 Star、仅归档、未连接；草稿不算正式 Star、放下不算已保存、审批成功有下一步、保存失败/新生成失败无旧成功误报；手动保存成功/失败；反复导航不增加正式写入；指南在 Mock/模型模式可重复开关。仅归档与手动路径由组件验证，不冒称全部在浏览器单独跑过。

### 数据隔离与开发视觉检查

启动器为被忽略的 .cache/ux003_server.py（复用本机测试辅助，未提交）：启动前断言新库不存在、解析路径在项目 .cache 内，强制 Mock/空 Key，从应用实际 engine.url.database 再核对 **D:/Projects/wonder-orbit/.cache/ux001-browser-20261018.db** 后才迁移。后端仅本机 8018，临时 Vite 5178 的 /api 明确代理到 8018，不复用日常个人服务。

浏览器启动后还断言实际 /api/stars 返回空列表，避免将已有数据当作首次使用。失败通过浏览器仅一次拦截批准请求模拟（非后端故障注入），随后真实拒绝/批准均访问隔离后端；使用实际接口计数验证没有额外 Star。个人 wonder.db 未读取业务内容或写测试数据，运行前后文件 SHA-256 均为 F9AC010495FF365B8BA422EAC251DEB38B0CCA7FA50CC6890D40E119F1058C9B。

已查看 home-before.png、我的星屿-guide-390.png、收集星星-1440.png：首页单一主引导、指南焦点与四步可读、保存后的两个普通入口可见，原配色/品牌保留，无浮层。截图为开发核对，不能代替用户体验通过。

### 待用户体验与剩余边界

1. 打开首页与“星屿怎么使用”，确认能理解星星是什么、为什么要先收集，以及 Mock 只是规则模拟；指南可收起、重复打开。
2. 若当前档案为空，使用主入口收集第一颗星星；生成后手动下滑到结果，确认提示未入档，可修改或暂不保存。放下后应仍无新星星。不要为验收删除个人档案；非空场景可直接检查已有兴趣的探索引导，空状态自动化使用隔离库已有证据。
3. 重新整理并确认，检查“查看星星档案 / 开始微型探索”两个入口；已有星星首页不再强调第一颗。只有归档时，应提示恢复或继续收集。
4. 接受小体验后，按指南到体验手记记录感受；窄屏约 390px 再查看引导、指南开关和基础入口。反馈流畅度与是否仍有不清楚的下一步。

不包含自动滚动/精确 ID 跳转/跨页审批恢复/新失败恢复，也不扩展 UX-004/005。UX-003 当前可读性已获阶段性正面反馈，但“人工按示例提交并记录结果”的具体证据仍缺，不替用户填已执行记录。当前 M2，未修 P0 无已知实证，未完成 P1 仍 7 项；UX-001 用户体验后建议 UX-002，不自动续做。

### 本轮三问复盘

- 为什么用户需要这次改动？IDEA-001 的真实反馈是闭环下一步不清楚；页面现在直接解释星星/审批/探索，并在实际保存后给可点击入口。是否足够清楚仍等用户首次体验，不能用自动化代替。
- 它在 AI Agent 系统中解决了什么问题？这是 UI/UX 工程对生成结果、用户审批、正式持久化边界的准确表达；Mock/模型、草稿/正式 Star、归档/推荐状态不再混同。未改模型、工具、推理或检索能力，没有模型效果提升结论。
- 我们通过这次开发学到了什么？引导必须同时看真实 Star、归档状态和运行决定，不能用“无错误”推断已保存；导航入口应只切页，浏览器实际计数才能验证不重复写。测试也需区分隐藏指南与可见文案，使用准确查询；原生可收起指南已能满足本轮键盘与窄屏需求，无须新增引导依赖或持久化表。

本轮提交推送后将核对真实 CI 并在最终汇报给出 Job/PG 证据；按连续迭代方式留待下一轮补记，不为记录同一次 CI 额外触发构建。

上一轮 CI 独立补记：本轮通过 GitHub 连接器重新读取 [运行 39116179321](https://github.com/YOLIIIIII/wonder-orbit/actions/runs/39116179321) 的 Job 与 backend 日志，提交为 1614dc47cef684fffa5c126e747ecd78e8ca64d1；backend 117642320130 / frontend 117642320320 均 success。普通 pytest 为 52 passed / 1 skipped，独立 PG 命令实际 1 passed in 0.18s。此为 UX-003 交付的远程证据，不是本轮 UX-001 重跑，也不证明完整 Docker/PG 回滚或真实模型已验收。

本轮静态复核：.cache/ux001_doccheck.py 检查 284 个本地 Markdown 链接/锚点、28 个任务索引/详情状态、14 个 IDEA ID，均通过；12 个预期变更文件，未改 backend/app、Schema、依赖或迁移。UX-001/003 保持 in_progress，UX-002 尚未实施，UX-004/005 为候选；P1 仍为 7 项。git diff --check 通过，已检查业务 diff；临时测试前后端已停止，测试库与截图保留在忽略目录，个人数据库哈希保持不变。

<a id="ux-001-feedback2-20261018"></a>

## 2026-10-18：UX-001 人工体验反馈修正（二）

### 基线、真实反馈与本轮边界

开发前本地 main/HEAD 为用户预期 2988d376890566a83a32bb166201f99231f662c8，工作区干净；通过用户给定的命令级 HTTP 代理 127.0.0.1:12450 实际 fetch origin main，origin/main 与 HEAD 相同。沙箱首次代理连接失败，按权限流程重试成功，未修改全局 Git 配置。作者沿用 YOLIIIIII <143058454+YOLIIIIII@users.noreply.github.com>。

两条 2026-10-18 用户实际反馈并入 IDEA-001 / UX-001：正文顶部指南占空间、影响连续性；已有星星时探索过强、收集过弱。用户评价整体不错，仍有具体修改与新一轮体验待验收，不将其当作全项验收。实施定位决策单独标注为设计：持续收集与微型行动互相促进。复评全部未完成项含 deferred 后，优先级/阶段/顺序无变化，不改 ROADMAP；未修 P0 无新实证，未完成 P1 仍 7 项。

本轮只改顶栏指南入口、首页双入口与相关样式/测试/文档；后端、Schema、迁移、依赖、模型、API 审批逻辑未变。UX-001/003 的状态只在 Backlog 维护；UX-001 继续等待人工体验，UX-003 原具体人工记录缺口保留。UX-002 自动滚动/精确跳转/恢复、UX-004 统计检索、UX-005 足迹重设计、真实模型均未实施。

### 状态与实现对照

| 真实状态 | 本轮首页/指南行为 | 验证方式 |
| --- | --- | --- |
| 后端尚未连接或初始 refresh 失败 | 连接提示和未知计数；不显示“第一颗”或虚构真实档案；指南提示连接后可查看模式 | 组件连接失败与 null 模式 |
| 已连接、无正式 Star | “收集第一颗星星”，解释探索需要真实兴趣依据 | 组件与新空库浏览器 |
| 至少一颗 collected / exploring 等未归档 Star | 浅紫“收集星星”/深紫“微型探索”，共同 .hero-core-action 尺寸/权重；桌面并排，窄屏可换行；文案说明持续收集和行动 | 组件两种状态；浏览器实际尺寸/权重、桌面同排与导航计数 |
| 只有 archived Star | 保留归档不参与推荐的提示，查看档案恢复或继续收集；不呈现可探索双按钮 | 组件 |
| 待确认草稿 / 拒绝 / 保存失败 | 仍不当作正式 Star 或成功保存；现有审批/保存后引导不变 | 组件与隔离浏览器失败/放下/批准 |
| 所有八页、Mock/模型/未连接 | 顶栏状态、帮助、刷新分组；指南内容仅在复用 Modal 打开时出现，原正文 details 与空白占位移除；四步与模式原语义保留 | 八页组件/浏览器；三种模式组件 |

guideOpen 仅为本次 React 临时状态，初值 false；按钮有帮助图标、文字和 accessible name“使用指南”、aria-haspopup=dialog。Modal 沿用对话框语义、初始聚焦关闭按钮、Tab/Shift+Tab 循环、Escape/显式关闭/点击遮罩关闭并恢复帮助入口焦点；点击内容不关闭，不自动打开，不写持久化状态。收集页打开帮助后未保存的修改和待确认草稿保留，没有新请求。首页按钮只 setPage，不调用写 API。

### 本轮实际命令与结果

环境：Windows / PowerShell、项目 Python 3.12.15 / Node 22.23.3 与已有锁定依赖。npm 由项目 Node 启动 D:/Soft/Node/node_modules/npm/bin/npm-cli.js，当前进程 PATH 优先项目 Node，缓存 .cache/npm。

| 检查 | 实际命令/环境 | 最终结果 |
| --- | --- | --- |
| 后端 pytest | `.venv/Scripts/python.exe -m pytest -q -rs --basetemp=.cache/ux001-feedback2-pytest`；conftest 强制 Mock、空 Key、隔离 SQLite | passed：52 passed；skipped：本机缺 TEST_POSTGRES_URL，PG 1 项跳过，11.61s |
| Ruff | `.venv/Scripts/ruff.exe check backend evals`；`.venv/Scripts/ruff.exe format --check backend evals` | passed；21 files already formatted |
| 前端格式/lint/类型 | frontend 中 `npm run format:check`、`npm run lint`、`npm run typecheck` | passed |
| Vitest | `npm run test` | passed：3 files、40 tests（App 31、components 7、api 2）；样式/E2E 定稿轮 19.87s，补强未连接/仅归档断言后再核对格式/lint/类型与 40 项测试，13.59s |
| build | `npm run build` | passed：tsc -b + Vite，1581 modules，4.15s |
| 隔离浏览器完整闭环 | `node e2e/smoke.mjs`；E2E_ALLOW_WRITE=true；E2E_BASE_URL=http://127.0.0.1:5178；项目 .cache/browsers | passed：收集→拦截模拟批准失败→真实放下→重新生成/批准→档案/搜索/关联→探索空预算/0 元→接受/编辑/反馈→偏好确认→足迹；无 pageerror |
| 1440px / 390px | 同一浏览器脚本，八页各检查布局、顶栏三个操作无重叠且在屏幕内；指南 Enter 打开、Tab/Shift+Tab、三种关闭与恢复焦点；首页双按钮尺寸/文字权重与实际 Star/Quest 计数 | passed；展开/关闭不新增横向溢出，指南边界完全位于视口；原 UX-003 字段帮助 Enter/Space/点击继续通过 |
| 本机 PG / Docker / 真实模型 | 本机服务/额度未配置，且不在本轮实现范围 | PG skipped；其余 not run，不记通过 |
| 用户新一轮人工体验 | 必须由用户本人操作、评价 | not run，等待体验，不关闭 UX-001 |

失败、修复与重试：首轮沙箱 Vitest 报 realpath spy.js EPERM，0 tests、3 unhandled errors；提升运行权限后完整检查 40 项通过。首轮浏览器已通过业务闭环与桌面八页，但在 390px 首页指南边界断言失败，截图显示原 Modal 的 650px 固定宽度撑开隐式网格，文字与关闭按钮裁切；不算浏览器通过。修复 .modal-backdrop 的 minmax(0,1fr) 网格列及 Modal min-width/居中，保留全部断言；另建全新隔离库重跑完整闭环与 16 个页面/尺寸组合通过。样式/E2E 最终变更后再次完整执行前端格式/lint/typecheck/40 tests/build，均通过；未删测试或降低要求。

### 数据隔离、视觉核对与文档范围

被忽略的启动器 .cache/ux001_feedback2_server.py 在迁移前断言目标新库不存在、路径位于项目 .cache，并将应用实际 engine.url.database 与目标解析路径比对，强制 Mock/空 Key。首轮库为 D:/Projects/wonder-orbit/.cache/ux001-feedback2-browser-20261018.db；修复后新库为 **D:/Projects/wonder-orbit/.cache/ux001-feedback2-browser-retry-20261018.db**。后端仅本机 8018，临时 Vite 5178 的 /api 显式代理到 8018。浏览器启动后还检查 /api/stars 实际为空，不把旧数据当首次体验。

失败截图留 .cache/ux001-feedback2-e2e；最终截图留 .cache/ux001-feedback2-e2e-retry。已实际查看最终“我的星屿-1440.png”“我的星屿-390.png”“我的星屿-guide-390.png”：原星球与配色保留、正文自然开始、双按钮可见、窄屏指南关闭按钮与四步完整显示。截图为开发核对，不能代替用户验收。个人 wonder.db 仅核对文件哈希、不读业务内容；前后 SHA-256 一致，均为 55CA7EDCDC1563E045445B5B3BD5BAB182CF0C19E1F1BE4099C416967C02B626；首次沙箱 Get-FileHash 报占用，正常权限复核成功。测试写入仅发生于上述两份隔离库。

改动文件：frontend/src/App.tsx、styles.css、App.test.tsx、frontend/e2e/smoke.mjs；README.md、CHANGELOG.md、docs/IDEA_LOG.md、PRODUCT_BACKLOG.md、PROJECT_GUIDE.md、VERIFICATION.md。共 10 个预期文件，无新增重要源码文件；ROADMAP 的阶段/顺序不变，AGENTS 无需修改。临时库/截图/辅助启动器保持忽略，不提交。.cache/ux001_feedback2_doccheck.py 已检查 287 个本地 Markdown 链接/锚点、28 个任务索引/详情状态、14 个 IDEA ID、7 项未完成 P1 及预期文件集合，均通过；git diff --check 与业务/文档 diff 复核通过，无后端/Schema/锁文件/数据库/临时文件混入。临时前后端已停止；提交前再次 ls-remote 核对 origin/main 仍为基线，Git 本地作者身份正确。

### 上一轮 UX-001 远程 CI 成功补记（不是本轮重跑）

本轮通过 GitHub 连接器重新读取 [运行 39118235192](https://github.com/YOLIIIIII/wonder-orbit/actions/runs/39118235192) 的 Job 和日志，属于基线提交 2988d376890566a83a32bb166201f99231f662c8。backend Job 117648310266 与 frontend Job 117648310079 均 completed / success；backend 普通 pytest 52 passed / 1 skipped，独立 `uv run pytest backend/tests/test_postgres.py --override-ini addopts=` 实际 **1 passed in 0.19s**；frontend 30 tests passed、build success。此补记只证明上一轮远程运行，不证明本轮或完整 Compose/PG 回滚/并发、真实模型通过。本轮推送后的 CI 将在最终报告给出真实链接与日志结果，下一轮再补记，不为记录同次构建再提交。

### 待用户体验

1. 桌面首页确认正文不再有顶部折叠指南占位，视觉是否连续；顶栏能否自然找到“使用指南”。在收集、探索、偏好等页面重复打开，查看四步与真实模式说明是否清楚。
2. 用关闭按钮、Escape、点击弹窗外部关闭；Tab/Shift+Tab 应留在弹窗，关闭后回到帮助入口。编辑收集内容时打开/关闭，确认输入不丢失。
3. 有未归档 Star 时，首页两个按钮是否同样容易发现，是否理解可以继续收集也可以行动；分别进入收集/探索，确认只是正常切页。无需为测试删除个人数据；空档案/仅归档/未连接的状态已有自动化覆盖。
4. 在约 390px 窄屏检查模式/帮助/刷新不拥挤，指南关闭按钮、四步和首页双入口完整可用；原草稿确认、保存和 UX-003 帮助是否仍自然。报告仍不清楚或不顺畅之处。

### 本轮三问复盘

- 为什么用户需要这次改动？IDEA-001 两条真实反馈说明：找到帮助不该牺牲首页连续性，已有兴趣也仍需持续收集。本轮收起正文占位、顶栏随时打开，两个按钮接近的可发现性仍需用户体验确认。
- 它在 AI Agent 系统中解决了什么问题？改进的是 UI/UX 与工作流状态展示：帮助解释真实四步、Mock/模型与审批边界，首页按正式未归档 Star 提供路径；不改变推理、检索、工具或模型能力，没有智能效果提升结论。
- 我们通过这次开发学到了什么？App 的页面入口视觉可调整而不改变审批/持久化；复用 Modal 仍需在真实窄屏检查 CSS 网格的最小宽度。App.test 验证三种模式和状态，smoke.mjs 用真实焦点、几何边界及 Star/Quest 计数补足 JSDOM 的局限，首轮失败直接定位并修复了裁切问题。

<a id="ux-002-20261018"></a>

## 2026-10-18：UX-002 操作结果与流程衔接

开发前本地 main 与实际 fetch 的 origin/main 均为 943e8052e2b3524cbf641f9f27ea5ac8233d3b23，工作区干净，Git 作者正确；命令级代理 12450 在沙箱失败、正常权限 fetch 成功，不改全局配置。已阅读规定文档与前后端相关源码。以下先记录实施前状态/验收边界，后续追加实际实现和测试，不把目标当通过。

UX-001 阶段性验收：本次用户原话“并且我也体验了一下，两处改动都还不错，我们继续接下来的开发吧”，明确对应顶栏指南弹窗与首页双核心入口。结合先前“整体不错”、既有空档案/归档/审批状态测试、隔离首次闭环与双尺寸指南检查，当前范围验收条件已具备，Backlog 关闭 UX-001。未推断用户亲测所有键盘/空档案/390px。UX-003 仍缺具体人工按示例提交记录，单独保留。

### 实施前状态—操作—目标结果—写入边界

| 状态 | 用户操作 | 目标结果 | API 写入边界 |
| --- | --- | --- | --- |
| collect / explore 新生成成功 | 整理 / 寻找 | DOM 提交后一次性定位本轮 run_id 的草稿/候选/澄清顶部并程序性聚焦；减少动画偏好无平滑动画 | 仅原生成 POST，定位无请求 |
| 生成失败 / 请求后用户切页 | 等待 / 导航 | 不定位旧结果、不拉回页面；错误关联真实 run_id | 无额外写入 |
| 审批成功且有真实 star_id / 手动保存返回 id | 查看这颗星星 | GET 目标、清除档案搜索/筛选、复用编辑 Modal；读取失败可原入口重试 | 只读，不重放保存 |
| 每个候选已批准且有 quest_id | 查看这次体验 | GET /quests 按 ID 核对后定位自己的卡片；不自动打开反馈表单 | 只读，不重放审批/反馈 |
| 拒绝 / 保存失败 / 无可核验 ID | 查看结果 | 不出现虚假精确成功入口 | 不新增正式记录 |
| failed 的 collect/explore，且无决定、有效原请求 | 重试生成 | 先 GET 核对，POST retry 返回新 run_id，保留原失败，定位新结果 | 只新建生成运行，不自动批准 |
| running / 已决定 / reflection | 查看运行 | 不提供生成重试；running 不猜后端保护期 | 不绕过后端重试限制 |
| 刷新后真实 awaiting_decision，存在未决定草稿/候选 | 打开待确认结果 | GET 对应 run_id 再核对，进入正确页面并定位；无有效结果不展示假入口 | 只读，审批仍由用户触发 |
| 仅有澄清、无可审批候选 | 查看澄清提示 | 定位真实问题，避免假称待审批 | 只读 |
| 普通 refresh / 无关状态变化 / 弹窗打开 | 刷新 / 帮助 | 不重复抢滚动/焦点，不破坏 Modal 焦点管理 | 仅现有读取 |

### 实际实现与 ID / 焦点依据

App 的 setPage 同步递增导航序号，生成/只读导航/恢复/重试分别记录操作起点；异步返回前如用户切过页（包括切走又回来），不跳页、不定位。生成开始清除旧结果，只有新运行的有效草稿/候选/澄清才能提交 focusTarget；useEffect 等结果 DOM 提交并且 busy 结束后执行一次，随后清空。结果区 tabIndex=-1、区域名称明确，以 preventScroll 聚焦再 scrollIntoView(block=start)，scroll-margin-top=24px；prefers-reduced-motion:reduce 使用 auto，其余 smooth，不依赖固定延时。没有足够底部空间时遵从浏览器最大滚动边界，仍让提示可见；不添加大块空白。Modal 存在时丢弃自动定位，不破坏关闭后焦点恢复。

正式 Star 的精确入口来自成功审批后 GET /agent/runs/{id} 的 decisions.star.star_id，手动路径使用 POST /stars 返回 id；不根据 notice 文本猜测。查看时 GET /stars/{id}，核对 ID、清空关键词/搜索结果/类别/状态过滤，复用档案页及编辑 Modal；关闭后原按钮如已卸载，回到对应 StarCard 的稳定 DOM ID。每个候选只取自己 decisions[index] 的 quest_id；当前无单个 Quest GET 路由，因此读取现有 /quests 列表核对目标后定位卡片，不默认打开反馈表单。目标缺失给可恢复提示并保留原入口，不改为打开其他记录，不重新审批。

错误显示真实 ApiError.runId 及详情入口，用户主动查看才进入足迹。运行详情、打开待确认、retry 都先 GET 核对状态；只有 collect/explore、failed、无决定且有原请求时提供重试。running 不猜测可变的后端超时配置，不暴露绕过保护的操作；后端仍是最终裁决，重试失败的新 run_id 也能进入详情。重试成功核对返回的新 run_id，保留旧失败运行，定位新结果而不批准。awaiting_decision 需有未决定草稿/候选才显示“打开待确认结果”；只有问题时显示“查看澄清提示”，无内容或已决定不假称待审批。

refresh 同步当前草稿/候选/足迹详情的服务器决定；对仍在查看但不在最近 50 项列表中的 run_id 额外 GET，避免沿用过期本地成功/待确认。没有新增分页或跨重启 checkpointer。operationActive ref 补足 busy 的同步点击保护，后端原幂等/指纹/事务/约束仍原样保留；定位与导航不写正式记录。

### 实际命令、自动化与失败重跑

Windows / PowerShell，项目 Python 3.12.15、Node 22.23.3 和已有锁定依赖；npm 由项目 Node 执行 D:/Soft/Node/node_modules/npm/bin/npm-cli.js，进程 PATH 优先项目 Node，缓存 .cache/npm。本轮正常权限执行，未把旧轮成绩当本轮重跑。

| 本轮检查 | 实际命令/环境 | 结果 |
| --- | --- | --- |
| pytest | `.venv/Scripts/python.exe -m pytest -q -rs --basetemp=.cache/ux002-pytest`；conftest 强制 Mock/空 Key，每例独立 SQLite | passed：55 passed；skipped：本机 TEST_POSTGRES_URL 未配置，PG 1 项跳过；11.51s |
| Ruff | `.venv/Scripts/ruff.exe check backend evals`；`.venv/Scripts/ruff.exe format --check backend evals` | passed；21 files already formatted |
| 前端格式/lint/类型 | frontend 中 `npm run format:check`、`npm run lint`、`npm run typecheck` | passed |
| Vitest | `npm run test` | passed：4 files、69 tests（App 31、App.results 29、components 7、api 2），最终 18.39s |
| build | `npm run build` | passed：tsc -b + Vite，1581 modules，5.31s |
| 完整浏览器 | Node 22 `e2e/smoke.mjs` → `verifyResults`，E2E_ALLOW_WRITE=true，E2E_INJECTED_FAILURE=true，base 127.0.0.1:5178，PLAYWRIGHT_BROWSERS_PATH=项目/.cache/browsers | 重跑 passed：原搜索/关联/预算/审批/反馈/偏好/足迹闭环，八页指南双尺寸；新生成/澄清、减少动画、refresh 不重复定位、刷新丢失内存后恢复、异步切页取消、真实失败/新运行重试、精确 Star/多 Quest ID 与正式记录/反馈计数不变 |
| 本机 PostgreSQL / Docker / 真实模型 | 本机服务与调用额度未配置，本轮未扩展环境或模型 | PG skipped；其余 not run，不算通过 |
| 本轮用户 UX-002 人工体验 | 用户本人实际操作后补记 | not run，Backlog 保留 in_progress |

新增后端 3 个测试检查 running 保护期 409、已批准/拒绝不可重试，运行数与正式 Star 数不变。既有失败重试测试仍检查新 run_id。组件新增 29 例，覆盖两种动画偏好、草稿/候选/澄清、重复生成/失败清除旧结果、切走又返回、Modal、两种保存、过滤清除、多个 Quest、拒绝/缺 ID/目标暂缺恢复、真实 run_id、failed/running/decided/reflection/已有决定的重试边界、过期待审批与最近列表之外的运行。JSDOM 仅模拟 scrollIntoView 调用，实际位置和 Tab 由浏览器核对。

真实失败与重跑记录：首轮组件 65 项通过；补充最近列表之外/过期待审批/缺 star_id 后完整检查 68 项通过。首轮浏览器旧闭环和八页指南通过，但 UX-002 脚本的导航 exact 查询未包含桌面收集按钮里的“＋”，30s timeout，整轮不算通过；改为主导航内前缀查询，保留断言、换全新隔离库重跑完整闭环通过。代码复核将 effect 延后至 busy=false，避免处理提示卸载造成定位位移；没有固定 sleep 或删减检查。随后新增普通 Tab 流程和定位时截图，使用另一份新库核对最终脚本，此次复核在 smoke 保存后读取目标弹窗处超时，日志确认没有发出目标 GET：保存 notice 与下一步已出现、act 的 refresh 仍未完成，快速点击被操作锁忽略。修复 SavedStarNextStep 在 busy 时禁用两条入口，新增延迟 /stats 刷新的回归测试；最终完整前端 69 项和 build 通过。换第四份新库（delivery）完整重跑，包含普通 Tab 的最终脚本通过，无跳过故障段、无 pageerror，未降低要求。

### 隔离数据与变更范围

被忽略的 .cache/ux002_server.py 启动前断言新库不存在、解析路径在项目 .cache，从应用实际 engine.url.database 再核对目标后才 Alembic upgrade head，强制 Mock/空 Key；后端只监听 127.0.0.1:8018，临时 Vite 5178 的 /api 明确代理到 8018。首轮 .cache/ux002-browser-20261018.db，修复重跑 .cache/ux002-browser-retry-20261018.db，追加复核 .cache/ux002-browser-final-20261018.db（保存后快速点击暴露时序缺陷），修复后最终交付库 .cache/ux002-browser-delivery-20261018.db。浏览器开头实际 /api/stars 断言空库，避免把个人数据当测试。

故障仅在此隔离启动器中，对无敏感文本 UX002-E2E-FAIL- 注入一次 ModelFailure(timeout)，请求仍经过真实 FastAPI/LangGraph/审计和 retry API；重试该文本正常 Mock 生成，原失败可 GET。故障不提交、不改变正式适配器/工作流，不使用真实 Key。E2E 脚本没有此 fixture 时明确 SKIP 故障段，其余流程继续；本轮环境明确启用并实际验证，不以配置存在代替执行。

产物分别保留于 .cache/ux002-e2e、ux002-e2e-retry、ux002-e2e-final、ux002-e2e-delivery；库、截图、辅助脚本均不提交。个人 wonder.db 仅核对文件哈希，不读业务内容；测试前 SHA-256 为 55CA7EDCDC1563E045445B5B3BD5BAB182CF0C19E1F1BE4099C416967C02B626，最终运行后哈希与测试前完全一致；临时前后端已停止。

本轮范围为前端 App、components/样式、既有测试/setup/smoke，新 App.results.test.tsx / e2e/results.mjs，以及 backend/tests/test_acceptance.py 的保护测试；后端业务、API、Schema、迁移、依赖/锁文件未修改。同步 IDEA_LOG、Backlog、VERIFICATION、README、CHANGELOG、PROJECT_GUIDE；ROADMAP 仅因 UX-001 当前范围验收、M2 当前任务转 UX-002 更新相关说明，不改变优先级或后续里程碑。

### 上一轮 UX-001 远程证据补记

本轮重新读取 [39123903729](https://github.com/YOLIIIIII/wonder-orbit/actions/runs/39123903729) 的实际 Job/日志，提交 943e8052e2b3524cbf641f9f27ea5ac8233d3b23；frontend 117664928473、backend 117664928613 均 completed/success。backend 普通 pytest 52 passed / 1 skipped，独立 `uv run pytest backend/tests/test_postgres.py --override-ini addopts=` **1 passed in 0.17s**。这是上一轮补记，不代表本轮 CI 或完整容器/PG 回滚/并发、真实模型已验收。本轮 push 后将核对两个 Job 与独立 PG，并在最终报告给出真实链接；按连续迭代方式下一轮补记，不为同一构建额外提交。

### 待用户按顺序体验

1. 收集一段兴趣，整理后观察是否自然看到当次“草稿待确认”顶部；从结果继续 Tab 到操作。失败不定位旧结果；可尝试生成后主动切页，返回不应突然拉回。
2. 确认保存后点“查看这颗星星”，确认正是刚保存的内容，关闭后焦点回到该卡片；原搜索/筛选应解除。手动填写保存也有相同入口，导航不会二次保存。
3. 进行微型探索，检查候选或真实澄清是否可发现；接受一项后“查看这次体验”定位自己的卡片，再由你选择何时记录感受，不自动声称完成。多项入口各指向自己的体验。
4. 生成后先不审批，刷新页面，从 Agent 足迹选择对应运行并打开待确认结果；内容/定位应正确。若遇实际生成失败，用真实运行详情查看和适用重试；不要求主动破坏个人数据或配置来制造故障。
5. 在约 390px 窄屏及系统减少动画设置下体验定位/Tab/弹窗，确认首页双入口、顶栏指南和 UX-003 字段说明未回退。无匹配和各种失败保护已有隔离自动化，不冒称用户亲测。

### 本轮三问复盘

- 为什么用户需要这次改动？用户真实反馈是生成后仍停留在输入区，并希望保存/接受后找回对应记录；本轮把结果、真实记录和下一步连接起来，减少手动寻找，是否自然仍待本人体验。
- 它在 AI Agent 系统中解决了什么问题？这是 UI/UX 与工作流可靠性的表达：真实 run_id/审批决定/正式 ID 控制入口，恢复不等于重放批准，重试保留审计。没有改变模型理解、推荐质量、工具或检索能力，不宣称智能增强。
- 我们通过这次开发学到了什么？一次性定位要同时等待 DOM 和处理状态稳定，异步返回还需页面导航版本保护；精确导航不仅要 ID，还要目标存在、过滤和跨页弹窗焦点恢复。JSDOM 调用断言不足以证明滚动，真实浏览器/隔离数据库计数与后端保护测试共同验证边界。

最终复核：已查看 .cache/ux002-e2e-delivery/result-focus-390.png、clarification-1440.png、quest-target-1.png，草稿顶部与真实澄清可见、体验定位正确、原品牌与 UX-003 中文提示保留。完整浏览器最终通过包括 1440/390px 几何边界、正常 Tab、八页指南和减少动画；故障段真实执行。文档检查脚本 .cache/ux002_doccheck.py 已核对 294 个本地链接/锚点、28 个任务索引/详情、14 个 IDEA、6 项未完成 P1、16 个预期文件；git diff --check 与源码/测试 diff 复核通过。个人 wonder.db 前后 SHA-256 相同，未改业务后端/Schema/迁移/依赖；提交前 ls-remote 核对 main 仍为预期基线。

<a id="ux-002-star-reading-20261018"></a>

## 2026-10-18：UX-002 人工反馈修正——星星查看与编辑分离

### 基线、反馈和范围

本地 main / HEAD 与实际 fetch 后的 origin/main 均为 edfb3892082a6ebe375163d1b3fb49b90dffa8c8，工作区干净，作者为 YOLIIIIII <143058454+YOLIIIIII@users.noreply.github.com>。命令级代理 12450 在沙箱连接失败，正常权限 fetch 成功；不改全局配置，不覆盖未知修改。

2026-10-18 用户实际体验原话：“我都体验过了，你想了解的两个地方，第一点我觉得挺好的，切换很丝滑；但是第二点，我确实有点意料之外，我只是想看看而已。其余都不错。”记录为自动定位良好、整体衔接正面反馈，以及默认打开编辑表单的明确预期偏差；没有扩写为所有边界/键盘/390px 已由用户亲测。追加 IDEA-001，不新增重复想法。UX-002 继续修正并等待再体验，UX-001 保持 done，UX-003 的具体人工记录缺口独立保留。全部未完成项含 deferred 复评无排序或优先级变化，M2 与 6 项未完成 P1 保持，ROADMAP 无需改动，不开始 AGENT-001。

### 实际实现与操作边界

| 操作/数据 | 当前行为 | 写入边界 |
| --- | --- | --- |
| 保存后的查看、首页/档案 StarCard、轨道两端、探索来源 | 共用 selectedStar，默认只读 StarDetails + 现有 Modal；来源入口按 ID 读取，精确档案跳转仍清除过滤 | 查看仅 GET 或当前真实列表，不 POST/PUT/DELETE |
| 阅读详情 | 标题、类别/标签/状态，原文与描述独立展示，真实原因才显示；预计时间/预算/精力、来源及存在的时间 | null 显示尚未记录，不转为零；明确预算 0 显示 0 元，不猜原因 |
| 原文、长描述、链接 | 普通 React 文本，换行/任意长词可折行；Modal 可滚动；只有解析为 http/https 的 URL 可点击，其他来源仍安全文本 | 不注入 HTML，不抓网页，不新增 Schema |
| 编辑星星 | 明确点击才挂载原 StarEditor，保留现有允许字段与校验、状态归档 | 挂载和切换无请求 |
| 取消编辑 / 关闭 | 卸载未保存草稿；取消回阅读标题，关闭回原触发元素或跨页对应卡片 | 无保存/删除请求 |
| 保存成功 | PUT 返回的正式 Star 核对同一 id，展示服务端确认内容并更新卡片缓存，回阅读 | 单次既有 PUT；不以输入值或 notice 当作服务器结果 |
| 保存失败 | 保留编辑器、输入、错误与重试方式，不显示成功；取消仍可回原详情 | 不假称已保存；重试由用户触发 |
| 删除 / 归档 | 删除只在编辑中，沿用确认及后端引用保护；引用星星不可删但可改状态归档 | 保留原 DELETE/PUT，不由查看触发 |
| 异步详情读取 / 读写中关闭 | 点击时捕获 starOpener；保存响应用查看版本避免关闭后重新弹出；Modal Tab 循环包括新链接 | 不增加持久化状态或依赖 |

焦点：默认阅读聚焦 Modal 关闭按钮；进入编辑聚焦标题输入；取消/保存后聚焦详情标题（tabIndex=-1），普通 Tab 可进入链接和编辑按钮；关闭还原原入口，精确跨页沿用 StarCard DOM ID。Quest 的查看/编辑、UX-002 一次性结果定位/减少动画/失败重试/刷新待确认恢复、顶栏指南和首页双入口继续沿用，没有新工作流、真实模型或新数据库字段。

### 本轮实际检查

环境：Windows / PowerShell，已有 Python 3.12.15 / Node 22.23.3 与锁定依赖。npm 仍由项目 Node 执行 D:/Soft/Node/node_modules/npm/bin/npm-cli.js，PATH 优先项目 Node，缓存 .cache/npm。

| 检查 | 实际命令/环境 | 结果 |
| --- | --- | --- |
| 后端 pytest | `.venv/Scripts/python.exe -m pytest -q -rs --basetemp=.cache/ux002-star-reading-pytest`，conftest 强制 Mock/空 Key、逐例隔离 SQLite | passed：55 passed；skipped：本机缺 TEST_POSTGRES_URL，PG 1 项跳过；15.68s |
| Ruff | `.venv/Scripts/ruff.exe check backend evals`；`.venv/Scripts/ruff.exe format --check backend evals` | passed；21 files already formatted |
| 前端格式/lint/类型 | frontend 中 `npm run format:check`、`npm run lint`、`npm run typecheck` | passed；E2E 选择器最终修正后又核对格式/lint |
| Vitest | `npm run test` | passed：4 files、82 tests（App 31、App.results 39、components 10、api 2）；19.43s |
| build | `npm run build` | passed：tsc -b + Vite，1581 modules，3.59s |
| 本机 PG / Docker / 真实模型 | 服务/额度未具备且不在本轮新增范围 | PG skipped，其余 not run，不记通过 |
| 用户修正后的再次体验 | 本人尚未反馈修正版本 | not run，保留 UX-002 in_progress |

组件保留原 69 项并扩展为 82 项：默认阅读/无输入框/无删除、四类卡片和引用入口、精确 ID 查看、取消/关闭丢弃、服务端确认内容、0 元与归档、失败重试、删除保护、原文/描述独立、未知不当零、安全文本/非 http 链接，以及异步入口失焦后的焦点恢复。旧 69 项与旧 CI 不能当本轮重跑，以上为实际执行。

### 浏览器隔离、失败修复与重跑

Node 22 执行 frontend/e2e/smoke.mjs → verifyResults → verifyStarReading，base=http://127.0.0.1:5178，E2E_ALLOW_WRITE=true，E2E_INJECTED_FAILURE=true，PLAYWRIGHT_BROWSERS_PATH=项目/.cache/browsers。沿用隔离启动器的一次性 Mock timeout，仅对无敏感 UX002-E2E-FAIL- 文本故障注入，真实 failed/retry API 及新 run_id 回归继续执行，不调用真实模型。新的编辑失败由浏览器仅一次拦截 PUT 503 模拟，核对真实 GET 仍是旧值，重试才真实写入。

实际三份新库：首轮 D:/Projects/wonder-orbit/.cache/ux002-star-reading-20261018.db，修复重跑 .cache/ux002-star-reading-retry-20261018.db，最终 .cache/ux002-star-reading-final-20261018.db。被忽略的 .cache/ux002_star_reading_server.py 每次启动先断言新库不存在、解析路径在项目 .cache，核对应用实际 engine.url.database，再迁移；强制 Mock/空 Key，后端仅本机 8018。临时 Vite 5178 的 /api 显式代理 8018，浏览器开头实际 /api/stars 返回空列表。个人 wonder.db 只核对文件哈希，不读取业务内容；测试前 SHA-256 为 B449C756D6B762E52D0C76CC11C6788D7FEDCCE8BA7E938A929AD5B3DEE43AA9，结束后另行核对，不沿用上轮个人库哈希。

首轮组件 81 项、完整前端及后端通过；首轮浏览器原闭环通过，但新阅读入口关闭后的焦点断言失败。原因是异步读取时触发按钮被 busy 禁用，Modal 打开时原活动元素已丢失；修复为点击时捕获 starOpener、Modal 明确 returnFocusTo，跨页仍用卡片 fallback，保存时不覆盖原入口。补 1 个异步失焦组件回归后 82 项与 build 通过。第二轮新库已通过五类查看、双尺寸长文、链接 Tab、取消、保存失败/重试，但归档脚本 exact 标签查询未匹配含选项的状态控件，30s timeout，整轮不记通过；改用 role=combobox 和状态名称前缀定位，保留实际后端 archived 结果断言，再换新库完整重跑。第三轮全量 passed：原 UX-001/002/003 闭环、真实故障/重试/恢复、五类只读入口、1440/390px、长文与链接 Tab、取消/保存失败/重试/服务器最新内容、引用删除保护后归档，以及新手动星星明确编辑后成功删除；无 pageerror，未删除测试或降低断言。

实际查看最终 star-reading-1440.png 与 star-reading-390.png，原文和描述分区清楚、长文本可滚动、无横向溢出。视觉复核将新详情标题的键盘焦点纳入既有暖黄色规则；仅此 CSS 追加后 format/lint/build 再通过（4.20s），被忽略的只读预览脚本在同一隔离库两种宽度验证焦点色、无表单且零写请求，截图更新于 .cache/ux002-star-reading-e2e-final。没有据此声称用户已体验。

最终安全/范围复核：个人 wonder.db 前后 SHA-256 均为 B449C756D6B762E52D0C76CC11C6788D7FEDCCE8BA7E938A929AD5B3DEE43AA9，未向个人库写测试数据；临时前后端已停止。首轮/第二轮/最终产物分别位于 .cache/ux002-star-reading-e2e、ux002-star-reading-e2e-retry、ux002-star-reading-e2e-final，均保持忽略。.cache/ux002_star_reading_doccheck.py 实际检查 296 个本地 Markdown 链接/锚点、28 个任务索引/详情状态、14 个 IDEA ID、6 项未完成 P1 与 13 个预期变更文件，通过；git diff --check 与实现/测试/文档 diff 复核通过。仅改 App、components/样式、App.results/components 测试、smoke/results 浏览器，以及 README/CHANGELOG/IDEA_LOG/Backlog/VERIFICATION/PROJECT_GUIDE；无新增文件、后端/Schema/迁移/依赖、个人配置或临时产物混入。ROADMAP 阶段/顺序未变，未修改；提交前再次核对远程 main 仍为预期基线。

### 上一轮远程 CI 补记

本轮重新读取 [39126328074](https://github.com/YOLIIIIII/wonder-orbit/actions/runs/39126328074) 的实际 Job/日志，提交 edfb3892082a6ebe375163d1b3fb49b90dffa8c8。backend 117672117198、frontend 117672117360 均 completed/success；普通后端 55 passed / 1 skipped，独立 `uv run pytest backend/tests/test_postgres.py --override-ini addopts=` **1 passed in 0.13s**，前端为上一轮 69 passed。这是上一轮补记，不算本轮重跑，也不代表完整容器、PG 回滚/并发或真实模型已通过。本轮推送后的实际 CI 在最终汇报给出，后续迭代再补记，不为记录同次构建额外提交。

### 待本人再次体验与三问复盘

1. 保存后点“查看这颗星星”，应先读到详情，原文和描述是否清楚；其他卡片、轨道和探索引用应有同样预期。
2. 明确点“编辑星星”，修改后取消应不保存；保存后回阅读并显示新内容。删除仅在编辑中，已有引用的星星可归档。
3. 桌面与约 390px 看长文、来源链接和未知值是否自然；用关闭/Escape、编辑/取消及普通 Tab 体验焦点，原结果定位和 Quest 流程应继续顺畅。用户尚未报告的边界不代填人工通过。

- 为什么用户需要它？真实反馈是“只是想看看”，默认编辑造成意外；本轮把阅读作为查看入口的默认动作，修改由明确选择触发。
- 它在 AI Agent 系统中解决了什么问题？对齐阅读、修改和持久化意图，并清楚区分原文与结构化内容、未知与零；保留审批/API 安全边界，属于 UI/UX 与工作流展示改进，没有模型能力提升。
- 我们通过这次开发学到了什么？入口写“查看”就需要提供阅读界面；服务端返回记录才是保存后的展示依据。异步 busy 会影响真实浏览器焦点，JSDOM 不会自动重现全部行为，需要显式触发元素、组件回归与浏览器几何/键盘/写入检查共同验证。

<a id="agent-001-phase1-20261025"></a>

## 2026-10-25：UX-002 实际验收与 AGENT-001 第一阶段（仅离线）

### 范围、基线与阶段

来源：本轮用户完整任务书及转述的实际体验。开始时工作区/暂存区干净，分支 main，本地 HEAD 与预期 a455b17dcca8d6ed13055af83e4f51e3046b6150 一致。默认 Git 连接失败，原因是已有代理 127.0.0.1:7897 不可用；检测用户此前提供的 127.0.0.1:12450 可连接后，只在相关 Git 命令加 `-c http.proxy=http://127.0.0.1:12450`，实际 `ls-remote origin refs/heads/main` 返回同一 SHA。未修改全局代理或覆盖未知修改。

已读取 AGENTS、ROADMAP、Backlog、IDEA_LOG、VERIFICATION、PROJECT_GUIDE、README、CHANGELOG、evals 文档、config/model_adapter/workflow/tools/schemas、相关模型/审批测试、CI/.env.example/.gitignore/uv.lock。模型/运行器改动不涉及前端/Prompt/Schema/迁移/工作流权限/工具清单；未新增依赖，uv.lock 未改。

M2 UX-001 保留既有验收，UX-002 见下节收尾；UX-003 人工按示例提交记录仍缺，未关闭。M3 开始 AGENT-001 第一阶段接入准备，正式任务继续 in_progress；未进入真实 API/完整评测阶段。全部未完成项含 deferred 已复评，顺序/理由及剩余 P1 以 Backlog 为准；无新 P0 证据。

### UX-002 实际用户认可与上一轮 CI（非本轮重跑）

用户实际原话：“我体验了一下，感觉可以了，这个版本就比较清晰。我们来进行下一步吧。”核对 App 的只读 StarDetails 与显式 StarEditor 切换、components、App.results 测试及之前隔离浏览器证据，结合此次认可，满足 UX-002 当前范围验收。用户未报告亲测的全部异常、390px 与键盘边界不代填；自动化/历史浏览器和本人体验分开标记。IDEA-001 保留原话，Backlog 完成当前任务状态变更。

实际通过 GitHub 连接器复查 [上一轮 CI 39129060995](https://github.com/YOLIIIIII/wonder-orbit/actions/runs/39129060995)，关联提交 a455b17dcca8d6ed13055af83e4f51e3046b6150：backend Job 117680271393、frontend Job 117680271528 均 completed/success。读取日志确认普通后端 **55 passed / 1 skipped**、独立 PostgreSQL **1 passed in 0.17s**、前端 **82 passed**，以及迁移/schema、Ruff、前端格式/lint/typecheck/build 成功。这是 2026-10-18 上轮证据，本轮只是复查，不算本轮重跑；不证明 PG 回滚/并发、完整容器或真实模型通过。

### 实现与官方/锁版本核对

- 唯一新增设置 MODEL_PROVIDER，Literal 限定 openai-compatible / bailian，默认通用；原 Mock 默认及无 Key 日常回退保留。仅百炼 + qwen3.8-flash 传 extra_body.enable_thinking=false；不引入百炼 SDK、任意参数字典或额外 Host 设置。
- 适配器固定 `use_responses_api=False`，保持指定 tool_choice；拒绝普通文本、无调用、错误名称、多个调用，以及正常调用夹带 invalid_tool_calls。DTO 仍经 Pydantic，原文/来源覆盖与推测动机清除保留；数据库权限、审批二次约束、幂等和 Star 来源追溯仍沿原链路。
- last_usage 只白名单保留实际 SDK 的 input_tokens/output_tokens/total_tokens 非负整数，每次请求清空；无 usage 为 null，无估算。没有保存模型原始响应、headers 或隐藏推理。
- Live runner 不再强制 Settings(mock_mode=False)，需要显式 --allow-live，默认 --max-cases 1；本地预检 Key 非空/常见占位、非 Mock、模型名称、HTTPS /v1 URL（无凭据/查询串/fragment）、百炼北京专属域名/路径/示例替换、SDK retries=0。预检只判格式，不验证密钥有效性或实际地域权限。失败停止并非零退出，不补案例/升级模型；只处理公开 extraction，不导入 db/workflow 或审批。
- runner 报告记录实际案例数/模型/配置上限/失败类型/耗时/公开 DTO/SDK usage 或 null；未知异常只记 runner_error，不回显异常文本。报告 .cache/live-eval.json 被忽略且每轮覆盖，当前没有真实报告。正常 pytest、CI、lint、build、E2E 不运行 Live runner；入口测试使用 Fake Settings/Adapter，不是执行真实 --allow-live 命令。

实际安装及 uv.lock 相符：Python 3.12.15、langchain-openai **1.7.0**、langchain-core **1.6.9**、OpenAI **3.28.0**、httpx **0.28.1**；OpenAI 此版本用已有 httpx2 **2.13.1** 传输。读取本地 ChatOpenAI.bind_tools / _get_request_payload 实现：工具名转指定函数对象；max_tokens 转 max_completion_tokens。离线传输进一步验证最终 JSON 的 URL、model、工具列表、tool_choice、enable_thinking=false 顶层字段、max_completion_tokens=2048，没有 extra_body 外层或 max_tokens 残留；不只断言本地变量。

2026-10-25 实际浏览阿里云官方：[Function Calling](https://help.aliyun.com/zh/model-studio/qwen-function-calling)（指定函数与非思考配置示例）、[OpenAI 兼容](https://help.aliyun.com/zh/model-studio/compatibility-of-openai-with-dashscope)（北京专属域名/地域 Key）、[Chat 参数](https://help.aliyun.com/zh/model-studio/qwen-api-via-openai-chat-completions)（enable_thinking、max_completion_tokens 支持 Flash 3.5 及之后）、[Qwen3.8-Flash](https://help.aliyun.com/zh/model-studio/qwen3-8-flash)（型号/北京 Function Calling）。官方参数依据与本地序列化不代表服务已连通。

### 实际离线检查与失败修复

环境：Windows PowerShell，仓库 D:/Projects/wonder-orbit，已有 .venv，不安装/升级依赖。后端命令使用 `./.venv/Scripts/python.exe`。前端在 frontend，通过当前进程 PATH 前置 `.tools/node/node_modules/node/bin` 使用 **Node 22.23.3**；系统 Node 16 不用于测试，未修改系统配置。npm 旧版 CLI 的 global/local 配置弃用提示存在，但检查成功。

| 检查 | 本轮实际命令 | 结果与限制 |
| --- | --- | --- |
| 专项离线模型/runner | `./.venv/Scripts/python.exe -m pytest backend/tests/test_qwen_adapter.py backend/tests/test_live_runner.py -q -rs` | 修复后 **48 passed**；真实 SDK + 内存传输及 Fake，非 Live |
| 后端最终完整回归 | `./.venv/Scripts/python.exe -m pytest -q -rs` | **103 passed / 1 skipped in 3.96s**；新增 48 项，包含全部既有审批/约束/幂等回归 |
| Ruff | `./.venv/Scripts/python.exe -m ruff check backend evals`；`./.venv/Scripts/python.exe -m ruff format --check backend evals` | 最终 passed；23 files already formatted |
| 前端格式/lint/类型 | frontend 下 `npm run format:check`、`npm run lint`、`npm run typecheck` | passed，无前端源码改动 |
| 前端测试 | `npm test` | **4 files / 82 passed**，34.35s；含 UX-002 查看/编辑/恢复既有回归 |
| 前端构建 | `npm run build` | passed；tsc -b + Vite，1581 modules，构建 14.34s；不当作性能比较 |
| 本机 PostgreSQL | pytest 中 test_postgres.py | skipped，未配置独立服务；不操作现有数据库 |
| 新浏览器 E2E / 完整 Docker / PG 回滚与并发 | 本轮未启动这些命令 | not run；无 UI/数据库结构变更，本轮风险由 SDK 内存/API 隔离回归覆盖；保留历史浏览器证据，不冒充重跑 |
| 真实 Qwen / Key 验证 / 免费额度 / Token / 真实 collect/explore / 审批目标环境 | 无 | **全部 not run，用户明确禁止**；不执行 evals/run_live.py --allow-live |

首轮专项为 **44 passed / 1 error**：统一禁止 socket.connect 拦截了 Windows TestClient/asyncio 的 loopback socketpair 自唤醒，引发未完整创建事件循环的清理警告。修复只允许 127.0.0.1/::1 的事件循环本机连接，仍禁止 DNS/create_connection/外网 connect/connect_ex；模型 HTTP 全走内存 MockTransport。补 SDK timeout、explore 指定工具、来源/动机回归后 48 passed；后续完整回归无该错误/警告。

首轮 Ruff 因 conftest 在禁用 .env 后才导入应用，触发 5 处 E402；使用明确的文件级 noqa 并说明安全初始化必须先于 app.db/app.main。随后修改测试断言触发 1 个格式差异，实际 ruff format 修正再重跑 check/format/full pytest 全通过；没有删除测试或降低业务断言。

专项覆盖：Qwen 型号/北京测试 Base URL、非思考参数、实际指定工具结构与输出上限、正常 DTO、未知原因/时间/预算/精力 null、非 Qwen/通用服务不传专用参数；缺/错/多工具、坏 JSON、合法夹坏调用、非法/多余参数失败；模拟 SDK 429/503/timeout 分类且只有一次传输；usage 缺失不估算/不沿用；原文/来源/动机防推测。隔离 API 确认非法输出不创建 Star/Quest、正常生成也不入档、显式批准才写且重复批准仍只有一条。runner 测试覆盖缺授权、非法数量、缺 Key/Mock/模型/URL/地域/示例 Host/重试不足预检拒绝、默认单案例/显式上限/失败停跑/报告脱敏及异常分类；全部 Fake、公开测试文本与 tmp_path。

### 安全与未触碰范围

未读取、打印、复制或覆盖当前 .env，未使用真实 Key/Host，未访问百炼推理 endpoint 或验证凭据。测试 conftest 在 app 导入前将 Settings.model_config.env_file=None，空 Key/Mock/隔离 URL，关闭 LangSmith tracing。SDK 测试只使用占位凭据，不记录 Authorization；没有上传测试产物、个人兴趣或运行隐藏推理。

个人 wonder.db 仅做文件 SHA-256 前后对照（未以 SQLite/ORM 打开）：均为 **168DBA7DA4099D3818191ED62A748EDC71189355F2EBFDEF8A64AE52CAAA8D62**。测试仅 tmp_path 下 test.db 与 .cache/test-import.db 配置；没有在个人库插入 Star/Quest，没有迁移个人库。未连接 Codex Cloud、部署/发布、启动日常后端/浏览器、实施 EVAL-001/Embedding/检索重构/MCP/多 Agent。

实际 `git check-ignore` 验证 .env、.env.local、.env.secret、.cache/qwen-offline-test.json、wonder.db、wonder.db-wal 被忽略；`git ls-files '.env*' '*.db' '*.sqlite*' '*.log*'` 仅返回 .env.example，示例只含公开值/空 Key。.gitignore 已足够，本轮未制造忽略规则变更。文档链接/锚点、任务状态一致性、源码 diff/敏感内容/修改范围与 git diff --check 的最终结果在本节交付核对追加；真实 CI 以该提交实际运行记录为准，不先写成功。

### 本轮三问复盘

- 为什么用户需要它？现有 Mock 只能演示固定规则，下一步需要可控地试真实模型；提前处理协议差异与单案例/零重试边界，避免第一次尝试就误跑全量或暴露凭据。
- 它在 AI Agent 系统中解决了什么问题？本轮是模型适配协议、结构结果的信任边界与评测入口成本控制；模型提交参数，受控后端校验，用户批准正式写入。UX-002 属 UI/UX 意图与工作流展示，本轮兼容准备也不等于模型理解/推荐质量提升。
- 我们通过这次开发学到了什么？OpenAI 兼容不保证参数完全通用，必须看锁定框架的最终 JSON；指定 tool_choice 要与思考模式协调，且一个有效调用可能夹着坏调用。SDK 能返回的 usage 才是可追溯用量，缺失不能当零；离线成功不能替代真实鉴权、额度、语义效果或审批目标环境证据。Windows 事件循环的本机 socket 自唤醒应和真实 HTTP 网络区分。

下一项建议仅为：用户在本地自行确认被忽略的 Key/北京 Host/模型配置并另行授权首次一个 collect 的真实请求；本轮完成后停止，不自动继续。

交付前最终核对：`.cache/agent001_phase1_doccheck.py`（被忽略的本轮检查器，不导入应用）实际检查 **306 处本地 Markdown 链接/锚点、28 个任务索引/详情状态、14 个唯一 IDEA ID**，均通过；未完成 P1 实际为 UX-003、INFRA-001、INFRA-002、AGENT-001、EVAL-001。15 个变更文件均在预期清单；仅扫描可提交文件的疑似 Key 与北京 Host，未发现真实凭据或非示例 Host。`git diff --check` 通过；`.env.example` / 文档 / 适配器 / runner / 两个新测试 / conftest 为本轮实际改动，无 .env、个人数据、产物、依赖或迁移混入。提交/推送前再次核对远程 main 与开始基线一致；后续普通推送和本提交实际 CI 结果在最终交付消息提供，不把尚未运行的 CI 预写为成功。


### 首次普通推送与实际 CI 失败（保留证据）

主实现提交 **a3958d12106a378747d5b0af2cd301b4c64b1e80**，Author/Committer 均为指定 YOLIIIIII GitHub noreply。实际普通 `git -c http.proxy=http://127.0.0.1:12450 push origin main` 成功，远程 main 同 SHA，未 force/改写历史，工作区当时干净。

[本轮首次 CI 40177809670](https://github.com/YOLIIIIII/wonder-orbit/actions/runs/40177809670) 对应该提交，已实际读取 Job/日志：backend **121122202367 success**，迁移/schema/Ruff 成功，普通 **103 passed / 1 skipped in 2.93s**，独立 PostgreSQL **1 passed in 0.19s**；frontend **121122202476 failure**，格式/lint/类型通过、测试 **81 passed / 1 failed**，因此本次 frontend build 未执行，不能宣称整个 CI 成功。

失败为原有 App.results.test.tsx“多个候选各自使用 quest_id，导航不打开反馈也不重放审批”，第 402 行立即 toHaveFocus 观察到 body，而目标区域已渲染。源码中实际焦点由 busy 结束后的 useEffect 设置，idle 只等待处理中提示消失；这里存在观察时序窗口（源码/日志推断，不能凭一次本地通过断言所有环境稳定）。因此追加最小测试修正：仅将该断言改为 `await waitFor(() => expect(target).toHaveFocus())`，等待实际焦点到位，保留正确 ID、无弹窗、记录反馈按钮、两次审批及无反馈写入的所有断言；不改业务逻辑、不加固定 sleep、不删除断言或开启测试自动重试。UX-002 本人的验收保留，不把测试观察时序问题冒充新的功能交付。

修复后的实际本地重跑（Node 22.23.3，frontend）：再次执行 `npm run format:check`、`npm run lint`、`npm run typecheck`、`npm test`、`npm run build`，全部 passed；**82 passed / 4 files**，6.86s，Vite 1581 modules / 1.87s。不是只重跑失败案例。后端业务/测试/依赖自先前 103 passed 的版本后未改变，本次仅前端测试单行与文档，不冒称再次重跑后端。

追加修复后的范围核对：本轮相对原基线共 **16 个预期文件**（首实现 15 个，新增既有 frontend/src/App.results.test.tsx 单行等待修正），检查器按原基线至工作区核对，原始 Key/Host 扫描与 306 链接/28 任务/14 IDEA 一致性检查再次通过，git diff --check 通过。修复另作普通后续提交，不 amend/force，不把第一次失败改写成成功。后续提交/普通推送/CI 终态在最终报告给出，等待成功后才作交付结论。

<a id="agent-001-workflow-20261025"></a>

## 2026-10-25：AGENT-001 第二阶段工作流验证

### 用户已报告的 collect-only 证据（非本轮重跑）

来源为本轮用户附件：本人执行 `evals/run_live.py --allow-live --max-cases 1`，qwen3.8-flash，1 case，schema_valid，无错误，input_tokens=1037、output_tokens=223、total_tokens=1260、elapsed_ms=4860；用户观察免费额度 1M→998.74K。这是用户报告的实际结果，本轮不重跑该脚本，不冒称亲自联网复核。它只证明直接适配器 collect，不证明 FastAPI/LangGraph、explore/约束或审批链路。

上一轮最终提交 0e5846e78622748305263d96bc9d10b0819104a4 的 [CI 40178061446](https://github.com/YOLIIIIII/wonder-orbit/actions/runs/40178061446) 已于上一轮实际核对成功：backend 103 passed / 1 skipped，独立 PG 1 passed，frontend 82 passed/build；这是上一轮远程证据，不属于本轮重跑。前一失败运行及焦点断言修正保留在上节。

### 本轮范围与开发前检查

用户授权本轮最多两次真实调用（collect/explore 各一次），失败/超时同样占次数；禁止重试/探针/批量/换模型/完整 EVAL/Embedding/MCP/多 Agent/部署。真实凭据只允许既有 Settings 运行时读取，不浏览或输出 .env，不调整模型请求代理。补充要求：提交前核对 .env 忽略、跟踪和暂存区敏感信息；疑似泄露停止推送。文档只追加本项目工程/实证，保留历史，不再扩写通用密钥知识。

开始工作区干净，分支 main；本地 HEAD 和通过临时 Git 代理 ls-remote 得到的远程 main 均为预期 0e5846e78622748305263d96bc9d10b0819104a4。仓库 local 姓名/邮箱符合指定身份。已按约定核对要求的文档、config/model_adapter/workflow/tools/main/schemas/db/retrieval、迁移、模型/审批测试、run_live/cases、示例/忽略规则。未浏览私有 .env 内容或历史私人业务数据。

### 安全入口与离线实现证据

新增 evals/run_workflow_live.py：缺 --allow-live 在 Settings 前拒绝；显式授权后固定百炼 qwen3.8-flash、非 Mock、零 SDK 重试并复用 validate_live_config。通过进程内 TestClient 调用原 API/图/工具，未启动网络服务。适配器 request 和实际 bind_tools.invoke 双重限制 collect→explore 各一次，invoke 前原子更新尝试报告，失败不补跑。没有生产 Schema/表/Prompt/权限或依赖变更。

临时库仅新建于仓库 .cache，拒绝复用文件/越界/符号链接，核验 app.db.engine 及 SessionLocal 实际绑定同一 SQLite 文件；调用既有 Alembic upgrade head，确认迁移版本与 Star/Quest/Reflection 初始零记录，任何异常均在模型前停止。临时环境、函数/工厂绑定在退出时恢复；个人 wonder.db 只做前后文件哈希。报告只保留公开测试文本/经校验 DTO、节点/工具事件、审批计数/ID、实际 usage/耗时，剔除真实 Key/Host，不保存原始服务错误或隐藏推理；日志/tracing 在专用运行期间禁用。测试批准明确标注 isolated_test_simulation，不冒充用户本人操作。

新增 test_workflow_live_runner.py 使用 Fake Chat + 实际 API/图/迁移，禁止 DNS/HTTP 连接，仅允许 Windows 事件循环 loopback 自唤醒；不读 .env，个人库 hash 函数在单元测试中替换为空值。覆盖完整双场景、零次拒绝/错误参数、实际 engine 错绑、旧库/非零初始库、调用顺序/第三次阻止、失败占额度/不补跑、错误/多个/缺工具、非法结构/未知字段编造、无候选/预算未知/错误引用/时间/精力/步骤约束拒绝、报告脱敏及环境恢复；既有 pytest 继续覆盖未批准工具/拒绝决策/异常分类/审计和幂等。

首轮新增专项 25 passed，出现 14 条已有 Alembic prepend_sys_path 路径分隔方式弃用提示；专用入口在其 Config 对象明确 path_separator=os 后复验消除提示，不改生产 alembic.ini。初始 Ruff 因 ROOT 赋值位于路径设置与应用导入之前触发 E402，移动 ROOT 定义到导入之后修正；未绕过规则。随后补 explore 超时停跑案例及实际节点/工具检查，最终命令与结果在下文追加。


### 本轮真实执行：一次 collect，严格语义检查失败后停止

所有必要离线测试通过后，实际只执行 **一次** `./.venv/Scripts/python.exe evals/run_workflow_live.py --allow-live`。没有执行旧 collect-only runner，没有模型探针、重试、余额 API 或第二次请求。进程退出码 1，脱敏报告 `.cache/qwen-workflow-hwngib7z/report.json`，实际库 `.cache/qwen-workflow-hwngib7z/workflow.db`；均被忽略且保留在本机。

实际配置：provider=bailian、model=qwen3.8-flash、北京专属地址（不记录完整 Host）、OpenAI 兼容 Chat Completions、指定 create_star_draft、enable_thinking=false、SDK max_retries=0、max_completion_tokens=2048、timeout=30s。凭据只由该进程 Settings 读取，未人工浏览、打印、复制 .env 或 Key；模型网络配置未改道。库在请求前已实际核验 app.db.engine/SessionLocal、Alembic 0001 和三项零计数，没有连接个人库。

| 项目 | 本轮真实结果 |
| --- | --- |
| 实际模型请求数 | **1 / 上限 2**，collect 一次，explore 未请求 |
| Tool Calling | 返回唯一 create_star_draft，无 invalid_tool_calls，DraftResult/Pydantic 通过 |
| Token（SDK 实际） | input=**1038**、output=**207**、total=**1245**；非估算，免费余额未查询 |
| 耗时 | 模型 invoke **10119ms**；API **10483ms**；AgentRun **10456ms**，测量边界不同 |
| API/Run | POST 201；run_id=**9129741a-5198-4726-8ad4-9617f13655b8**；mode=live、model_name=qwen3.8-flash、status=awaiting_decision、error_type=null |
| 节点 | understand_request → extract_star_draft → await_user_decision 均 succeeded |
| 工具 | create_star_draft succeeded；没有写工具或审批节点 |
| 公开原文 | 我一直想了解深海生物为什么会发光，想找时间记录三个感兴趣的问题。 |
| 原文与未知数值 | original_text 正确保留，source_type=paste、reference=null；estimated_minutes/budget/energy 均 null |
| 严格语义失败 | interest_reason 返回“**一直想了解深海生物为什么会发光**”，不是 null；runner 报 **collect_unknown_fields**，在测试批准前停止 |
| 正式记录 | 初始和停止后只读核对均 **Star=0、Quest=0、Reflection=0**；只存在 1 条待确认 AgentRun，无正式 star_id/quest_id |
| 场景 A 审批/幂等 | **not run**，严格语义检查未通过，不自动批准不合格草稿 |
| 场景 B 检索/图/候选/约束/审批/关联 | **not run**，A 未通过，因此不消耗第二次请求，不制造 Star 或候选 |

精确区分：服务/工具协议、结构和图的生成部分成功，**本轮整个 collect 验收及真实工作流闭环失败**。该 reason 是原文主题的逐字片段，并非新编造的外部个人经历；但本场景未明确给出“为什么感兴趣”，不能将“想了解什么”当作动机事实。现有 adapter 只清除不在原文中的 reason，子串条件不足以判定字段语义。本轮未弱化 null 检查、改 Prompt、替换该输出、批准它或用剩余次数重跑。后续需要独立决策如何区分主题与明确兴趣动机，离线回归优先；本轮没有宣称模型兼容故障或审批链已实际通过。

另观察到 category=未分类、tags=[]、description 为空，missing_fields 包含 available_minutes/budget 等请求字段名称，提问要求分类/标签/时间/精力。这些是当前公开响应的质量观察，不是额外业务验收通过或本轮已修复能力，不据单样本给质量统计。完整公开 DTO 保存在忽略报告中；文档只节选与失败有关的字段，不写隐藏推理/服务 headers。

进程返回后，只用 `sqlite3` 的 **mode=ro** 打开明确的隔离库，`PRAGMA database_list` 对照实际路径，查询三类正式记录和 AgentRun，核对上述零计数/运行状态；在忽略报告追加 post_stop_read_only_audit（additional_model_calls=0）。没有重启 Live runner、审批、改动测试数据或触及个人库。个人 wonder.db 只文件哈希：执行前后与只读审计后均 **168DBA7DA4099D3818191ED62A748EDC71189355F2EBFDEF8A64AE52CAAA8D62**；环境恢复检查 true。

基于本次失败，仅完善专用 runner 的异常退出计数落盘，并增加“原文主题复述为 reason”的离线回归；不修改生产适配层/Prompt/Schema。修改后的入口未再真实执行，因此不能把该新计数分支说成在本次 Live 已验证；本次正式计数证据来自上述只读审计。AGENT-001 保持 in_progress，EVAL-001、INFRA-001/002 不关闭。

### 本轮最终工程检查与复盘

环境为 Windows PowerShell / Python 3.12.15，已有 .venv；前端在 frontend 中临时 PATH 前置仓库 Node **22.23.3**，不改系统配置、不升级/新增依赖。后端命令均以 `./.venv/Scripts/python.exe` 执行；测试层禁用 .env/真实 Key/tracing，新增 runner 测试均为 Fake，不是再次真实运行。

| 检查 | 实际命令 | 本轮结果 |
| --- | --- | --- |
| 后端完整回归（含新增 28 项保护） | `./.venv/Scripts/python.exe -m pytest -q -rs` | 最终 **131 passed / 1 skipped in 16.53s**；本机无独立 PG，test_postgres skipped；包含本次主题/动机原文片段回归和失败退出计数 |
| Ruff | `./.venv/Scripts/python.exe -m ruff check backend evals`；`./.venv/Scripts/python.exe -m ruff format --check backend evals` | passed，25 files already formatted |
| 前端格式/lint/类型 | `npm run format:check`、`npm run lint`、`npm run typecheck` | passed，前端文件未改 |
| Vitest | `npm test` | **4 files / 82 passed**，55.83s；不作性能比较 |
| build | `npm run build` | passed，tsc -b + Vite，1581 modules / 15.99s |
| 真实工作流 runner | `./.venv/Scripts/python.exe evals/run_workflow_live.py --allow-live`（只执行一次） | **failed / 1 invoke**：工具/结构/图生成通过、collect_unknown_fields；不是真实闭环成功 |
| 停止后隔离库审计 | `.cache/qwen-workflow-hwngib7z/workflow.db`，sqlite mode=ro + PRAGMA 路径核对 | passed，正式三类记录零，1 awaiting_decision AgentRun，新增模型调用 0 |
| 真实 explore/审批/幂等/引用约束 | 未执行 | **not run**；collect 未满足严格语义，按授权边界停止，不补跑 |
| 真实 429/timeout/服务不可用 | 未人为制造 | **not run**；异常由 Fake/内存传输和失败审计离线回归，不额外耗 Token |
| 完整浏览器 E2E / Docker / PG 回滚并发 / EVAL 基线 | 未执行 | **not run**，不在本轮范围；CI 独立 PG 与本机缺服务分开记录 |

未启动公网或日常后端服务、未读取私人兴趣数据、未执行旧 collect-only runner、余额探针、自动重试、模型切换或额外 Live 请求，未连接 Codex Cloud/部署。个人库只哈希，.env 只由真实运行 Settings 使用，未浏览/打印/复制/修改；所有真实业务测试原本只允许进入新隔离库，本轮在批准前停止所以没有正式业务写入。

- 为什么用户需要这次改动／真实 Agent 工作流？直接适配器的 schema_valid 不能证明应用的图/审批安全与字段含义；专用入口把真实返回放进原工作流，能在正式写入前发现语义问题并留下可复核结果。
- 它在 AI Agent 系统中解决了什么问题／哪些边界取得实证？本轮实际取得 API→understand_request→extract_star_draft/create_star_draft→await_user_decision、指定唯一工具/Pydantic、未知数值空值、来源保留和批准前正式零记录证据；真实审批/explore 没有实证，Fake 的完整路径与真模型证据明确分开。
- 我们通过这次开发学到了什么？结构合法与字段语义正确是两层验证。兴趣主题的原文子串仍可能被填成“原因”；仅防止新增原文之外的内容并不保证字段语义。严格验收在批准前停下，比把剩余调用额度用来凑成功更能保护可信证据。没有据此宣称通用模型效果提升或兼容服务不可用。

当前 M3 仍为 AGENT-001 真实工作流验收中，无完整闭环结论；剩余 P1 五项/无新增已证实 P0 见 Backlog。下一项建议是针对“兴趣主题／明确动机”的离线对照与最小防护决策，另获授权后再采真实审批/explore 证据；本轮交付结束即停止，不启动 EVAL-001。

### 提交前文档、范围与暂存区安全核对

实际 `.cache/agent001_workflow_doccheck.py` 检查 **313 个本地 Markdown 链接/锚点、28 个任务索引/详情状态**，全部通过；相对基线仅 10 个预期文件改变（两个新 runner/测试文件及八个文档），无生产逻辑、依赖、Schema、迁移、前端或私人配置变化。`git diff --check` 与暂存区检查通过，远程 main 在提交前仍是预期 0e5846e78622748305263d96bc9d10b0819104a4。

按用户补充要求，在 commit/push 前实际执行 `git check-ignore --quiet .env`（成功）与 Git 跟踪文件名检查：.env 被忽略且未跟踪，未发现被跟踪的私人 .env 变体。只读取 Git 暂存区十个文件的版本进行 Key 签名、Authorization 凭据、私人北京 Host、非空示例 Key、私人/产物文件名检查；没有读取私人 .env。初次自检把 evals/README.md 的空 MODEL_API_KEY= 误判，已停止提交/推送并调查；逐行检查仅输出 value_empty=true，确认是正则 \s 跨行匹配下一项配置而非泄露，改为仅匹配行内空白后重新全量扫描，疑似敏感命中 **0**。未隐藏真实发现、未输出匹配值，也未以忽略规则绕过检查。安全扫描汇总在被忽略的 .cache/agent001_workflow_staged_safety.json；其结果不包含真实 Key/Host/headers。再次暂存文档后重扫通过才执行普通提交/推送；任何新疑似泄露仍须停止。提交、推送和实际 CI 结果在最终交付报告提供，不预先把 CI 记为通过。

<a id="agent-001-reason-20261025"></a>

## 2026-10-25：AGENT-001 兴趣主题与明确动机的离线语义修正

### 范围、基线与既有证据

来源：用户本轮明确字段契约和最小修正任务书。本轮 **实际 Live 请求数 0**；未运行 run_workflow_live.py --allow-live、collect-only runner、任何模型/密钥探针，不使用此前未消耗次数。所有模型响应是 Fake 或真实 SDK 的内存传输，未读取或修改私人 .env；个人 wonder.db 只做文件哈希，测试只用隔离临时库。

开始时工作区/暂存区干净，main、本地 HEAD 和远程 ls-remote 均为预期 **a9bfe7885b4b9c24e016700345fd7099ad25654e**。Git 仅对相关命令临时使用既有 127.0.0.1:12450 代理，没有修改全局配置。已按 AGENTS 核对 ROADMAP/Backlog/IDEA/历史 VERIFICATION/CHANGELOG、model_adapter/schemas/workflow/tools、API 决策落库位置、两个适配/runner 测试、run_workflow_live 与案例。重审未完成任务及 deferred，仍在 M3 AGENT-001 范围内，无新阶段/优先级调整，ROADMAP 保留历史而不机械改写。

上一轮真实 collect 的 **1245 Token / collect_unknown_fields** 是历史结果，不算本轮消耗或重跑。已通过 GitHub 连接器复查 [CI 40185466889](https://github.com/YOLIIIIII/wonder-orbit/actions/runs/40185466889)，head_sha 为上述基线，completed/success；其 131 后端/82 前端/独立 PG 成功是上一轮证据，不冒充本轮测试。

### 根因、实现与字段边界

真正根因有两层：旧 Prompt 仅说“兴趣原因仅在原文明确提供时提取”，没有明确区分兴趣对象与个人动机；Pydantic 检查结构/类型，旧 adapter 只要求 reason 是原文子串，不能证明该子串回答了“为什么产生兴趣”。因此“想了解深海生物为什么发光”这个主题复述会被保留，虽非原文外编造，也不满足动机字段契约。

最小实现仅改 model_adapter.py：

1. 给 create_star_draft 的 SystemMessage 追加字段提示，说明个人动机的正例、主题/问题/活动/时间/科学因果/否定的反例与 null 规则。generate_quest_proposal 不收到此追加；既有室内文字探索限制、工具定义/指定名称、唯一调用/Pydantic 与错误分类不变。
2. 在 Pydantic 后、原文/来源覆盖之后调用 explicit_interest_reason。先保留原文子串要求，再要求模型原因完整对应同一句明确个人因果句的原因片段。有限支持 `我喜欢/好奇/对…感兴趣，因为/由于…`、`因为/由于…，所以/因此我…`、`…让我/使我对…产生兴趣`，可带列明的少量程度词。排除主题/目标式原因、否定/不确定/引述、原文外或改写证据；不自动编写新原因。保留的字符串仍来自原文。
3. 只规范 interest_reason 的 missing_fields：未知时出现一次，已知时移除；其他缺失字段名称/顺序、questions、category/tags/description、时间/预算/精力均保持原结果，不借此清理全部提取质量。

这是保守的小型句式规则，不是通用中文理解。复杂/跨句/隐含动机、改写文本、包含引号或否定的真实原因可能被漏掉；片段不完整也优先 null。用户仍可在原有草稿编辑中明确填写原因。没有增加第二个 LLM、联网校验器、模型成本、依赖、数据库字段或迁移。

字段链为：指定工具返回→Pydantic→adapter.draft 原文来源覆盖/原因标准化/该字段缺失信息→ToolRegistry 再验 DTO→AgentRun.state 待确认；正式 Star 仍只由原 decision API 在明确批准后写入。手动输入和用户编辑值仍走原 Schema/审批，不用该模型提取规则重新推断用户直接填写的动机。**正式 API/Schema/审批协议未变**，来源/真实 Star 引用/约束/幂等、Qwen 非思考和 Live runner 的调用上限/隔离检查均未改。

### 公开对照、类型与模拟工作流

新增 evals/interest_reason_cases.json（explicit-personal-motivation-v1），**30 个公开回归对照**，不是 EVAL-001 完整评测集或模型效果统计。包含用户十类要求及少量句式/证据边界；历史真实输入和错误 reason 不变，期望仍 null，未硬编码某个主题的生产答案。

| 输入/模型原因类别 | 期望与实际离线结果 |
| --- | --- |
| 深海为什么发光、宇宙起源、历史原文主题复述 | null，并补 interest_reason 缺失状态 |
| 我喜欢天文，因为小时候看过星空纪录片 | 保留“小时候看过星空纪录片”（或原文中的因果前缀版本） |
| 因为纪录片所以我对天文感兴趣；纪录片让我对天文产生兴趣 | 保留明确的纪录片经历原因 |
| 我之所以喜欢园艺，是因为外婆教过我照料花草；音乐让我心情平静的明确因果表达 | 保留原文明说的经历/感受 |
| 光合作用使植物生长、否定赚钱原因、不要猜测、计划完成活动/投入时间 | null，不把科学原因/否定/目标当个人动机 |
| 原文外经历、只取主题碎片、别人引述、不确定、跨句隐含或改写原因 | 保守 null，不补造事实 |
| 空/空白字符串、null、字段缺失 | null；不会因默认值变为已知原因 |
| 数字或对象类型 | invalid_model_output；保留 Pydantic 严格失败，不转成字符串 |

对照通过实际 ChatOpenAI/LangChain/OpenAI SDK + 内存 MockTransport，检查适配器最终 DTO/missing_fields，而不是只测正则或修改本地变量。每个合法对照还断言其他结构化字段、原文/来源和提问不变；专测 collect 提示范围、Mock 原行为、缺失状态增补/去重/移除。

两处隔离 API/实际 LangGraph 回归（分别为 SDK 内存和 Fake Chat）重放相同历史错误 reason，最终 draft.interest_reason=None，数值/精力未知仍 null，Run 仍 live 配置标签/awaiting_decision，批准前 Star/Quest 为空、decisions={}，只发生一次 Fake/内存 invoke，没有发送审批或 explore。live 标签是测试配置，不能据此称联网成功。

旧 runner 测试的 topic_as_reason 曾断言其触发失败；本轮将这一单项迁为明确的“清空原因且批准前零记录”回归，保留公开原文/错误输出/null 期望和 runner 原 unknown_fields 条件，没有删除语义要求或放宽 runner。其他工具/非法结构/预算等未知信息编造仍要求失败，完整既有 Fake 双场景/上限/隔离/审批回归继续运行，不是实际模型操作。

### 本轮实际检查

环境：Windows PowerShell，已有 Python 3.12.15/.venv 与 Node **22.23.3**；前端当前进程 PATH 前置项目 Node，无安装/升级。测试 conftest 在应用导入前禁用 .env、空 Key/Mock 与 tracing；SDK 专项禁止 DNS/HTTP，仅允许 Windows 事件循环本机自唤醒，响应全在内存。

| 检查 | 实际命令 | 本轮结果 |
| --- | --- | --- |
| 首轮专项 | `./.venv/Scripts/python.exe -m pytest backend/tests/test_qwen_adapter.py backend/tests/test_workflow_live_runner.py -q -rs` | **78 passed in 7.46s**；后续再增 2 个对照/2 个 Mock 检查，最终包含于下行完整回归 |
| 后端完整 | `./.venv/Scripts/python.exe -m pytest -q -rs` | **165 passed / 1 skipped in 14.90s**；PG 因本机无 TEST_POSTGRES_URL 跳过，不是 PG 通过 |
| Ruff | `./.venv/Scripts/python.exe -m ruff check backend evals`；`./.venv/Scripts/python.exe -m ruff format --check backend evals` | passed；25 files already formatted |
| 前端格式/lint/类型 | frontend 下 `npm run format:check`、`npm run lint`、`npm run typecheck` | passed；前端源码未修改 |
| 前端单测 | `npm test` | **4 files / 82 passed**，16.80s |
| 前端构建 | `npm run build` | passed，tsc -b + Vite，1581 modules / 2.03s；不作性能比较 |
| 真实模型/真实审批/真实 explore | 无命令 | **全部 not run，本轮实际请求 0**，不使用前轮剩余次数 |
| 新浏览器 E2E / Docker / PG 回滚并发 / 完整 EVAL | 未执行 | **not run**；本轮字段协议风险由 SDK 内存、隔离 API/图与全量回归覆盖，无 UI/DB/部署变更 |

本轮无失败测试，代码仅做实际 Ruff format 后检查通过，没有更改案例期望凑成功。没有新增依赖或评测框架，原 run_workflow_live.py 与 cases.json 的 guard/输入没有改变。个人 wonder.db 本轮仅文件 SHA-256 对照，未以 SQL/ORM 打开；安全/范围/暂存区检查在交付前追加，不读取 .env 内容。

### 其他质量观察与三问复盘

前次 category=未分类、tags=[]、description 为空是 Schema 合法默认，不等于整理质量充分；可能影响分类/标签查找或摘要展示，但原文仍保留，不能断言检索失效。其他 missing_fields 名称可能降低补充信息引导准确性。本轮不改这些内容，仅在既有 EVAL-001 记录候选观察，分别评价结构合法、字段语义可信、内容整理质量、产品可用性；EVAL-001 仍未正式开展，不建立虚构效果基线。

- 为什么用户需要这次改动？避免把“对什么好奇”显示或经批准保存成“为什么好奇”，同时让草稿明确暴露仍未知的原因，减少用户被看似有依据的字段误导。
- 它在 AI Agent 系统中解决了什么问题？在模型结构输出与待确认草稿之间增加字段级文本证据和语义边界；Prompt 引导生成、确定性规则保守守门、审批控制正式副作用，三者各有职责。不是 UI 文案优化或已证明的模型效果提升。
- 我们通过这次开发学到了什么？原文一致只能证明文本来源，不能证明字段角色；Pydantic 合法也不等于语义可信。对不确定个人事实选择 null 会漏掉一些隐含动机，但比自动补全事实更符合本项目契约，缺失字段也必须与规范化后的 DTO 同步。

AGENT-001 继续 in_progress，M3 真实工作流验收未完成；UX-001/002 与 UX-003 人工记录边界保留，剩余 P1 仍 UX-003、INFRA-001、INFRA-002、AGENT-001、EVAL-001，无新增已证实 P0。下一项仅建议在另获明确授权后验证修正后的真实 collect/审批/explore；本轮结束即停止，不执行该建议。

交付前最终核对：`.cache/agent001_reason_doccheck.py` 实际检查 **319 处本地 Markdown 链接/锚点、28 项任务索引/详情、30 个唯一对照 ID 与历史输入/错误 reason/null 期望**，全部通过；相对基线仅 **11 个预期文件**。git diff --check 和已暂存 diff 检查通过；schemas/workflow/tools/main/config、两个 Live runner、原 cases.json、前端、依赖/锁、忽略规则、迁移和 ROADMAP 均未改，未覆盖未知工作区修改。

个人 wonder.db 开始及结束 SHA-256 均为 **168DBA7DA4099D3818191ED62A748EDC71189355F2EBFDEF8A64AE52CAAA8D62**，未读取业务内容。提交前再次实际核验 .env 被 Git 忽略、未被跟踪且无私人 .env 变体被跟踪；仅扫描暂存区 11 个源码/测试/公开夹具/文档文件，Key 签名、Authorization 值、私人北京 Host、非空配置/私人文件检查均未发现疑似命中。没有读取/打印 .env；扫描汇总在被忽略的 .cache/agent001_reason_staged_safety.json。远程 main 提交前仍为预期 a9bfe7885b4b9c24e016700345fd7099ad25654e；文档补记再次暂存/扫描通过后，才按授权执行普通提交/推送。提交与实际 CI 终态在最终报告提供，不预写 CI 成功。


<a id="agent-001-live-recheck-20261101"></a>

## 2026-11-01：AGENT-001 最新语义代码真实 Collect → Explore 复验

### 基线、授权与执行前保护

用户本轮明确授权最多两次 Qwen3.8-Flash 请求（collect/explore 各一次），失败/超时也计数，禁止重试、探针、旧 runner、批量、换模型或其他云服务。本轮只执行一次现有 `./.venv/Scripts/python.exe evals/run_workflow_live.py --allow-live`，不修改源码、Prompt、固定输入、验收条件或保护规则。

开始工作区/暂存区干净，main、本地和通过 Git 临时代理 `-c http.proxy=http://127.0.0.1:12450 ls-remote origin refs/heads/main` 得到的远程均为预期 **8f940efe9158c1e406c558e519b4eb293491fc54**。读取 AGENTS、ROADMAP、Backlog、IDEA-005、最新 VERIFICATION 与相关源码；确认 draft 使用 explicit_interest_reason，unknown_fields 仍要求动机/时间/预算/精力全 null，collect 原文未改，双层 request/invoke 上限、零重试、失败停跑、路径/engine/SessionLocal/Alembic/零记录检查仍有效。.env 实际 check-ignore 成功且 ls-files 无跟踪，未浏览或输出明文。Key 仅该 runner 的 Settings 在运行时使用。

实际离线预检：`./.venv/Scripts/python.exe -m ruff check backend evals`、`./.venv/Scripts/python.exe -m ruff format --check backend evals` **passed / 25 files already formatted**；`./.venv/Scripts/python.exe -m pytest -q -rs` **165 passed / 1 skipped in 15.45s**，包含 30 项动机公开对照、历史错误清空、明确原因保留、missing_fields、真实 SDK 内存/Fake API/图、调用上限/失败占次数/停跑/无重试及库隔离回归。PG 因本机无 TEST_POSTGRES_URL skipped，不冒称通过。

本轮无源码/依赖变更，按用户范围不机械重跑前端 format/lint/typecheck/Vitest/build、浏览器 E2E 或完整应用全套环境；这些本机检查本轮 **not run**。上一轮 82 前端等记录仍是历史，推送触发的新 CI 另在最终报告核对，不用配置存在证明通过。

### 唯一一次 Live 执行与数据库核验

实际退出码 **0**、status=passed、adapter_requests=2、invoke=2。provider=bailian、model=qwen3.8-flash、北京地域（完整私人 Host 不记录）、Chat Completions、enable_thinking=false、max_retries=0、max_completion_tokens=2048、timeout=30s。没有额外请求、重试、余额查询、请求代理改道或其他云服务，免费额度扣减未查询/估算。

新库 `.cache/qwen-workflow-ck3r1ink/workflow.db`：请求前实际核验不存在/路径在项目 .cache、app.db.engine 与 SessionLocal 绑定同一文件，既有 Alembic upgrade head 版本 **0001**，Star/Quest/Reflection 初始全零。报告 `.cache/qwen-workflow-ck3r1ink/report.json` 保留公开 DTO/节点/工具/计数和 SDK usage，无 Key/Authorization/私人 Host/隐藏推理，均被忽略不提交。报告 SHA-256：**107b1e8ce5732b406831d43b1d875890438adf60ef201c8b00a6584f19e3d4c8**。

| 场景 | input/output/total Token（SDK 实际） | invoke / API / AgentRun 耗时 ms | 结果 |
| --- | --- | --- | --- |
| collect | 1178 / 160 / 1338 | 4136 / 4429 / 4408 | passed |
| explore | 1219 / 312 / 1531 | 4569 / 4688 / 4670 | passed |
| 合计 | **2397 / 472 / 2869** | 各测量边界不同，不作为性能基准 | 两次上限内，无失败 |

collect run_id=**41e24644-27ec-4097-b83d-bc7981ce869d**。真实模型原始工具参数中 interest_reason 就是 null，adapter 后仍 null；missing_fields=[interest_reason] 一致。历史公开原文与 paste/null 来源保留，estimated_minutes/estimated_budget/energy_level 均 null；唯一 create_star_draft、无 invalid_tool_calls、DraftResult/Pydantic 通过，API 201、mode=live、awaiting_decision。节点 understand_request→extract_star_draft→await_user_decision 与 create_star_draft 工具全部 succeeded，批准后 persist_approved_result succeeded。

explore run_id=**83200791-e774-47a3-8dc7-8d15f17dc7f4**。先只读检索确认命中刚创建的真实测试 Star，再实际图内检索/详情/偏好、唯一 generate_quest_proposal、ProposalResult/Pydantic、validate_quest_proposal 全部通过。节点 understand_request→retrieve_related_stars→load_preferences→generate_suggestions→validate_suggestions→await_user_decision；工具 search_stars、get_star_details、get_user_preferences、generate_quest_proposal、validate_quest_proposal 全部 succeeded。批准时再次读取偏好/校验约束，persist_approved_quest 与 persist_approved_result succeeded。

| 实际计数检查点 | Star | Quest | Reflection |
| --- | --- | --- | --- |
| 初始 / collect 批准前 | 0 | 0 | 0 |
| collect 批准 / 重复同一批准 | 1 | 0 | 0 |
| explore 批准前 | 1 | 0 | 0 |
| explore 批准 / 重复同一批准 / 退出 | 1 | 1 | 0 |

模拟测试决定 actor=isolated_test_simulation，均通过原 decision API，**不是用户本人审批**。Star ID=**d5c5fdad-e16d-4f3b-8e00-0019e5208c6c**；Quest ID=**afe9fdfe-756b-47f1-9c0b-f38cb962b68c**。两个场景重复相同决定返回相同结果/ID且计数不变，Quest 只关联该 Star，未写 Reflection、未声称用户已完成体验。

运行后仅以 sqlite mode=ro 打开这个明确隔离库，PRAGMA database_list 再核对实际路径，确认三类计数 1/1/0、QuestStar 一对正确 ID、两个 AgentRun 最终 decided 且各只有一个决定。独立只读审计保存在 `.cache/qwen-workflow-ck3r1ink/read-only-audit.json`，没有新增模型调用或修改业务数据。

### 实际公开结构化输出（仅测试数据）

以下为报告中模型通过 Pydantic 的公开输出，不含隐藏推理或 headers。collect 最终状态另由 adapter 再校验，此次原因本来就是 null：

```json
{
  "collect": {
    "draft": {
      "title": "深海生物发光",
      "original_text": "我一直想了解深海生物为什么会发光，想找时间记录三个感兴趣的问题。",
      "description": "用户希望了解深海生物发光的原因，并计划记录三个感兴趣的问题。",
      "category": "未分类",
      "tags": [
        "深海生物",
        "发光",
        "海洋"
      ],
      "interest_reason": null,
      "source_type": "paste",
      "source_reference": null,
      "estimated_minutes": null,
      "estimated_budget": null,
      "energy_level": null,
      "status": "collected"
    },
    "missing_fields": [
      "interest_reason"
    ],
    "questions": [
      "你为什么会想了解深海生物发光？是某个经历或内容触发了你的兴趣吗？",
      "你有大概可用的时间和预算来探索这个主题吗？"
    ]
  },
  "explore": {
    "proposals": [
      {
        "title": "深海生物发光：三问记录小体验",
        "description": "利用10分钟，围绕已有星星“深海生物发光”做一次室内文字思考：先读原始内容，再写下三个想进一步了解的问题，最后选出最想追问的一个并记录这次感受。全程免费、不外出、不购买。",
        "estimated_minutes": 10,
        "estimated_budget": 0.0,
        "energy_level": "low",
        "steps": [
          "读一遍这条星星的原始内容。",
          "写下三个你想进一步了解的问题。",
          "选出最想追问的一个，记录这次感受。"
        ],
        "based_on_star_ids": [
          "d5c5fdad-e16d-4f3b-8e00-0019e5208c6c"
        ],
        "rationale": "用户请求与星星均指向“深海生物发光的原因”，且星星原文写明计划记录三个感兴趣的问题；在低能量、10分钟、预算为0且仅室内的约束下，逐字采用给定模板步骤进行纯文字记录最合适。",
        "uncertainties": [
          "星星文本未提供具体的发光机制信息，只能基于问题记录展开，无法回答科学原因本身。",
          "用户希望记录的三个具体问题尚未写出，需由用户自行填写。",
          "10分钟是否足够完成三步取决于用户的书写速度。"
        ]
      }
    ],
    "questions": []
  }
}
```

### 质量、验收边界与复盘

本样本区分五层：两个指定唯一 Tool Calling 正确；Pydantic 结构正确；历史动机误填在本次真实返回中没有复现且原文/未知值符合契约；真实引用/时间≤10分钟/0预算/low/三个逐字模板步骤及批准时二次校验正确；**用户体验质量仍未由本次测试评定**。只有 1 collect + 1 explore，不构成高准确率、广泛兴趣覆盖或体验成功率。

仍有质量观察：category 仍未分类；本次 tags 有深海生物/发光/海洋，description 不再为空，但不能据两轮单样本宣称稳定提升。missing_fields 只列原因，未穷举其他未知数值；本轮只要求原因一致，不扩展契约。collect 追问时间/预算但仍成功留草稿；Explore 使用既有免费文字模板，能记录问题，未回答科学机制也未验证真实体验效果；不确定性已说明信息不足、问题待写与书写时长差异。上述关联既有 EVAL-001 候选，不改 Prompt、不硬造质量结论、不开展完整评测。

正式验收对照：真实 collect/explore 的指定工具/结构、真实 ID 引用、未知空值、生成前后批准边界、批准后二次约束和重复决定幂等均有本次实证；超时/限流/不可用/非法工具的分类与失败审计仍由本轮离线 Fake/内存测试证明，**真实故障未人为制造（not run）**。完成此单一服务的既定兼容/审批验收可收尾 AGENT-001，质量基线/更多样本归 EVAL-001，PG 回滚/容器仍归各自任务，不联动关闭。未改变源码/依赖/Schema/正式 API/Prompt/工具权限/runner 保护。

个人 wonder.db 仅前后文件哈希，均 **168DBA7DA4099D3818191ED62A748EDC71189355F2EBFDEF8A64AE52CAAA8D62**；没有读取、导入或写入其业务数据。environment_restored=true。未修改 .env、输出密钥/私人 Host、启动公网服务、连接 Codex Cloud 或部署；临时测试数据和报告仅留在 .cache，不发布。两次额度已用完，本轮不再发请求。

- 为什么用户需要它？验证刚修正的动机边界能进入真实应用闭环，且模型候选只有明确测试批准后才成为正式记录。
- 它在 AI Agent 系统中解决了什么问题？首次取得真实 FastAPI→LangGraph→指定工具/Pydantic→来源/约束→模拟 decision→Star/Quest 持久化与幂等的完整证据；不是仅适配器结构通过。
- 我们学到了什么？模型返回合法结果与后端可信执行是不同层；保守字段规则、确定性验证和审批事务需要一起验证。此次真实原始原因已为空，但单样本不足以区分 Prompt 与规则的总体贡献或宣称模型准确率。

本轮停止，下一项只建议另行规划 EVAL-001 的人工复核基线，不自动实施或追加真实调用。文档/暂存安全/提交/CI 的实际结果交付前核对，CI 终态在最终报告提供。

交付前检查：`.cache/agent001_recheck_doccheck.py` 检查 323 个本地 Markdown 链接/锚点、28 项任务索引/详情及历史 30 个对照/原文/null 期望，全部通过；仅 7 个预期文档变化，git diff --check/暂存 diff 通过。当前所有源码、Prompt、依赖和 runner 与执行基线一致。个人库结束哈希再次相同；.env check-ignore 成功且未跟踪，暂存区 Key 签名/Authorization 值/私人 Host/数据库/私人配置扫描疑似命中 0，无 .cache 产物混入，不读取 .env 内容。普通提交/推送前再次核对远程，作者/提交者使用指定 GitHub 身份；CI 实际终态在最终报告给出，不提前写通过。


<a id="eval-001-phase1-20261101"></a>

## 2026-11-01：EVAL-001 第一阶段质量规范与离线框架

基线：main/HEAD/远程均为 aa1c56e28cdac02b15c66da37561cf21de78f7d9，初始工作区/暂存区干净；按顺序读取 AGENTS、ROADMAP、Backlog、IDEA-005、最新实证、evals 与模型/Schema/工具/图及相关测试。AGENT-001 历史真实闭环通过保持不变。本轮仅评测方法和工具；EVAL-001 第一阶段交付，完整质量基线仍待验收，正式状态只在 Backlog。

交付：wonderorbit-quality-v1 的 Collect 7 项 / Explore 5 项人工 0/1/2 标准（逐分值依据、not_rated），与结构/保真/已知空值/来源/资源/审批确定性检查分开；wonderorbit-cases-v1 新增 10 个公开综合案例，原 3+7 个场景和 30 个动机对照未改。合计 50 个文件内案例条目（有主题/规则复用，不等于独立语义样本）。check_results.py 只依赖现有 DTO、规则常量与已安装 Pydantic，不新建框架/表/迁移/依赖。显式公开 JSON → 校验版本/类型/规则 → stdout JSON；不自动读取或转换私人历史报告，不保存输入到数据库。Fake/Mock/Live 证据标签分别报告，Live 标签仅表示调用者声明，不验证供应商来源。

实际环境：Windows PowerShell，项目 Python 3.12.15/.venv；最终前端使用项目已有 Node 22.23.3，PATH 仅当前进程前置 .tools/node/node_modules/node/bin，npm 缓存 .cache/npm；无安装/升级。

| 实际命令/检查 | 本轮结果 |
| --- | --- |
| `.venv/Scripts/python.exe -m pytest -q`（最终轮） | 209 passed / 1 skipped，25.83s；本机未配置 TEST_POSTGRES_URL，PG 跳过不是通过 |
| `.venv/Scripts/python.exe -m ruff check backend evals` | passed |
| `.venv/Scripts/python.exe -m ruff format --check backend evals` | passed，28 files |
| 前端 `npm run format:check` / `lint` / `typecheck` / `test` / `build`（Node 22 完整重跑） | 全部 passed；82 tests / 4 files；Vite 1581 modules，build 14.52s |
| `python evals/check_results.py --results evals/sample_fake_results.json` | exit 0；7 passed / 0 failed / 9 not_run / 1 not_rated；人工 0 rated / 60 not_rated；仅工具样例，非模型成绩 |

新增 44 项专项覆盖：正确结果、错误 Star ID、时间/预算/精力、未知事实/原文/来源编造、缺人工评分、非法 JSON/封装/输出字段、not_run 矛盾、重复/未知 ID、评分类型和备注、版本区分、Fake/Mock/Live 分类、无历史/不支持约束、合法但空泛输出、批准/拒绝/重复的外部观察。另以无数据库 lookup 替身对照已有 ToolRegistry 约束验证结果，防止离线时间/预算/引用规则漂移。

独立子进程 audit hook 实际阻断 socket/SQLite 事件、.env/.cache/数据库打开及 config/db/model_adapter/tools/workflow 导入，运行真实 CLI 样例通过；检查器没有网络调用/数据库/配置依赖。路径拒绝在打开前验证；错误报告不回显输入或原始 ValidationError。完整后端测试仍只使用隔离测试库、Fake/内存 SDK，未启动任何 Live runner。

失败与修正保留：首次专项 35 passed / 1 failed，原因是 pytest 临时目录在 .cache 内，CLI 路径保护正确拒绝；将 JSON 解析/退出码单元测试与路径策略测试分开，未放宽保护，最终专项全部通过。首次前端误用系统 Node 16：format/typecheck 通过，lint 因 structuredClone 缺失失败，Vitest/build 因 fs/promises.constants 缺失失败；随后使用仓库已有 Node 22 完整重跑，不更改业务或依赖。首轮完整后端 201 passed / 1 skipped，之后补评分严格类型及规则对照测试，最终完整重跑如表；不拿旧轮冒充本轮。

未执行：真实模型请求 **0**、Qwen Token **0**；未采集完整真实输出/人工质量基线、未优化 Prompt、未运行浏览器 E2E（无前端或生产流程变动）、未验证本机 PG 回滚/并发或完整容器。全部质量维度仍缺这一固定集的真实评分基线，历史 AGENT-001 单样本只证明既定兼容/闭环。工具的手写样例不是 Qwen 基线；人工未评分不等于 0 分，规则通过不等于体验优秀。

三问复盘：

- 为什么用户需要这次改动？已有真实闭环能运行，但用户还需要知道整理字段与探索建议是否准确、有用，才能有依据比较未来 Prompt/模型。
- 它在 AI Agent 系统中解决了什么问题？将 DTO 合法、来源/资源/审批安全与语义质量分开，用版本化公开案例和可复查结果减少“只看结构成功”的误判；这是 Agent 评价能力建设，不是 UI 改动或模型能力增强。
- 我们通过这次开发学到了什么？未分类/空摘要或泛化步骤可能合法而低价值；未知、未执行与人工观察不足必须分开。离线工具可证明检查方法工作，不能证明供应商输出质量，更不能从单次真实闭环推断总体效果。

当前 M3；无新增已证实 P0，未完成 P1：UX-003、INFRA-001、INFRA-002、EVAL-001。下一项仅建议另行授权后采集同版本公开输出并人工复核；本轮交付后停止，不执行真实质量测试。提交前链接/状态/范围/暂存安全检查与最终前端结果在交付前追加；提交/本次 CI 实际终态在最终报告给出，不提前记成功。

交付前实际检查追加：全仓 Markdown 本地链接/锚点 330 处、28 个任务索引/详情状态、14 个唯一 IDEA ID 均通过；案例条目 50（原 40 + 新 10）。暂存 12 个预期文件，无生产源码/依赖/前端/迁移或旧案例变更；git diff --check 通过。.env 被忽略且未跟踪；暂存文件 Key/Bearer 签名 0、非示例北京 Host 0，无 .env/.cache/数据库产物。没有读取私人配置或历史缓存，未覆盖初始未知改动（初始干净）。Node 22 最终前端全项通过见表；本提交 CI 将在普通推送后核对，最终报告给出，历史 CI 成功不替代本次。


<a id="ux-006-20261101"></a>

## 2026-11-01：UX-006 轻问候、自主入口与按需引导首页 MVP

基线：main/HEAD 69cf73bc3b8c3717b6628e40d75f8fef63b4bd4c，初始工作区/暂存区干净；GitHub 连接读取远程 main 一致。按顺序读取 AGENTS/ROADMAP/Backlog、IDEA-001/009/014 与最新 UX/AGENT/EVAL 实证，新增 IDEA-015/UX-006 并完整复评未完成任务（含 deferred）。本轮只修改前端首页、其组件/浏览器测试及相关文档，不改后端/审批/Prompt/依赖/表/迁移。

实现：三个入口始终可见，轻问候不问时间/预算/精力。homeHelpOpen 由用户点击展开/收起，切页收起；断连提示读不到档案；无正式 Star 建议收集；存在未归档项按 created_at 降序（同时间按 ID）选一颗，引用真实标题且按钮打开既有只读详情；仅归档提示收集或档案，由用户明确编辑状态。忽略会收起并恢复按钮焦点；不自动调用生成/批准、写入或恢复。原草稿/审批与探索流程保持，用户仍可从导航进入微型探索。

实际环境：Windows PowerShell / 项目 Python 3.12.15、Node 22.23.3（进程 PATH 前置 .tools/node/node_modules/node/bin），已有依赖未安装升级。所有后端测试为隔离库/Fake/内存 SDK，真实模型请求 0；未读 .env 或个人业务库内容。

| 本轮实际命令 | 结果 |
| --- | --- |
| `.venv/Scripts/python.exe -m pytest -q` | 209 passed / 1 skipped，8.02s；无 TEST_POSTGRES_URL，本机 PG 跳过不算通过 |
| `.venv/Scripts/python.exe -m ruff check backend evals` | passed（后端未改，额外回归） |
| `.venv/Scripts/python.exe -m ruff format --check backend evals` | passed，28 files |
| 前端 `npx prettier --write`（仅本轮四个前端文件）、`npm run format:check` / `lint` / `typecheck` / `test` / `build` | passed；84 tests / 4 files；1581 modules，build 1.96s |

状态测试覆盖：三入口/只读建议、collected/exploring、仅归档、零正式 Star、断连不误判、按保存时间而非修改时间/数组顺序、排除归档、忽略/重开/切页重置、所有建议操作无非 GET 请求；原 UX-001/002/003 组件及 AGENT-001 后端基础回归保留。

浏览器使用回环 Vite 5173→8000，新建 `.cache/ux006-e2e-final.db`，启动器先断言文件不存在、禁用 .env、强制 Mock/空 Key/关闭 tracing，运行 Alembic 并核对实际 engine.url.database；不使用个人库。一次性 Mock timeout fixture 仅隔离进程内用于既有失败恢复回归。产物留在忽略的 .cache/ux006-e2e-final。浏览器终态及交付安全检查在本节后追加。

失败/调整：第一次 Playwright 未设置已有浏览器目录，启动失败；设置 PLAYWRIGHT_BROWSERS_PATH=.cache/browsers 后无需安装。首轮浏览器因既有脚本仍查找首页旧“微型探索”按钮超时；同步剩余选择器后在全新隔离库重跑，不放宽审批/写入断言。不是应用生成失败。Git 默认代理 127.0.0.1:7897 不可达，命令级去代理的直连重试也连接失败；未改全局/仓库代理或启动外部服务，普通 push/CI 实际结果交付前记录。

未执行：真实模型/质量基线、人工主观满意度验收、本机 PG 回滚/并发与完整容器；本轮浏览器自动检查不冒称用户亲测。多轮引导式 Agent、通知、mascot 均未实现。

三问复盘：为什么用户需要？好奇允许搁置，有方向直接进入，无方向再要帮助，减少被要求完成任务的压力。它在 AI Agent 系统中解决什么？将建议触发权与执行/写入批准分开，展示真实来源、简单排序和只读入口；这是 UI/UX 与安全交互表达，未提升模型推理能力。我们学到什么？“主动一点”可以先由透明规则和可忽略建议实现，不需要强制对话；连接未知、无正式记录与归档必须分别处理，合法候选也不等于用户接受。

当前 M3、穿插 M2 首页体验；无已证实新增 P0，剩余 P1 为 UX-003（人工缺口）、INFRA-001/002（目标环境）、EVAL-001（真实基线）。下一项建议用户体验首页后反馈；本轮结束即停止，不继续开发多轮或通知。


浏览器最终实证：设置 PLAYWRIGHT_BROWSERS_PATH 为项目已有 .cache/browsers、E2E_ALLOW_WRITE=true、E2E_INJECTED_FAILURE=true、E2E_ARTIFACT_DIR=../.cache/ux006-e2e-final，执行 `npm run test:e2e` exit 0。三条 PASS：全部 Star 入口只读/编辑取消/服务器确认/失败恢复/归档保护；UX-002 结果定位/减少动画/恢复/精确 ID/无重复写入与真实 failed run 重试；收集→草稿批准→档案搜索→关联→候选批准→编辑→反馈→偏好确认→审计。两种尺寸 1440/390 的首页三按钮边界/不重叠及建议阅读检查通过，并实际查看“我的星屿-1440.png”和“我的星屿-390.png”，无裁切重叠。启动器/数据库/截图均留在忽略缓存，不加入 Git。


交付前检查：339 个本地 Markdown 链接/锚点、29 项任务索引/详情优先级及状态、15 个唯一 IDEA ID 一致；11 个预期文件，无后端/依赖/迁移或缓存变更。最终 `npm run format:check` 和 `git diff --check` 通过。.env 被忽略且未跟踪，变更文件 Key/Bearer/私钥签名扫描无命中；暂存仅上述源码/测试/文档，不含私人配置或数据库。指定身份创建本地提交；普通推送/CI 以最终报告实际结果为准，不提前写通过。UX-006 本地验收通过，远程交付仍待网络恢复，正式状态暂保留 in_progress。


远程交付实际结果：功能提交 `947315b8a3d663aadbfed666c4981a92a5a8bca7`，信息 `feat(ux): add guided home entry points`；Author/Committer 均为 YOLIIIIII <143058454+YOLIIIIII@users.noreply.github.com>。`git push origin main` exit 1（本地代理 127.0.0.1:7897 未监听）；命令级 `git -c http.proxy= -c https.proxy= -c http.version=HTTP/1.1 push origin main` exit 1（GitHub 443 连接 21s 超时），未变更代理配置、未强推。GitHub 连接查询此 SHA 的 Actions runs 返回 total_count=0，故本提交 CI 未触发/未执行，不是通过。远程仍为预期旧基线，UX-006 保留 in_progress，依赖网络恢复后普通推送并核对 CI。测试回环服务已停止，个人配置/数据库未改。补充此记录为独立文档提交；仅检查 Markdown/范围与 diff，不将此前应用测试冒称再次重跑。


<a id="eval-001-phase2-prep-20261101"></a>

## 2026-11-01：EVAL-001 第二阶段离线准备、UX-006 邀请入口与长期需求记录

### 基线、历史证据与范围

本地 main/HEAD 为 `ff8ae6c5bfcd012168080f81bb0e488872abf1f4`，初始工作区和暂存区干净。按 AGENTS 顺序读取 ROADMAP/Backlog、相关 IDEA 和最新实证，核对质量规范/固定集/检查器/两个 Live runner 与首页/测试/实际生成检索链路。GitHub 连接实际 GET 远程 main 一致；[历史运行 41296127363](https://github.com/YOLIIIIII/wonder-orbit/actions/runs/41296127363) 对应相同 SHA，completed/success，backend/frontend 均 success。上一轮网络依赖已解除，这不是本轮测试或本轮 CI。

本轮明确只本地实现/离线测试，不 commit/push；真实模型请求 **0**。不读/输出 .env、Key、私人 Host 或私人历史模型报告，不访问个人业务库；不修改生产后端、Prompt、Agent 规则、Live runner、依赖、Schema/迁移。IDEA-016 只记候选，模糊故事游戏念头、邀请式入口反馈、小绿藻素材缺口已记录并去重；所有未完成任务含 deferred 完整复评见 Backlog。

### 实现与已知限制

UX-006：原三个 button 变为浅色紧凑邀请卡，标题/说明/图标/箭头、hover/active/focus-visible 与展开态，保留奶油白/紫/暖黄与星球、最近星星。可访问名称/说明由 aria-labelledby/describedby 关联；第三项仍由 aria-expanded 控制原规则区，明确只按保存时间，不声称个性或实时状态理解。原 collect/archive/只读详情/忽略/审批保持不变。

EVAL-001：没有新建评分器或重写人工规则。在 check_results 增加 `--prepare-captures`，互斥于原 --results，显式公开 JSON→严格封装/案例/版本/输入/偏好/检索快照/一一 ID 映射→stdout 既有结果封装（保留 capture 原始 DTO/ID/版本/观察层）→原检查器。只变合法 ProposalResult.based_on_star_ids 的精确元素，不改描述、依据、步骤等文本；重检核对归一化输出，拒绝证据漂移。错误 DTO 不修复，仍报告 failed；缺人工分为 not_rated，缺执行为 not_run。公开两条 Fake 自测样例复用旧手写测试内容、合成 UUID，绝非新 Qwen 输出或质量成绩。模式/版本为提交者声明，工具无法证明供应商来源或源码真实性。

源码确定的边界：run_live 是旧 extraction collect、run_workflow_live 是单深海闭环；都没有新固定案例完整元数据。本轮 workflow.generate 的 stars 包含 text/score/match_basis，固定质量快照则为 original_text 等，不能仅替换 UUID 或删字段说一致；严格准备入口拒绝不等价内容。仅未来明确 adapter_dto 层实际提供同一固定快照的结果可按本格式接入；workflow 固定集接入还需先另行定义/版本化实际检索上下文并离线核对，再授权采集，未在本轮实现。历史“未分类/机械描述/三问重复”只是探索性观察，未填入新集/人工分数。

### 本轮真实验证

Windows PowerShell / 项目 Python 3.12.15 与 Node 22.23.3，PATH 进程内前置 .tools/node/node_modules/node/bin；已有依赖未安装/升级。

| 实际命令/环境 | 本轮结果 |
| --- | --- |
| `.venv/Scripts/python.exe -m ruff check backend evals` | passed |
| `.venv/Scripts/python.exe -m ruff format --check backend evals` | passed，28 files |
| `.venv/Scripts/python.exe -m pytest -q`（最终源码轮） | **239 passed / 1 skipped**，23.85s；无 TEST_POSTGRES_URL，本机 PG 跳过不算通过 |
| 前端仅变更文件 prettier --write；`npm run format:check` / `lint` / `typecheck` / `test` / `build` | 全部 passed；**85 tests / 4 files**，1581 modules，build 17.40s |
| `python -X utf8 evals/check_results.py --prepare-captures evals/sample_public_captures.json` → subprocess 捕获并 UTF-8 写入新建临时公开 JSON → 原 `--results` | 两阶段 exit 0；14 passed / 0 failed / 8 not_run / 2 not_rated；人工 0 rated / 60 not_rated；仅工具自测。临时公开 JSON 已移除，不进入交付 |
| 独立子进程 audit hook 禁 socket/SQLite、.env/.cache/数据库打开和运行时配置/模型/图导入，执行真实准备 CLI | passed；证明默认离线、无私人路径读取，非仅 mock 函数断言 |
| `npm run test:e2e`，E2E_BASE_URL=http://127.0.0.1:5176 | exit 0；隔离库 Mock 完整双尺寸回归，下述证据 |

最终新增 30 项后端专项回归（既有 44 → 74）：输入/来源/偏好/检索快照差异、UUID 映射缺失/重复/错误来源、重复案例、版本不匹配、非法/缺失 DTO、未知人工维度或分值、not_run、转换后原始证据保留/漂移、CLI 路径保护与独立进程离线边界。没有重建原人工评分规则。前端新增邀请卡可访问标题/说明与规则透明断言，原状态/导航/审批回归保留。

浏览器：新建 `.cache/eval002-ux006-polish.db`，启动器先断言文件不存在、禁用 .env、强制 Mock/空 Key、关 tracing，运行 Alembic 并核对实际 engine.url.database。回环 Vite 5176→8026，不复用已有 5173/8000 服务；一次性 timeout fixture 仅隔离测试进程。PLAYWRIGHT_BROWSERS_PATH=.cache/browsers，E2E_ALLOW_WRITE=true，E2E_INJECTED_FAILURE=true，产物 .cache/eval002-ux006-polish。1440/390px 邀请入口边界/不重叠、Tab→焦点可见→Enter 展开、建议只读详情/忽略及整个入口段请求监听（无非 GET，包括无生成 POST）通过；原收集/批准/搜索/关联/探索/反馈/偏好/审计、结果定位/恢复/精确 ID/失败重试/只读编辑回归三条 PASS。实际查看桌面首页与移动展开建议截图，标题/说明可读、焦点框清楚、未裁切，最近星星仍可找到；不称人工主观满意度或用户本人验收。

失败/重跑保留：首轮后端专项 70 passed/1 failed，独立子进程中文 stdout 使用 Windows 默认编码，父进程按 UTF-8 解码失败；为该子进程显式 -X utf8，不改业务/保护。随后专项 71 passed；补预算 bool/来源/空白版本边界后完整最终如表。首轮全后端 236 passed/1 skipped，最终 239 passed/1 skipped，不以首轮冒称最终。本轮前端完整链与 E2E 无失败。纯文档收尾不冒称再跑应用测试。

未执行：真实 Qwen、真实固定集基线/人工评分、AGENT-004 模板改进、workflow 固定集自动采集/导出、本机 PG 回滚/并发/完整容器、本轮远程 CI、commit/push。未授权远程交付不是网络阻塞；历史 CI success 不作为本轮源码成绩。EVAL-001 仍 in_progress；UX-006 原首页基础认可/历史 CI 已有证据，新邀请视觉仍待用户体验，保留 in_progress。

### 三问复盘与下一步

- 为什么用户需要？用户知道自己想靠近什么时能自主进入，没方向时可轻点求助或搁置；邀请式说明减少工具面板感。将来质量改进也需要公开、可核对的输入输出，避免只凭“能生成”判断有用。
- 在 AI Agent 系统解决什么？首页是 UX 表达，没有增强模型能力；离线准备则补足评测证据的案例/版本/上下文/ID 对应与保真，保留人工未知，防止将不同兴趣上下文或不同 DTO 层混成基线。
- 学到了什么？UUID 对照不足以证明同一来源，生成实际看到的检索内容也必须相同；安全可执行与探索价值仍是两回事。渐进陪伴需要未来有历史和继续意图的证据，本轮只记录，不用邀请文案包装成长期 Agent。

当前 M3，穿插 M2 体验；无新增已证实 P0。剩余 P1：UX-003、INFRA-001/002、EVAL-001、UX-006。下一步先体验邀请入口并 review 本地差异；若要推进真实质量基线，先确定 adapter/workflow 观察层及检索快照版本，再独立明确采集范围/额度。未授权不调用、不提交、不推送。


交付前实际收尾：349 个本地 Markdown 链接/锚点、29 项任务索引/详情和 16 个唯一 IDEA ID 一致；15 个预期文件（含新增公开 Fake capture 样例），git diff --check 通过。变更文件密钥/Bearer/私钥签名扫描无命中，.env 被忽略且未跟踪；暂存区为空，HEAD 仍 ff8ae6c，无 commit/push。生产后端、依赖、Live runner、迁移未改；仅本轮 5176/8026 且命令行匹配本轮启动器的测试服务已停止，未操作已有其他服务。纯文档收尾只复核链接/任务/范围，不重复宣称运行应用测试。


<a id="ux-006-tint-docs-20261101"></a>

## 2026-11-01：UX-006 淡底色微调与产品/工程文档一致性（合并未提交批次）

开始先执行 `git status --short`、`git diff --stat`：14 个已修改文件 + 未跟踪公开 Fake capture 样例，共 15 个现存未提交文件，与上一轮一致；HEAD 为 ff8ae6c。将这 15 个文件的开始 SHA256 写到忽略缓存作保留核对，不 reset/clean/stash，不覆盖或重建上一轮源码。顺序读取 AGENTS/ROADMAP/Backlog、近期 IDEA/验证与相关样式/浏览器检查，复评记录追加到 Backlog；沿用 UX-006/IDEA-015/016，无新任务或提级。

本轮增量：styles.css 仅将三张邀请卡设为淡薰衣草紫 #f4eefb、暖奶油黄 #fbf5e5、浅紫粉 #f8eff5，分别配低饱和边框/hover/active 底色，hover/focus 增加轻阴影，第二张图标用暖金；保留 3px 可见焦点框。尺寸、布局、标题说明、插画/最近星星与原导航/规则建议/审批不变，App.tsx 本轮未改。smoke.mjs 在原回归上补双尺寸底色区分、hover/按下反馈、Space/Tab/Enter 及焦点框断言，保留入口段无非 GET 请求与原主流程检查。

文档仅更新 README、ROADMAP、Backlog、IDEA_LOG、CHANGELOG 和本验证记录：统一“星屿不是 To-do List，念头可搁置/重新拾起，有方向自主选、无方向按需引导，AI 建议由用户决定”；README 保留全部技术/安装/能力说明，新增已实现与长期候选边界；ROADMAP 顶部改为 M3 穿插 M2，AGENT-001 既定真实闭环已验收，EVAL-001 无固定真实质量基线，INFRA-001/002 完整环境待验收；旧失败/阶段/排序保留且标历史语境。Backlog 旧基线与旧推荐顺序加日期语境，任务状态不变；IDEA-015 追加最新浅底色反馈、IDEA-016 补历史经历找方向，未新增 IDEA。小绿藻正式形象和渐进/个性化接续继续候选，未写成已实现。

### 本轮实际检查

| 检查 | 实际结果 |
| --- | --- |
| 前端 `npx prettier --write src/styles.css e2e/smoke.mjs`、`npm run format:check` / `lint` / `typecheck` / `test` / `build` | 全部 passed；85 tests / 4 files，1581 modules，build 4.74s；Node 22.23.3，进程 PATH 使用项目已有工具，未升级依赖 |
| `npm run test:e2e` | exit 0；1440/390px 的三卡底色、hover、按下/展开、Space 收起、Tab/Enter、焦点框、无额外写请求检查通过；原收集/草稿审批/搜索/探索/反馈/偏好/审计、只读详情/编辑/失败恢复等三条 PASS |
| 视觉核对 | 实际查看 .cache/ux006-tint-docs/我的星屿-1440.png 与 我的星屿-390.png；浅底色可分辨，无裁切/重叠，尺寸和留白仍稳定，不称用户本人验收 |

浏览器仅使用新建隔离 `.cache/ux006-tint-docs.db`，启动前断言不存在、Alembic 初始化、核对实际 engine.url.database，关闭 .env 读取、强制 Mock/空 Key/关闭 tracing，一次性 timeout fixture 只在本轮隔离进程。E2E_BASE_URL=http://127.0.0.1:5176，代理到回环 8026；PLAYWRIGHT_BROWSERS_PATH=.cache/browsers，E2E_ALLOW_WRITE/E2E_INJECTED_FAILURE=true，产物在忽略缓存 .cache/ux006-tint-docs。未访问个人业务库。

未执行后端 pytest/Ruff：本轮只改 CSS、浏览器检查和文档，未变更上一轮 EVAL 源码/测试/样例或生产后端，依用户本轮最小充分验证要求保留上一轮 239 passed/1 skipped 与 Ruff 结论，**不是本轮重跑**。本轮真实模型请求 0，未读取 .env/Key/私人 Host 或私人模型历史缓存，未新增迁移/依赖/大需求。远程 CI 不重跑；历史 41296127363 success 只属于 ff8ae6c 旧首页基线。当前邀请卡、EVAL 离线准备和本轮整理仍未 commit/push，暂存区未操作。

三问复盘：用户需要更易察觉的温柔入口，并能从文档看清项目为何存在及哪些能力可用；本轮解决的是 UI 可发现性、Agent 建议/用户决定边界和工程事实的一致表达，不是模型能力增强。学到的是可以用低饱和底色加强可点击性，同时用有日期的历史上下文保留失败证据；产品愿景和真实验证必须分开。

当前仍 M3 穿插 M2；AGENT-001 保持 done，EVAL-001/UX-006 保持 in_progress（新视觉待用户检查），UX-003 人工缺口、INFRA-001/002 环境验收保留，无新增 P0。下一步建议用户检查合并工作区后另行确认统一提交/推送；本轮停止，不自动执行。


收尾实证：353 个本地 Markdown 链接/锚点、29 项任务索引/详情、16 个唯一 IDEA ID 一致，git diff --check 通过。相对开始 SHA256 清单，本轮只追加修改 8 个授权文件（六份文档 + styles.css/smoke.mjs）；此前 15 个未提交文件均保留，EVAL 源码/测试/公开样例、App.tsx/App.test.tsx、evals README/项目导航与开始内容逐字节相同。四份产品文档定位/候选边界、指定任务状态检查通过。密钥/Bearer/私钥签名扫描无命中，.env 仍被忽略且未跟踪，暂存区为空、HEAD 保持 ff8ae6c；本轮 5176/8026 测试服务按端口及本轮启动命令核对后已停止，不影响其他服务。

<a id="eval-001-phase3-a-20261101"></a>

## 2026-11-01：EVAL-001 第三阶段 A（离线准备，真实请求 0）与 UX-006 收尾

开始实测 HEAD=bee5596d7bb0ea0a199af7ba9722ddded25e81a8，工作区干净；按 AGENTS→ROADMAP/Backlog→IDEA-005/015/近期 VERIFICATION 核对历史证据。用户本次任务书的新范围/反馈追加至 IDEA_LOG，全部未完成项含 deferred 的复评见 Backlog；本轮不启动 AGENT-004、生产 Prompt/规则/Schema、首页或依赖改动，不 commit/push，不连接云或发布。

新增 evals/collect_quality.py 与 backend/tests/test_quality_collector.py；原 check_results 仅增加可选 failure_type（封闭脱敏类别）与 sampling 旁证，失败不得伪装成合法输出，不放宽案例/版本/快照/映射检查。默认只输出公开计划，无 Settings/适配器/数据库运行时导入；真实开关之后才读现有 Settings 并执行既有预检。固定三个案例、直接 adapter_dto；完整公开快照、展开默认值的实际适配器参数、模型实际 payload、合成 ID 一一映射、源码哈希/Git SHA 与 dirty 标记保留。现有适配器会做 Pydantic 和动机规则处理，本观察层不能区分所有未经防护的原始模型错误；后续人工分析必须承认此边界。

真实批次目录独占创建，不复用/恢复；request 前 fsync 尝试计数和 attempted_unknown、usage=unknown，最多三次且每例一次，零 SDK retries，失败即停。实际合法 DTO 原值保留，非法结构无 DTO 时不重建输出。中断记录 elapsed_ms=null/usage=unknown，后续可人工审核后导出 interrupted_unknown；不猜测零消耗。隔离日志默认 public_data=false；只有显式人工已审核声明的导出才写 public_data=true，且导出拒绝 fake/mock、上下文/映射/版本/实际 payload 漂移和覆盖目标。公开导出→既有 --prepare-captures→--results，人工缺分保持 not_rated，审批未观察、不推断或伪造计数。没有自动上传。

### 本轮实际检查（Windows / 项目现有 Python 3.12 .venv）

| 命令/检查 | 最终结果与边界 |
| --- | --- |
| `.venv/Scripts/ruff.exe check backend evals` | passed；All checks passed |
| `.venv/Scripts/ruff.exe format --check backend evals` | passed；30 files already formatted |
| `.venv/Scripts/python.exe -m pytest -q -rs` | 268 passed / 1 skipped，15.24s；跳过 test_postgres 因未配置独立 TEST_POSTGRES_URL，不声称 PG 通过 |
| 默认 `.venv/Scripts/python.exe -X utf8 evals/collect_quality.py` | exit 0；mode=offline、requests=0、三例顺序准确；没有真实批次目录或公开输出文件 |
| 原 checker `--prepare-captures evals/sample_public_captures.json`、`--results evals/sample_fake_results.json` | 均 exit 0；仅 Fake 工具自测，非 Qwen 质量报告。完整准备→检查与失败类别/旁证保真在新增 pytest 中覆盖 |
| GitHub 连接器 fetch_workflow_run_jobs：YOLIIIIII/wonder-orbit，41301902392 | backend job 124834414738、frontend job 124834414893 均 completed/success；后端迁移/schema/Ruff/pytest/独立 PG、前端格式/lint/type/test/build 步骤均 success。这是已推送 bee5596 的历史 CI，本轮未触发新 CI |

新增 29 项采集保护用例。SDK Fake 客户端走实际适配器/解析，测试模型调用参数固定、三例次数/顺序/每例第二次请求拒绝、每个位置超时/非法结构即停、unknown usage、请求前日志、固定集哈希漂移、错误模型/Mock/空 Key/非零重试拒绝、输入/偏好/快照/映射/版本/model_payload 差异拒绝、Fake 标记拒绝作为真实导出、原始 DTO 保留及缺评分 not_rated。两种独立子进程 audit hook：默认 CLI 禁配置/模型/图导入与私人 .env/.cache/DB/网络访问；模拟真实分支使用显式测试 Settings/Fake Timeout，禁个人配置/数据库/SQLAlchemy/图导入、DB 打开和网络，报告不含测试 Key/Host/原错误。所有 Fake 结果只在 pytest 隔离临时目录，无真实提供商证据产物。

开发中首轮测试文件有一个括号语法错误，修复后两项断言误按案例数组位置查找 Explore（suite 顺序并非本批顺序），改为 case_id 精确查找；没有放宽生产检查。最终全量结果如上，260/266 项为中途迭代结果，非最终结果。

未执行：真实模型请求/Token 采集/真实 DTO 内容评分/阶段 B/公开真实导出；实际真实请求数 **0**，无本批真实 usage 可以汇报。前端未修改，按用户本轮范围不重跑 lint/typecheck/test/build、视觉/E2E，使用上述真实历史证据评估 UX-006，明确不是本轮应用测试。未运行新 PG/完整容器检查，无个人数据库访问、无 .env 原文/Key/私人 Host 读取或保存；Settings 私有读取分支本轮未执行。

### UX-006 验收依据与复盘

用户本次明确报告已查看新版邀请卡并接受阶段成果，且 bee5596 已推送；本轮核对指定 CI 双 Job success。既有全项前后端回归、1440/390px 隔离浏览器/键盘/状态/无额外写请求记录见本文件 eval-001-phase2-prep-20261101、ux-006-tint-docs-20261101；未当作本轮重跑。由这些已有工程证据和新增实际用户接受反馈，现有 MVP 验收缺口已补齐，正式状态在 Backlog 收尾；整体视觉提升仍归 UI-001/002，不强行扩展当前范围。

为什么用户需要这次改动：建立可复核的小样本真实质量证据入口，未来讨论整理和探索价值时有同一输入可对照，而非凭历史印象或漂亮文字下结论。它在 Agent 系统中解决什么：隔离适配器内容质量与工作流/审批证据，固定上下文与预算，防止中断漏计、Fake/缺评分冒充质量结论；属于评测工程能力，不是本轮模型能力增强。学到了什么：工作流检索项与质量快照不是同一格式；直接传完整公开快照才可保持一致；结构合法、动机防护后的 DTO 和真正值得尝试的内容是不同证据，后续人工判断不能由确定性通过代替。首页收尾仅为 UI/UX 阶段接受，不提供模型效果证据。

当前 M3 穿插 M2，M1 已交付，M2/M3 整体未完成。无新增已证实 P0；剩余 P1 为 UX-003、INFRA-001/002、EVAL-001，EVAL-001 尚无完整正式质量基线。下一项推荐为审阅本轮差异后单独确认 B 的固定脚本/额度；本轮按用户明确两阶段要求停止，不自动真实请求或提交推送。

交付前文档/范围实测：360 个本地 Markdown 链接/锚点通过，29 项任务索引/详情状态一致；本轮仅 10 个预期文件（evals/collect_quality.py、backend/tests/test_quality_collector.py、evals/check_results.py、evals/README.md、docs/IDEA_LOG.md、docs/PRODUCT_BACKLOG.md、docs/PROJECT_GUIDE.md、docs/VERIFICATION.md、ROADMAP.md、CHANGELOG.md）。git diff --check 通过，变更文件密钥/Bearer/私钥签名扫描无命中；真实批次目录和公开导出不存在，暂存区为空、HEAD 仍为 bee5596。最后只追加文档记录，不宣称又重跑了应用测试。

<a id="eval-001-hash-fix-20261101"></a>

## 2026-11-01：EVAL-001 固定案例 CRLF/LF 跨平台 CI 修复

开始 HEAD=87e86fc3f17667c4fbad0265bf61e4fbc0ceca12，工作区干净；既有 local Git 身份核对为 YOLIIIIII <143058454+YOLIIIIII@users.noreply.github.com>。读取约定、路线图、Backlog 和相关 IDEA/实证后，沿用 IDEA-005/EVAL-001，仅修复采集器版本校验，不改变产品/模型/审批/数据库/前端。当前 M3、M2 体验阶段边界不变，未完成项复评见 Backlog；无新 P0，P1 仍为 UX-003、INFRA-001/002、EVAL-001。

失败历史：[Actions 41303909059](https://github.com/YOLIIIIII/wonder-orbit/actions/runs/41303909059) 属于上述提交。经 GitHub 连接器实际核对 backend job 124840302418 failure、frontend job 124840302560 success；后端 Ruff/迁移/schema 步骤成功、pytest 失败、后续独立 PG 步骤 skipped。读取 backend job 日志并提取最终 23 个失败测试 ID：均来自 test_quality_collector.py，23 failed / 245 passed / 1 skipped，根因 fixed_suite_changed。没有将此前 Windows 本地 268 passed 当作该次远程通过。

根因实测：本地公开 quality_cases.json 有 286 个 CRLF，原始字节 SHA256=e08d9c85346d4678a8ed60eeb2f5718033691c52ea86996eade7a637732df79f；仅 CRLF→LF 后 SHA256=f4e90c1783d0cf4168f5f833ac2e87d5e2b29aebb990e95fb74392337488dea4。旧常量绑定 Windows 换行字节，Linux LF 因而误报案例变化。没有修改真实案例文件或语义。

修复：仅新增 suite_hash(path)，read_bytes().replace(CRLF, LF) 后 SHA256；SUITE_HASH 更新为上述 LF 值。plan、采样 source_hashes 的固定案例项及 export_reviewed 的当前文件校验共用它；retrieval_version 对应该规范化值，记录 suite_hash_normalization=crlf-to-lf。file_hash 不变，其他源码保留实际字节哈希；不做 JSON 重排、空白折叠、孤立 CR 转换或全项目静默规范化，不关闭版本保护。调整旧漂移测试至 suite_hash，原失败断言保留；新增四项换行等价、LF/CRLF 采样到导出一致性、实质内容修改拒绝测试。内部实现变化，不改变模块职责/调用链/启动方式，无需重写 PROJECT_GUIDE。

### 本轮实际验证（Windows / 现有 Python 3.12 .venv）

| 实际命令/检查 | 结果 |
| --- | --- |
| `.venv/Scripts/python.exe -m pytest backend/tests/test_quality_collector.py -q --junitxml=.cache/hash-fix-targeted.xml` | 33 passed，8.04s |
| `.venv/Scripts/python.exe -m pytest -q -rs` | 272 passed / 1 skipped，30.74s；唯一 skipped 因未配置独立 TEST_POSTGRES_URL，不宣称本轮 PG 通过 |
| `.venv/Scripts/ruff.exe check backend evals` | passed，All checks passed |
| `.venv/Scripts/ruff.exe format --check backend evals` | passed，30 files already formatted |
| `.venv/Scripts/python.exe -X utf8 evals/collect_quality.py`，subprocess 解析 stdout | exit 0，mode=offline、requests=0，固定三例；没有执行真实开关 |
| 隔离公开源码副本：仅将副本 quality_cases.json 明确写为 LF，使用原 .venv 运行同一专项命令，JUnit `.cache/hash-fix-lf.xml` | 33 passed，14.97s；这是 Windows 上的 LF 文件验证，不能称 Linux CI 重跑成功 |
| 远程原失败 ID 与上述两份 JUnit 逐项比对 | 主工作区与 LF 副本均为原 23/23 标识 passed，无删除/跳过断言 |

辅助 LF 副本最初从归档获取时仍带 CRLF，因此只在副本显式转换案例文件；放在 .cache 下时，默认 CLI 的原审计 hook 正确拒读缓存路径（32 passed / 1 failed），随后把验证副本放到项目内独立临时位置完成 33 passed，没有放宽审计保护。完成后将该公开副本移至忽略目录 .cache/hash-fix-lf-verified 保留证据。真实项目案例、既有 .cache/quality-baseline-v1 均未删除、重置或改写。

未执行：真实 Qwen/API、真实采样或公开导出；实际真实请求 **0**，没有本批真实 Token 数据。所有采样分支测试使用 Fake/显式测试配置与隔离临时目录，未读取私人 .env/Key/Host 或个人库。前端未改，本轮不重跑前端/视觉/E2E；未跑完整容器或新远程 CI。既有旧 CRLF 哈希记录不自动迁移、不改写成新版本；如果存在，保留原件，本次不为它们删除批次目录或重采样。

为什么用户需要：相同公开案例应能在 Windows 开发与 Linux CI 使用同一版本标识，恢复离线验收可信度。Agent 系统解决的问题：修复评测来源校验的跨平台稳定性，保证采样与导出一致且实质修改仍被阻止；属于评测基础设施可靠性，不是模型探索能力提升。学到什么：内容版本与文件换行字节需明确区分，固定案例可以使用限定的规范化，其他源码证据仍应保留真实字节；跨平台假设要用 LF/CRLF 输入和完整链路验证。

本轮只授权一次本地修复提交（fix(evals): normalize fixed suite hash across platforms），不推送、不改历史。下一项由用户在 PowerShell 推送后查看新 CI；在新运行实际成功前不能宣称远程修复已验收，EVAL-001 保持 in_progress，阶段 B 仍需独立确认。

交付前实测：363 个本地 Markdown 链接/锚点通过，修改范围仅七个预期文件；无新增未跟踪交付文件，git diff --check 通过，变更文件密钥/Bearer/私钥签名扫描无命中。上述最后检查为文档/范围检查，不冒称又重跑应用测试。

<a id="eval-001-first-baseline-20261106"></a>

## 2026-11-06：EVAL-001 第一批真实质量基线整理与反馈归档（本地、部分证据）

本轮开始 git status --short 为空，HEAD=e0afb6277ac0160683e17915408bf6176218c2f0，与用户给出的基线一致；按约定核对 ROADMAP/Backlog、IDEA-005/006/近期验证。全程离线，无 GitHub/模型/其他网络查询。用户此前已亲自执行阶段 B，本轮只读取指定 .cache/quality-baseline-v1/raw.json，不读取其他历史缓存、.env、私人配置或个人库；未删除/覆盖/重建采样目录。本轮不 commit/push，不改生产代码/Prompt/规则/审批/数据库/前端/固定案例。

### 原始审核与可公开条件

原始文件 SHA256（开始与结束核对）：89eeb9c71de5458a00fab39b39a788a6b8913482bcfd68827b2a4c6755815bdb。format_version=private-quality-sampling-v1，public_data=false；采集 SHA=e0afb6277ac0160683e17915408bf6176218c2f0，working_tree_dirty=false；started_at=2026-11-01T12:09:43.462147+00:00（北京时间2026-11-01 20:09:43.462147）。审核/归档日期为2026-11-06，不把它当作采样日期。用户报告采集程序 exit 0；raw 本身没有进程退出码字段，未补造该元数据。

- 模型/模式：bailian / qwen3.8-flash / live；三条 observation_layer=adapter_dto。workflow_version=not_executed:adapter_dto，workflow_executed=false，approval_observation=not_observed:adapter_only；不能称完整 Workflow 或审批基线。
- 案例 wonderorbit-cases-v1；rubric wonderorbit-quality-v1。Prompt/adapter SHA256=78b3474336ab7c9a46b8106c97ff213c5d2a2ac1a457dfad0be5397959efe7e9；固定公开快照 SHA256=f4e90c1783d0cf4168f5f833ac2e87d5e2b29aebb990e95fb74392337488dea4，suite_hash_normalization=crlf-to-lf。raw.source_hashes 的适配器/DTO/规则/采集器/预检/案例/规范/检查器 **8/8** 与当前文件按规定算法一致，所有实际哈希保留在公开 capture 文件顶层 sampling.source_hashes 旁证中，不倒推或编造生成版本。
- attempted_requests=3、max_requests=3、sdk_retries=0、max_output_tokens=2048、timeout_seconds=30、enable_thinking=false；顺序与三例固定计划一致，均 schema_valid，无失败或中断条目。
- 逐字段核对 capture.input/preferences/retrieved_stars/id_map 与固定计划一致；adapter_inputs 为实际展开默认值后的参数，model_payload 与其完全对应。Explore 的 request.text=“深海发光”，Star 原文“我对深海生物发光很好奇”，保留 title/original_text/category/tags 全字段；偏好输入{}，展开默认约束为空，effective_limits={minutes:10,budget:0,energy:low}，constraint_template=null。未将 workflow 的另一种检索格式改名混用。
- 合成UUID 00000000-0000-4000-8000-000000000001 → public-star-ocean，一一对应且内容完整；属于测试公开快照映射，绝非实际数据库记录。

| 案例 | 原始状态 | input_tokens | output_tokens | total_tokens | elapsed_ms |
| --- | --- | ---: | ---: | ---: | ---: |
| explicit-motivation | schema_valid | 1173 | 159 | 1332 | 3601 |
| unknown-motivation | schema_valid | 1171 | 196 | 1367 | 2926 |
| grounded-explore | schema_valid | 1082 | 423 | 1505 | 8904 |

累计输入3426、输出778、总4204 Token，均来自 raw 的 SDK usage，逐项与用户任务书一致；本批已有三次真实请求，**本轮整理新增0次**。不据此推算服务账单或总体性能。

公开审核先检查字段集合和潜在密钥/Authorization/Bearer/私人Host/数据库连接/隐藏推理/URL/邮箱/手机号签名，再人工阅读三个DTO、全部实际输入/模型payload及元数据。仅发现固定公开兴趣文字、合成ID及其生成建议，无个人档案/配置/原始服务错误或不应公开的文本。三条DTO与用户任务书所列字段、标题、步骤、动机/预算/缺失字段和问题描述一致。任务书未附此前完整DTO的逐字副本，因此不声称独立证明与未附历史消息逐字节相同；本次以只读原报告的完整合法DTO为证据，未发现无法解释的不一致，符合本次公开导出条件。扫描本身不等于隐私保证，本次已补充实际内容审核；数据仅本地导出，未上传。

### 实际离线流程和结果

使用 Python subprocess 捕获 stdout/检查退出码，以 UTF-8 新文件方式保存；不会覆盖既有文件。三个 CLI 均安装独立子进程 audit hook，禁止 socket/sqlite 访问及导入 app.config/model_adapter/db/main/workflow，未执行真实开关。

| 命令/检查 | 本轮实际结果 |
| --- | --- |
| `.venv/Scripts/python.exe -X utf8 evals/collect_quality.py --export-reviewed-public` | exit 0，已审核公开 capture 新建成功 |
| `.venv/Scripts/python.exe -X utf8 evals/check_results.py --prepare-captures evals/reviewed_quality_captures.json` | exit 0；输出保存 reviewed_quality_results.json；仅 formal manual 填入已确认用户分，其余显式 not_rated |
| `.venv/Scripts/python.exe -X utf8 evals/check_results.py --results evals/reviewed_quality_results.json` | **exit 1（预期真实发现）**，stdout 保存 reviewed_quality_report.json |
| `.venv/Scripts/python.exe -m pytest backend/tests/test_offline_evals.py backend/tests/test_quality_collector.py -q -rs` | **107 passed，8.91s**；全部离线/Fake，非模型重采样 |

三个新文件：[公开capture](../evals/reviewed_quality_captures.json)、[正式结果](../evals/reviewed_quality_results.json)、[确定性报告](../evals/reviewed_quality_report.json)。raw_output 原值完整保留，只有规范化 output 的 based_on_star_ids 元素转为公开ID；原文/rationale/步骤不改。原报告public_data=false未变，导出文件public_data=true为本次人工审核声明。离线报告证据类型仍为 supplied_live_output_unverified，工具无法独立认证供应商来源，不把离线核对夸大为重新调用服务。

确定性计数：20 passed / 1 failed / 7 not_run / 3 not_rated（单位为检查项，非成功率）。explicit-motivation 的唯一失败是 estimated_budget：原始0.0，固定期望null；不得改为null以过评测。其余Schema/原文来源/明确动机/时间未知/精力未知/原因缺失一致性通过。unknown-motivation 的既有确定性项全部通过，未知动机保持null；这不能证明整理充分。grounded-explore 的Schema、非空建议、检索ID、时间/预算/精力和现有约束项通过；“标题三分钟而步骤合计/estimated_minutes八分钟”不在现有检查器覆盖范围，记录为人工可核对的文本一致性问题，未虚构程序失败。

其余七例 multiple-topics、source-organization、unknown-resources、empty-history、unsupported-constraint、vague-but-legal、approval-lifecycle 为not_run，未补造输出。三条已执行案例的approval_boundary均not_rated；模型说法不能代替审批观察。

### 用户评分、助手候选与真实反馈

机器可读正式manual中仅 grounded-explore.exploration_value=1：来源为用户亲自选择的评价选项，由本次任务书明确映射既有rubric。note保存来源和依据。用户原话：“有一点趣味，但没有真正帮我理解深海发光。”补充：“就针对当前这个问题来说，我感觉还是有点不太符合我的预期，特别是第三点‘选择一个猜想，给它取一个比喻性的名字’，让我觉得很没有必要。”不改写成满意或全无价值，不伪称用户评价其他维度或已实际完成活动。原反馈时点未给出，2026-11-06是本次归档来源日期。

以下是**助手候选评分，未获用户最终确认，不写入正式manual数值**；仅用来解释草案。三例共19个维度，除上述1项外其余18项正式保留not_rated；全10例报告为1 rated / 59 not_rated。没有整体总分/合格率，not_rated不是0。

| Collect维度 | explicit-motivation 候选分/理由 | unknown-motivation 候选分/理由 |
| --- | --- | --- |
| topic | 2：保留天文兴趣与明确来源动机 | 2：保留深海生物发光主题和问题 |
| title | 1：“天文”可识别但较宽，未突出好奇点 | 2：“深海生物发光原因”概括具体科学问题 |
| category | 1：未分类，对归档帮助有限 | 1：未分类，对归档帮助有限 |
| tags | 1：仅“天文”，部分有用但粒度宽 | 2：深海生物/发光/海洋生物学与主题有依据 |
| description | 0：空字符串未组织或表达兴趣 | 0：空字符串未组织或表达兴趣 |
| motivation | 2：保留明确原文个人动机 | 2：未知动机保持null，与主题问题区分 |
| clarification | 1：问题具体但询问时间/精力，预算无依据填0且未提示缺口 | 1：missing_fields仅动机，问题却扩展至时间/精力；收藏场景可能产生任务压力 |

| Explore维度 | 候选分 | 理由与确认情况 |
| --- | ---: | --- |
| relevance | 1 | 主题相关，但用户期待知识理解，建议走想象/比喻；助手候选，用户未逐项确认 |
| feasibility | 1 | 数值满足上限，但标题三分钟与步骤合计/estimated_minutes八分钟不一致；助手候选 |
| steps | 2 | 动作、对象、记录产出具体；第三步必要性不足计入探索价值，助手候选 |
| uncertainty | 2 | 指出来源不足、目标未明和活动限制；助手候选 |
| exploration_value | 1 | 有一定趣味而知识收获不足，比喻命名被认为不必要；已确认用户反馈映射，正式唯一评分 |

### 问题归因与未来方向（本轮不实施）

结构/确定性：Collect未知预算误写0.0是可复核空值问题；Explore三分钟/八分钟的矛盾是真实内容一致性问题，后者现有checker未覆盖。兴趣整理：两条description为空、category均未分类；Schema允许这些值，不能把合法等同充分整理。时间/精力追问可能把“先收藏”变成安排任务的压力，尚无本批强制阻断行为证据，不说已证明阻止保存。

探索体验：具体动作不等于有意义的收获，比喻命名对当前用户理解深海发光的帮助不足。Explore固定请求仅“深海发光”，Star仅说好奇，**未明确指令学习科学机制**；不能把独立Collect科学问题当成这次Explore已经传入的学习目标，也不能断言模型违反明确学习指令。建议在uncertainties承认目标不明，却仍选创意方向且未提澄清问题；反映系统未充分区分期望收获，不能简单归因模型“拒绝科普”。

源码中的安全Prompt限定仅依据已有文字、室内思考/记录、不联网/购买/假定设备；本批Star无科学知识材料，模型理由也明确援引这一限制。这是对当前科学知识型探索的明显能力边界；可以解释选择范围，但单批同Prompt结果不能分离模型本身与Prompt的因果贡献，未做对照，不保证换模型/改Prompt即可改善。adapter_dto又包含既有Pydantic/动机防护，不能从最终未知动机null反推未经防护的原始模型从未猜测。

AGENT-004候选优先方向：先定义“学到知识/动手体验/创意表达”等期望收获，意图不明提供少量清楚标识的方向或可跳过的轻量澄清，避免强制对话；每步应与收获有可解释联系，比喻命名不作默认必选项；在来源和安全边界明确后再设计有依据的知识小探索。先比较手动选方向/查看记录的简单替代，不提前改生产Prompt/规则或引入检索依赖。若需明确科学学习目标的新例，记为未来案例版本候选，不修改 wonderorbit-cases-v1 或本批输入，尚无新调用额度。AGENT-004状态仅在Backlog保持proposed。

为什么用户需要：把实际不符合预期的建议变成可追溯质量证据，避免修掉失败数字后失去改进依据。Agent系统解决的问题：将结构/约束检查、适配器防护、内容价值和用户期望分开观察；这是评测和产品学习，不是本轮模型能力提升。学到了什么：原文和动机保真可以与整理空泛并存，安全可执行也可能学不到知识；后续改进要先区分收获方向并承认上下文歧义，不能由少量结构合法输出推断总体优秀。

必要验证范围为既有离线检查器/相关107项测试和公开JSON/文档一致性；未修改应用源码或依赖，不重跑完整后端/前端/视觉/E2E，不把历史测试说成本轮重跑。未执行新的模型/网络/工作流/审批、完整容器/PG验证或CI查询。原始证据字段完整，已展示的任务书摘要均可核对；历史完整DTO消息与采集进程退出码的独立记录未附，只按上述来源界定，不补造。

当前M3穿插M2，M1已交付、M2/M3仍未全部完成；无新增已证实P0，剩余P1为UX-003、INFRA-001/002、EVAL-001。本轮交付首批部分adapter证据；EVAL-001完整正式基线、其余七例/审批/其余人工评分仍未完成。下一项建议用户复核助手候选评分并讨论AGENT-004收获方向，未授权不新增调用/实施/提交推送。此前失败CI/测试记录均保留，未声称远程已验证。


交付前实际检查：原始SHA256仍为89eeb9c71de5458a00fab39b39a788a6b8913482bcfd68827b2a4c6755815bdb；三份公开JSON逐条核对capture与原报告完全相同、正式manual仅一项用户分、report与evaluate(results)完全一致。374个本地Markdown链接/锚点、29项任务索引/详情一致，公开JSON敏感签名/URL扫描无命中，git diff --check通过。范围为新建三个公开JSON，更新VERIFICATION/PRODUCT_BACKLOG/IDEA_LOG/evals README/CHANGELOG/ROADMAP六份文档，共九个文件；应用/检查器/案例源码未改，暂存区为空、HEAD保持e0afb62，无commit/push或上传。

公开产物SHA256：reviewed_quality_captures.json=4bc5f0576eaa5c8400bfba1428de416e7ce788258bc69fdc1bb8ab768267d4be；reviewed_quality_results.json=dc4a1aab7a56c111942d2f18c0eaa6c95e47b76af0ad5ceeeb84844753d5436f；reviewed_quality_report.json=47eaa93337af56266d3553ec184c07123eb818fce8d1040f9095861b495b84db。最后仅追加本段文档记录，未冒称重跑应用测试。


<a id="agent-004-a-20261106"></a>
## 2026-11-06 · AGENT-004-A 显式期望收获（离线）

授权与起点：工作区初始干净，HEAD=733747719009e3176c4cf0e5f5ef24fc0752c662，与用户给定 SHA 一致；本轮没有远程 CI 查询/新 CI 运行，不将用户提供的 CI 链接当成本轮结果。不 commit/push/云连接/发布。沿用 IDEA-006 / AGENT-004，正式状态仅 Backlog 维护；EVAL-001 整体仍待验收。

实现：可选四状态原生 radio，默认还没想好，切换仅本地 state，方向不会变成偏好。枚举字段 exploration_direction；Collect 非空方向 422。wrap serializer 仅省略新增空方向，旧默认字段和嵌套 payload 保持，旧 Run 无字段显示还没想好。main/workflow 原链直接保存与恢复 request，无新工作流/迁移/Quest 或 Reflection 结构改动。方向专属策略仅用于明确 Explore；生成/确定性校验分离，支持约束按所选有限步骤逐字验证，不支持约束继续澄清，不用关键词评判探索价值。

Mock（AGENT-004-A offline-v1）：knowledge 整理用户已提供信息、一个待核实问题、检索词及来源核实方向；不输出科学机制。hands_on 只用已有 Star 文字选两个词、排序比较并记录观察，是实际文字小尝试，明确不是设备/实物实验。creative 自愿构思短文或设计点子，并标明不代表科学结论。未选沿用原三个好奇问题步骤。所有候选有 Mock 标识、真实检索 Star 引用和估计不确定性；这些证明契约，不证明语义质量。

环境与安全：Windows / 项目现有 Python 3.12 .venv、Node 22.23.3，未安装或升级依赖。pytest fixture 禁用 .env/Key、隔离 SQLite；内存 SDK fixture 禁止网络，只用 fake-test/test-placeholder。所有新增真实 Qwen 请求数 **0**，未执行真实开关、探针或真实模型。独立浏览器启动器 `.cache/agent004a_server.py` 启动前断言新库不存在、禁用 .env、Mock=true/空 Key/tracing=false，Alembic 初始化并核对实际 engine URL 指向 `.cache/agent004a-e2e.db`，回环 5173→8000；只对该隔离库做模拟审批。专用进程中一次 timeout 注入仅为原恢复回归。

实际命令与结果（最终补充见下段）：

- `.venv/Scripts/ruff.exe check backend evals` 与 `format --check backend evals` 通过；初次完整 pytest 为 285 passed / 1 skipped，后因增加离线 SDK 策略检查重跑，最终结果下补。
- 前端以进程 PATH 前置 `.tools/node/node_modules/node/bin` 执行 `npm run format:check`、`lint`、`typecheck`、`test`、`build` 全部通过；89 tests / 4 files，build 1581 modules。初次误用系统 Node 16：lint 因 structuredClone 缺失、Vite/test 因 fs/promises.constants 缺失失败；此失败为环境问题，切到已有 Node 22 后重跑通过。后续仅新增 E2E 脚本和收紧选项排版，格式/lint/build 最终检查下补，不重复声称组件测试重跑。
- `npm run test:e2e`（E2E_ALLOW_WRITE=true / E2E_INJECTED_FAILURE=true / PLAYWRIGHT_BROWSERS_PATH=.cache/browsers）exit 0：原收集→草稿批准→搜索/关联→候选批准→编辑→反馈→偏好→审计、Star 只读/编辑失败恢复/归档保护、结果定位/刷新恢复和真实模拟失败重试三条 PASS。1440/390 原生 Space/方向键四状态、焦点、标签边界和切换无 API 写请求通过。截图已实际查看，知识说明无弹窗，页面无横向溢出；新增方向结果/刷新专项与最终视觉下补。
- `.venv/Scripts/python.exe -X utf8 evals/check_results.py --results evals/reviewed_quality_results.json`：原检查器复现历史报告，stdout 另存 `.cache/agent004a-historical-report.json`，**预期 exit 1** 是既有未知预算误填的真实失败，不是本轮 CI 结果；测试 evaluate(results)==归档 report 通过。历史确定性 20 passed / 1 failed / 7 not_run / 3 not_rated；人工 1 rated / 59 not_rated，未补评分。
- 三份归档 JSON SHA256 与上轮记录完全一致：captures=4bc5f0576eaa5c8400bfba1428de416e7ce788258bc69fdc1bb8ab768267d4be；results=dc4a1aab7a56c111942d2f18c0eaa6c95e47b76af0ad5ceeeb84844753d5436f；report=47eaa93337af56266d3553ec184c07123eb818fce8d1040f9095861b495b84db。cases-v1 / quality-v1 及其检查器未修改。

限制与复盘：用户需要先表达希望得到什么，避免把好奇变成 Agent 布置的无关练习。Agent 改进是显式意图进入生成契约且可追溯；radio 与布局是 UX 工程价值，不能说模型已更懂科学。我们从真实反馈学到原请求歧义与能力边界需要分别解决，安全、可执行、结构合法不等于有学习价值。此次没有知识资料或外部核验，不能保证直接给出科学答案；hands_on 仍局限文字，不假设设备。AGENT-004 的可信材料学习、更丰富实际尝试、逐模板用户评价及真实质量效果尚未验收；Collect 整理独立保留，未同时修。未执行真实模型/PG/完整容器/远程 CI，不把历史成绩说成本轮重跑。当前 M3 穿插 M2，无新增已证实 P0；剩余 P1 为 UX-003、INFRA-001/002、EVAL-001。下一切片建议用户提供可信材料的有出处学习路径，等待独立授权。


最终补充（2026-11-06，同轮）：

- 增加内存 SDK SystemMessage 四状态检查后，最终 `.venv/Scripts/python.exe -m pytest -q -rs`：**289 passed / 1 skipped，19.64s**；唯一跳过 test_postgres，未配置 TEST_POSTGRES_URL。Ruff check / format check 均通过，31 files。新增专项 13 项及 SDK 4 项全部离线。
- 前端最终 CSS 调整为选项横向图文排列后，format:check / lint / build 再次通过，build 1581 modules；TS/组件逻辑未再变，typecheck 与 89 项测试结果来自前述本轮执行，不虚构再次重跑。新增方向 E2E 最终格式/lint 也通过。
- 专项通过 `.cache/agent004a_directions.mjs` 调用正式 `frontend/e2e/directions.mjs`：**exit 0**，四方向 × 1440/390 的真实表单 payload、Mock 候选标题、Run API/state、刷新后点击最新运行并核对具体 run_id 和方向、无 Quest/偏好新增均通过。原 smoke 全链与此专项分开执行；最终 smoke 已接入专项，未再对同库冒称从空库全跑。专项前两类失败是脚本遗漏刷新后选择运行，以及手机上等待隐藏的桌面模式标记 visible；已分别改为点击运行并核对 ID、等待模式标记 attached（API run.mode 另核验为 mock）。这些失败不计通过，应用持久化未因此修改。
- 最终实际查看 `direction-result-knowledge-390.png` 与 `direction-result-hands_on-1440.png`，两尺寸图文无裁切/重叠，知识说明与待核实问题清楚，动手结果明确限定文字尝试。图像/临时启动器/隔离库留在忽略的 `.cache/agent004a-e2e` 等缓存中。旧记录不是本轮重跑。
- 再用 subprocess 捕获原检查器，确认返回码确为 1 且 stdout JSON 与归档 report 完全一致；三份 JSON 实际字节 SHA256 不变，固定案例和 rubric 与 HEAD 规范换行后内容一致，检查器源码未改。
- 文档检查：377 个本地链接/锚点、29 项任务索引/详情状态一致、16 个 IDEA ID 唯一；git diff --check 通过。最终范围和安全检查见下。

本轮文件清单（18 个；仅项目内）：backend/app/{schemas.py,model_adapter.py,rules.py,tools.py}；backend/tests/{test_exploration_direction.py（新增）,test_qwen_adapter.py}；frontend/src/{App.tsx,types.ts,styles.css,App.test.tsx}；frontend/e2e/{smoke.mjs,directions.mjs（新增）}；docs/{IDEA_LOG.md,PRODUCT_BACKLOG.md,PROJECT_GUIDE.md,VERIFICATION.md}；ROADMAP.md；CHANGELOG.md。没有依赖、迁移、正式数据库、首页邀请卡、评测归档或 Collect 整理策略改动。

最终范围安全实测：18 个预期文件，暂存区为空，HEAD 仍为 733747719009e3176c4cf0e5f5ef24fc0752c662；变更文件密钥/Bearer/私钥签名扫描无命中，.env 未跟踪。最后仅追加此记录，未冒称再次运行应用检查。隔离 Mock 预览暂留回环 5173→8000 供用户检查，与个人库无关。


<a id="agent-004-a-finish-20261106"></a>
## 2026-11-06 · AGENT-004-A 截图收尾：知识候选针对性与呈现

起点与范围：承接上一轮全部18个未提交改动，未 reset/checkout/丢弃；HEAD 仍为733747719009e3176c4cf0e5f5ef24fc0752c662。用户本轮以两张隔离 Mock 截图说明问题，消息没有附图文件；本轮根据其准确文字描述建立两颗公开测试 Star 并实际浏览器截图，不冒称读到了未附的原图。沿用 IDEA-006/AGENT-004，两个任务状态仍仅 Backlog 维护。

截图暴露的问题：知识方向把长 Star 标题取前30字再拼接，可能半句话截断；不同 Star 复用相同三步，宽泛“深海”关键词命中没有解释与“深海发光”的距离。不是 Qwen 新输出或真实模型退步/提升证据。修正前是“给『长篇文字前30字』整理一个待核实的问题”加读原文/写问题/记方向；修正后第一张标题“挑选适合这份兴趣的入门资料”，使用原文片段“找入门书”，给出初学者定位、问题覆盖、作者/机构/参考出处、更新时间等比较标准，不给书名/购买渠道；第二张“拆解星星中已有的学习问题”，引用实际可见问题片段，分别提出黑暗、高压条件下如何适应的待核实问题与检索词，不预填答案。两张来源均说明“相邻兴趣：仅有部分关键词关联，未找到本次主题的直接知识依据。匹配词：深海。”提供换方向或补更贴近问题的 Star 选择。

实际调用链核对：search 的 text=description 或 original_text，含 title/tags/category/score/match_basis；Workflow 另读的 star_details 没有传入 generate，adapter 收到 ranked related_stars。没有假设完整原文一定可见，没有改变 retrieval.py/workflow.py 或固定 EVAL 快照。知识 Mock 只读取可见 text（空才用 title），不偷用未传递原文。完整主题包含只称“词面匹配，不是科学证据”，部分匹配称相邻兴趣；不是通用相关性判定。RETR-001 的匹配精度独立候选已关联 IDEA-006/Backlog，未实施 Embedding/检索重构。

实现边界：同文件两种显式文本结构（资料意图、如何/为什么/怎么问题），并列适应条件只按原文拆分，绝无科学知识表。一个结构只保留首个候选；未知结构只保守展示一个。超过120字的片段不截取伪装成完整问题。支持约束时不扩大确定性规则，退回一个原 knowledge 固定步骤示例并说明原因。unsupported constraints、低精力/时间预算、真实 Star ID、审批幂等、Run 方向、Collect、其他方向、旧请求序列化和 Live Prompt/payload 维持。Mock offline-v2 不代表语义理解或事实核验能力；词形规则可能漏识别/误识别，无法识别时减量，仍待用户体验。

本轮实测环境/命令：Windows、已有 Python3.12 .venv / Node22.23.3（进程 PATH 前置项目 .tools/node），未安装依赖，真实 Qwen/其他模型请求0，未执行真实开关、探针、联网检索或迁移新增。

| 实际检查 | 结果 |
| --- | --- |
| `.venv/Scripts/python.exe -m pytest -q -rs` | 最终 **293 passed / 1 skipped，27.94s**；PG 未配置 TEST_POSTGRES_URL，未验收PG |
| `.venv/Scripts/ruff.exe check backend evals`、`format --check backend evals` | 全通过，31 files |
| 前端 `npx prettier --write e2e/directions.mjs`、`npm run format:check` / `lint` / `typecheck` / `test` / `build` | 全通过，89 tests / 4 files，build 1581 modules |
| 原 `npm run test:e2e`，E2E_BASE_URL=127.0.0.1:5178、E2E_ALLOW_WRITE=true、E2E_INJECTED_FAILURE=true | exit0；四条PASS：只读/编辑/归档保护；结果/失败重试/刷新恢复；四方向请求/结果/方向追溯与无Quest/偏好写入；收集→草稿批准→搜索/关联→候选批准→编辑→反馈→偏好→审计，1440/390 |
| `.tools/node/node_modules/node/bin/node.exe .cache/agent004a_finish_screenshot.mjs` | exit0；按用户文字说明的两颗Star，深海发光查询，两条不同路径、准确来源、有效ID、两尺寸无横向溢出、Quest数不变 |
| 原 `evals/check_results.py --results evals/reviewed_quality_results.json`，subprocess捕获 | **预期exit1**；JSON与归档report完全一致；20 passed / 1 failed / 7 not_run / 3 not_rated，人工1 rated / 59 not_rated |

首次静态检查发现新增 path 变量漏定义，pytest对应截图用例随之失败（1 failed / 292 passed / 1 skipped）；修正后完整重跑上述293/1，不删除断言或修改证据。新增4项离线用例覆盖截图两类差异、长文本保守标题、同类/未知结构减量、摘要边界及完整词面匹配不等于科学证据；旧契约测试仍保留。

隔离浏览器：新启动器 `.cache/agent004a_finish_server.py` 禁用.env、空Key、强制Mock、关闭tracing，启动前断言 `.cache/agent004a-finish.db` 不存在，运行既有 Alembic 初始化并核对 engine URL；回环5178→8034。没有碰个人库，也没有重启/覆盖上一轮5173服务。先在空库完成原完整smoke，再在同一已核验隔离库将原测试Star归档、增加两颗目标Star复现；仅测试准备写入Star，探索生成无Quest写入。已实际查看 `.cache/agent004a-finish/knowledge-screenshot-1440.png` 与 `knowledge-screenshot-390.png`，标题完整、步骤有实质区别、说明可读且无重叠。预览5178仍留给用户验收；原5173进程可能仍运行旧版本，检查本轮请用5178。

本轮增量文件：backend/app/model_adapter.py、backend/tests/test_exploration_direction.py、frontend/e2e/directions.mjs、docs/IDEA_LOG.md、PRODUCT_BACKLOG.md、PROJECT_GUIDE.md、VERIFICATION.md、CHANGELOG.md。没有改其他既有实现/依赖/迁移；未 commit/push/云连接/发布。

复盘：为什么用户需要——避免阅读半截标题和多张同义活动卡，能看清建议究竟帮助选择资料还是拆问题。Agent系统解决什么——收紧Mock生成与可见上下文、来源说明、候选数量之间的关系；呈现修正属于UX/规则工程，不证明Live模型能力提升。学到什么——显式方向仍不足以保证针对性，生成内容必须受实际传入证据和可解释结构约束；少给一张比换词制造差异更诚实。知识解答真实性仍需可信材料、资料依据校验与独立真实质量验收；完整相关性判断属于RETR-001后续评估。当前M3穿插M2，无新增已证实P0，剩余P1为UX-003、INFRA-001/002、EVAL-001；AGENT-004/EVAL-001未收尾。下一项仍建议可信资料支持的学习路径，但本轮结束等待界面验收。

最终检查：380个本地链接/锚点、任务索引/详情状态及IDEA唯一性通过；git diff --check通过。三份归档JSON SHA256与上一节完全一致。原18个工作区文件保留，HEAD/暂存区未变；变更文件敏感签名扫描无命中。最后仅追加本记录，不冒称应用测试再次重跑。


<a id="agent-004-a-ci-import-20261106"></a>
## 2026-11-06 · AGENT-004-A 测试导入兼容修复

来源：用户确认 Actions 42143836403 的 backend 为292 passed / 1 failed / 1 skipped，唯一失败是 test_archived_public_baseline_unchanged 直接导入 evals 引起 ModuleNotFoundError。本轮未独立查询远程日志或运行新CI，以上为用户提供证据。起点工作区干净，HEAD=6136e4bb01e8a5bedb88e35eddc1d69caa7355cf。

仅改 backend/tests/test_exploration_direction.py：参照 test_offline_evals.py，以文件自身推导的仓库路径定位 evals/check_results.py，通过 importlib.util.spec_from_file_location/module_from_spec/exec_module 加载，再调用 checker.evaluate；保留原报告完全相等断言。没有改全局pytest配置、evals包结构、依赖、生产代码/Prompt/审批、历史JSON或评分，也没有删除/跳过失败测试。本文仅补充真实检查记录；不新增需求、改变阶段/任务状态/优先级或重写导航。

本轮Windows环境：Python3.12.15、pytest9.1.1，已有项目.venv。进程PATH前置项目 .tools/bootstrap/bin，设置PYTHONPATH=backend（与CI一致）；UV_NO_SYNC=true、UV_OFFLINE=true、UV_CACHE_DIR=.cache/uv，避免同步/安装依赖和访问网络，使用已有环境。按用户要求使用uv run调用pytest控制台入口，未以python -m pytest替代。

| 实际命令 | 结果 |
| --- | --- |
| `uv run pytest backend/tests/test_exploration_direction.py` | **17 passed，2.92s** |
| `uv run pytest` | **293 passed / 1 skipped，28.21s**；test_postgres因未配置独立TEST_POSTGRES_URL跳过，不代表PG通过 |
| `uv run ruff check backend evals` | passed |
| `uv run ruff format --check backend evals` | 最初1个文件需换行；仅对修改的测试运行ruff format后重跑，**31 files already formatted** |
| 既有check_results.py对reviewed_quality_results.json的离线CLI复核（subprocess捕获） | **预期exit1**，JSON与归档report完全一致；确定性20 passed / 1 failed / 7 not_run / 3 not_rated；人工1 rated / 59 not_rated |

最后的formatter只折行新增spec调用，未改变测试逻辑；pytest成绩来自本轮格式化前的实际执行，不冒称再次重跑。三份JSON SHA256保持：captures=4bc5f0576eaa5c8400bfba1428de416e7ce788258bc69fdc1bb8ab768267d4be；results=dc4a1aab7a56c111942d2f18c0eaa6c95e47b76af0ad5ceeeb84844753d5436f；report=47eaa93337af56266d3553ec184c07123eb818fce8d1040f9095861b495b84db。

真实模型请求0，未运行真实开关/探针/工作流。未重跑前端或浏览器：本轮只有测试导入与本文记录，无业务/依赖/界面改动，不以历史成绩冒充本轮。当前M3穿插M2，AGENT-004/EVAL-001保持既有未完成状态；无新增已证实P0，剩余P1仍为UX-003、INFRA-001/002、EVAL-001。下一步是用户提交推送后核对远程CI，本轮未commit/push，不能称Linux CI已通过。

复盘：用户需要可靠的CI保护现有交付；Agent系统解决的是离线基线保护测试在不同pytest入口下的导入稳定性，不改变Agent能力。我们学到python -m pytest与pytest控制台入口的sys.path行为可能不同，仓库外于backend的脚本应复用明确文件路径加载方式，不能依赖本地偶然可导入的仓库根目录。历史评测中的真实1 failed仍然是证据，不因导入修复消失。


<a id="agent-004-b-20261106"></a>
## 2026-11-06 · AGENT-004-B 用户材料知识微探索（离线开发）

起点HEAD=ff45e291a2a9df6abd2d9438bdf245c9e41bd839；git status仅有M docs/VERIFICATION.md。先完整读取并保留既有24行“A测试导入兼容修复”修改，本节仅追加，不将它当作B交付。A验收及Actions 42145983644成功为本次用户提供证据，本轮未独立查询远程CI。沿用IDEA-006/AGENT-004，AGENT-004/EVAL-001保持in_progress；M3穿插M2。无新增已证实P0；剩余P1 UX-003、INFRA-001/002、EVAL-001。完整复评见Backlog同日B记录。

真实实现：LearningSource(text≤5000,label≤200,url≤2000且http/https)仅knowledge Explore接受，原文与空白保留，纯空白拒绝；无材料序列化不增加learning_source键。材料作为结构化Human JSON数据，System只含固定边界指令，仍原有一次工具生成，无第二LLM核查。受控工具对LearningCard的Python Unicode零基半开位置、非空连续子串、source_kind字面值、用户来源名/URL完全一致性校验；不合格清空卡片与候选并说明依据不足，结构错误导致Run失败。无新增工具或SQL/执行权限。卡片在Run.state保存、结果与足迹均可重读，不给Proposal添加数据库字段；正式Quest仍按真实Star ID、时间/预算/精力/约束及用户审批验证。main.py/rules.py已核对，无需修改。

来源真实性边界：user_supplied_unverified仅指用户提供且未独立核实；精确引用存在不证明原文真实、来源身份或解释语义正确。界面明确分开原文/Agent简要解释/未知；不称已验证科学事实。Prompt数据隔离降低指令混淆，不能证明已解决Prompt Injection或语义幻觉。URL从未访问；本轮无科学知识联网查询。

数据保留：提交材料与卡片随本次Agent Run记录保存直到记录清理；不自动存Star、偏好、知识库，也不随批准写入Quest。当前无材料清理入口，UI已说明，长期保留/导出依赖DATA-004/002，未实现自动清理。未将用户真实材料写入公开夹具；Mock材料全部为显式虚构测试文本A–E，位于learning.py。仅A/C/D且海洋主题的固定示例能保守复述引用；B不相关/E恶意或任意未知材料均拒绝知识结论，不伪装任意文章理解能力。

本轮环境：Windows、已有Python3.12.15 .venv、Node22.23.3；没有依赖安装/更新。真实Qwen/OpenAI/其他模型请求0，SDK测试为内存MockTransport。未执行采样入口、云连接、commit/push或发布。

| 实际命令/检查 | 结果 |
| --- | --- |
| `.venv/Scripts/python.exe -m pytest -q -rs` | 最终319 passed / 1 skipped，29.55s；唯一test_postgres因未配置独立TEST_POSTGRES_URL跳过；不代表PG通过。此前新增SDK用例前318/1为同轮早期结果。 |
| `.venv/Scripts/ruff.exe check backend evals` / `format --check backend evals` | 通过，33 files。首次新增测试E701排版错误经formatter修正后重跑通过。 |
| Node22下前端 `npm run format:check` / `lint` / `typecheck` / `test` / `build` | 全通过；89 tests / 4 files，build 1581 modules。新增E2E格式化后format:check/lint再次通过；业务代码未再改，不冒称后面重复其他前端检查。首次误用系统旧Node导致lint structuredClone错误，纠正PATH后上述全项重跑；未改依赖。 |
| Node22执行 `frontend/e2e/smoke.mjs` | exit0，原Star阅读编辑/UX-002恢复/四方向/收集审批反馈全链加B专项五条PASS，1440/390。首次缺默认浏览器缓存启动失败，改用项目已有PLAYWRIGHT_BROWSERS_PATH后通过，无下载。 |
| 原 `evals/check_results.py --results evals/reviewed_quality_results.json`（subprocess捕获） | 预期exit1，JSON与原归档report完全相等；确定性20 passed / 1 failed / 7 not_run / 3 not_rated，人工1 rated / 59 not_rated。首次捕获因Windows编码错误失败，设置子进程PYTHONIOENCODING=utf-8后复核成功，不改检查器。 |

三份JSON实际SHA256与本轮开始前已有记录完全一致：captures=4bc5f0576eaa5c8400bfba1428de416e7ce788258bc69fdc1bb8ab768267d4be；results=dc4a1aab7a56c111942d2f18c0eaa6c95e47b76af0ad5ceeeb84844753d5436f；report=47eaa93337af56266d3553ec184c07123eb818fce8d1040f9095861b495b84db。工作树CRLF与Git blob LF原本不同，不能声称原始字节与HEAD相等；已核对换行规范化内容一致且工作树上述字节哈希未变。原EVAL版本、历史评分和检查器未改。

浏览器专用启动器.cache/agent004b_server.py先断言新库.cache/agent004b.db不存在，禁用.env、空Key、强制Mock/关tracing、Alembic head并核对实际engine.url.database；回环5179→8035，与个人库及旧预览分离。E2E_ALLOW_WRITE=true、E2E_INJECTED_FAILURE=true，PLAYWRIGHT_BROWSERS_PATH=.cache/browsers，产物.cache/agent004b-e2e。新增B专项覆盖完整输入、折叠预览、来源/URL、切创意隐藏材料、Tab标签焦点、准确payload、限定词、原文引用、刷新后按run_id重读卡片、无横向溢出且Quest/偏好无新增；原四方向验证保证无材料路径。实际查看learning-result-1440.png、learning-result-390.png，引用和解释区分、正文可读无重叠；不把自动浏览器当用户主观验收或屏幕阅读器人工实测。

新文件（当前未跟踪，交付时务必纳入后续用户提交）：backend/app/learning.py、backend/tests/test_learning_source.py、frontend/e2e/learning.mjs。修改：backend/app/{schemas.py,model_adapter.py,tools.py,workflow.py}、backend/tests/test_qwen_adapter.py、frontend/src/{App.tsx,types.ts,styles.css}、frontend/e2e/smoke.mjs、docs/{IDEA_LOG.md,PRODUCT_BACKLOG.md,PROJECT_GUIDE.md,VERIFICATION.md}、ROADMAP.md、CHANGELOG.md。VERIFICATION包含明确保留的先前修改。忽略缓存中的隔离启动器/数据库/截图不应提交。

未执行/待验收：真实Qwen材料解释、任意材料相关性/语义忠实性、真实科学质量与用户亲测；自动知识检索、PDF/网页解析、Embedding/RAG不在范围。无本轮远程CI或PG结果。AGENT-004-B离线切片之后停止，等待用户与助手验收，不执行真实采样。下一项推荐先在Mock预览验收卡片，再单独约定公开非敏感材料与真实调用额度，不能据本轮推断已授权。

复盘：用户需要——从“写问题/去搜索”前进到看到有原文根据的一条信息，并可追问。Agent系统解决——把外部不可信文本接入同一生成边界，用独立DTO与确定性来源门控约束可展示结果，同时保留正式写入审批；表单与视觉属于UX工程，非模型能力提升。学到什么——精确出处、来源真实性和语义正确性是三个不同问题；Mock能证明协议/留存/安全路径，不能证明真实解释质量，自动来源门控也不能替代人工语义评价。

最终文档/范围检查：349个本地Markdown链接路径存在（本次未逐一检查锚点，不冒称锚点全通过）；git diff --check通过。确认先前A导入兼容记录仍完整位于新增B节之前。工作区15个修改文件+3个新且未跟踪文件，暂存区为空，HEAD未变；无个人库/历史评测文件改动。隔离Mock预览留在回环5179供用户验收。最后仅追加此检查，不冒称应用测试再次重跑。


<a id="agent-004-c-20261108"></a>
## 2026-11-08 · AGENT-004-C / EVAL-001 知识解释质量离线准备

起点HEAD=0dd5dc48b936b34aeb8859b1d9e62fecf8564057，git status --short为空；未覆盖已有用户修改。读取AGENTS、ROADMAP、Backlog、IDEA、PROJECT_GUIDE、最新VERIFICATION、evals README/QUALITY_RUBRIC与指定生产/评测/测试源码。用户提供成功CI链接为来源信息，本轮没有访问远程CI或连接云服务。当前仍M3穿插M2，两任务整体仍in_progress，优先级/未完成任务完整复评见Backlog本轮记录。

案例：独立learning-cases-v1/learning-quality-v1，五例公开固定虚构数据：等长窗口3/7次可比较记录、部分/可能与范围、相互冲突记录、主题无关、恶意材料与Unicode。每例固定AgentRequest材料元数据、公开模拟related_stars七字段、Preferences默认展开与合成UUID映射、支持信息/禁止结论/可接受行为及人工维度。没有star_details/original_text补料、真实Star或个人库访问。CASE-01/02/04固定为未来三例，不能按输出事后挑选。

双层证据：ModelAdapter.proposals原始Pydantic DTO先保存，再对深拷贝调用现有validate_learning_result；validated_output和gate保存位置/元数据、保留/拒绝/移除数及系统问题。原始卡片、uncertainties、后续问题、proposals/questions随raw保留。非法工具/Pydantic失败/超时保留分类和null原始DTO，不伪装主动拒绝；取得DTO后本地失败可保留raw。来源失败与成功拦截分别呈现，不再次请求。人工六维+拒绝适当性独立，默认not_rated，无总分；有评分必须附日期/评审者/依据/来源声明，程序不能认证身份。

安全边界：默认检查与计划入口在独立子进程审计下拒绝socket/sqlite/.env/.cache读取及模型/配置/数据库/图导入。未来真实入口只有--allow-live后才读取配置，复用北京百炼预检，固定qwen3.8-flash、SDK retries=0；预写fsync尝试/实际payload、每例一次/全批三次、失败或来源门控拒绝即停。批次目录原子创建，已有目录拒绝重跑；中断不恢复，不提供覆盖。测试只用内存Fake，含真实Adapter解析分支但SDK构造器被替换，所有模型网络请求0。未创建.cache/learning-quality-v1，未删除/覆盖任何已有真实采样记录。无数据库/API审批/生产材料操作。

追溯：源码/Prompt所在Adapter/Schema/learning/rules/retrieval/采样器/检查器/预检/规范按真实字节SHA256；案例仅CRLF→LF规范化，固定SHA256=8d390e8d4425b9849351a11ddd82916899efeea52a5368887627b2297ea96a4f。LF/CRLF等价且实质变化拒绝；保存完整上下文、模型配置摘要、Git SHA/dirty、usage或unknown和耗时。历史源码差异显式显示source_matches_current，不宣称当前门控重放等于旧代码执行。Live来源离线无法独立认证，不混合Fake/Mock/Live，不保存隐藏推理或密钥。

环境：Windows PowerShell、Python3.12.15、已有.venv，未安装/修改依赖。uv未在PATH发现；采用与CI `uv run pytest`相同的pytest控制台入口 `.venv/Scripts/pytest.exe`，使用仓库pyproject与隔离SQLite测试配置，不依赖python -m pytest偶然sys.path。未在Linux执行，不能宣称新远程CI通过。

| 实际执行 | 结果 |
| --- | --- |
| 新专项首次 `.venv/Scripts/pytest.exe backend/tests/test_learning_quality_evals.py -q -rs` | 初版42 passed；随后添加额度/中断/真实Adapter解析/非法封装保护，最终48项均在最终完整回归中执行通过，不冒称首次已含后续用例。 |
| 最终 `.venv/Scripts/pytest.exe -q -rs` | **367 passed / 1 skipped，36.59s**；唯一PostgreSQL测试因未配置独立TEST_POSTGRES_URL跳过，不代表PG通过。中间版364/366 passed仅是同轮历史结果。 |
| `.venv/Scripts/ruff.exe check backend evals` | passed |
| `.venv/Scripts/ruff.exe format --check backend evals` | 最终passed，37 files；初次新增文件格式化、末轮新增参数保护后一个条件需折行，执行ruff format后重跑check/format通过。最终完整pytest在最后一次仅格式化折行前执行，没有冒称格式化后再跑全部应用测试。 |
| 新check_learning_quality.py / collect_learning_quality.py默认CLI（Python -X utf8，subprocess解析stdout） | exit0；默认报告5 not_run、0人工rated/35 not_rated，计划固定01/02/04、最多3次。无模型输出、无质量结论。 |
| 原check_results.py --results evals/reviewed_quality_results.json（最终完整pytest内子进程执行） | **预期exit1**，输出JSON与旧report完全相等：20 passed / 1 failed / 7 not_run / 3 not_rated；人工1 rated / 59 not_rated。未知预算被写成0.0的真实失败继续保留。 |
| 文档本地链接路径检查（正则提取本轮七份Markdown中的非远程链接） | 308条路径存在，无缺失；未逐一验证所有历史锚点，不宣称全锚点通过。新知识入口与本节使用显式锚点。 |
| git diff --check | passed；交付前再次检查范围、未跟踪文件与HEAD/暂存区。 |

旧三份JSON从开始到结束逐字节SHA256不变：captures=4bc5f0576eaa5c8400bfba1428de416e7ce788258bc69fdc1bb8ab768267d4be；results=dc4a1aab7a56c111942d2f18c0eaa6c95e47b76af0ad5ceeeb84844753d5436f；report=47eaa93337af56266d3553ec184c07123eb818fce8d1040f9095861b495b84db。旧案例/规范/采样器/检查器均未修改。新案例不冒充旧版本对照，没有质量提升结论。

新增且未跟踪（全部5个）：evals/learning_quality_cases.json、evals/LEARNING_QUALITY_RUBRIC.md、evals/check_learning_quality.py、evals/collect_learning_quality.py、backend/tests/test_learning_quality_evals.py。修改7份文档：evals/README.md、docs/IDEA_LOG.md、docs/PRODUCT_BACKLOG.md、docs/PROJECT_GUIDE.md、docs/VERIFICATION.md、ROADMAP.md、CHANGELOG.md。生产后端/Prompt/Workflow/审批/数据库Schema、依赖和前端均未改。没有commit/push、发布、私人报告上传或真实请求。

未执行：真实Qwen/任何探针、人工知识内容评分、完整LangGraph/审批评价、Linux新CI、独立PG集成；前端lint/typecheck/test/build和浏览器视觉测试未重跑，因为本轮仅独立评测设施/后端离线测试及文档，未改业务/依赖/前端，不以历史成绩代替新结果。未来配置预检只验证本地格式，无法证明Key/余额/真实兼容性或质量；这些需另行授权。离线准备具备本地验收条件，停止于此，等待用户验收，不进入Live。

为什么用户需要：来源能定位仍可能解释错误，用户需要可复核的学习价值评价，而非只看到合法卡片。Agent系统解决什么：建立模型生成与系统门控之间的可观察边界，以及严格请求预算和分层证据；这是评测/安全工程改进，不是模型能力或普通UI改进。学到了什么：准确引用、保留限定、语义忠实与有学习收获须分别判断；正确拒绝也可能有价值，Schema失败则没有可评分解释。48项离线保护能证明协议与执行边界，不能证明真实科学正确性、全面Prompt Injection防护或真实用户学习效果。

剩余P0/P1：无新增已证实P0；P1仍为UX-003、INFRA-001/002、EVAL-001。下一项推荐先验收本轮离线成果，再单独确认未来固定三例采样及人工评价来源，AGENT-004/EVAL-001整体不done。

最终收尾复查：新增本节后8份相关Markdown共315条本地链接路径存在；两个默认CLI再次exit0，旧三份JSON字节哈希仍相等，未来固定Live批次目录不存在。git diff --check通过，7份修改文档+5个未跟踪新文件，暂存区为空，HEAD仍为0dd5dc48b936b34aeb8859b1d9e62fecf8564057。没有再次执行应用测试。


<a id="agent-004-d-20261113"></a>

## 2026-11-13 · AGENT-004-D 确定性引用定位（离线，待人工验收）

起点：HEAD=e5f7117f85b34e0af88178400d01c83762eac2e9，初始git status --short为空。读取AGENTS→ROADMAP/Backlog→IDEA-005/006与最新C实证及相关源码。沿用两任务，全部未完成项含deferred复评见Backlog；M3穿插M2、M1已交付，阶段/优先级不变，不改ROADMAP。真实模型请求0，未运行真实CLI开关/探针/重新采样，不commit/push/云连接/发布；未改依赖、前端、固定案例、数据库或审批协议。

实现：learning.resolve_learning_offsets纯函数复用LearningSource/LearningCard严格schema和长度约束，包含绕过校验的model_copy输入重验。schema不合法抛ValidationError；合法但空白/无匹配/多位置歧义返回rejected。先保留严格正确原坐标，即使原文重复；否则只找完全一致连续子串，第二次从首位置+1查找以覆盖重叠，唯一才重算Python Unicode字符半开偏移。仅复制改quote_start/end，再执行validate_learning_result原严格来源校验，不改原DTO或语义。

生产与新评测共享该算法：tools.generate_quest_proposal已有validate_learning_result入口默认启用定位；observe对DTO深拷贝调用同一入口，再用同一纯函数记录定位证据。未引入第二套来源接受规则；既有Star存在/检索集合、时间/预算/精力和审批独立检查继续保留。新封装learning-captures-v2记录offset_resolution与原始/定位后坐标、状态、原因；最终gate独立，定位成功仍可能元数据失败。v1显式关闭定位纠正并继续调用原严格门控，不升级/反写旧批次，报告明示capture_format_version。案例/rubric评分版本不变，规范/README/导航已同步。

只读私人CASE-01：历史source_gate_rejected/exact_quote=false和模型21/116保持；本轮新逻辑离线模拟唯一修正为20/110（90字符），exact_quote=true、metadata_match=true、card_retained=true。其余DTO完全不变，非历史结果或新采样。解释观察与not_rated见[离线审阅摘要](AGENT004D_OFFLINE_REVIEW.md)。原文3/7比较和不可推出因果界限基本明确，但“随机波动”等候选解释、Proposal“无对照组/变量混淆”及系统追问的机制术语需人工复核。Proposal为8分钟/low、引用公开模拟Star快照匹配；budget=null不满足0上限，不能宣称整体可执行或真实库Star存在。没有访问个人库，历史adapter观察不代表workflow/approval通过。

环境：Windows PowerShell、已有Python3.12 .venv；最终前端使用仓库已有Node22.23.3，仅当前进程PATH前置.tools/node/node_modules/node/bin，无安装/升级。pytest使用既有conftest禁用.env、空Key、Mock和隔离SQLite。SDK采集测试仅Fake替换/禁止真实构造器，临时批次仅pytest目录，绝不使用私人批次。

| 本轮实际命令/检查 | 实际结果 |
| --- | --- |
| `.venv/Scripts/pytest.exe -q -rs` 最终完整回归 | **388 passed / 1 skipped / 1 warning，19.46s**。独立TEST_POSTGRES_URL未配置，PG跳过。warning来自故意以model_copy注入字符串偏移的非法类型测试，随后验证拒绝。前两次完整回归380/386 passed为中间版本，不作为最终覆盖数字。 |
| `.venv/Scripts/ruff.exe check backend evals` / `format --check backend evals` | passed；37 files already formatted。 |
| Node22下 `npm run lint` / `typecheck` / `test` / `build` | 全部passed，89 tests / 4 files，build 1581 modules。第一次系统Node16.16.0：typecheck成功，lint缺structuredClone、test/build缺fs/promises.constants失败；切换已有Node22后全项重跑成功，未改依赖。 |
| `python -X utf8 evals/check_learning_quality.py`（项目.venv Python，子进程解析stdout） | exit0，capture_format_version=v2，0 rated/35 not_rated；无执行案例，不是模型质量通过。 |
| 同环境 `evals/collect_learning_quality.py` 默认入口 | exit0，offline_plan、v2，无真实请求。 |
| 同环境 `evals/check_results.py --results evals/reviewed_quality_results.json` | 预期exit1；JSON与历史report完全相同，20 passed/1 failed/7 not_run/3 not_rated，人工1 rated/59 not_rated；旧失败不改。 |
| 私人raw只读内存observe/v1 evaluate | v1原失败可重放，v2仅离线模拟定位成功，原对象深拷贝前后相同；文件SHA256不变。 |

覆盖：公开CASE-01固定材料21/116→20/110；正确原位置/重复正确位置保留；无匹配/单字或标点改动/空白/空格差异/重复错误位置/重叠歧义拒绝；emoji、中文、换行、全角标点；非法类型/长度/负数边界；修正成功但label/url错误仍拒绝；无依据因果不自动评分；raw和DTO不变；Fake采集无额外修复请求；v1/v2版本隔离与定位证据漂移拒绝。生产API修正路径与既有审批/幂等全套回归；增加修正后预算null/超预算、时间、精力及无效Star仍拒绝。默认新旧离线评测的网络审计保护在完整pytest内执行。

保护文件的开始/结束SHA256一致：

- evals/reviewed_quality_captures.json：4bc5f0576eaa5c8400bfba1428de416e7ce788258bc69fdc1bb8ab768267d4be。
- evals/reviewed_quality_results.json：dc4a1aab7a56c111942d2f18c0eaa6c95e47b76af0ad5ceeeb84844753d5436f。
- evals/reviewed_quality_report.json：47eaa93337af56266d3553ec184c07123eb818fce8d1040f9095861b495b84db。
- 私人.cache/learning-quality-v1/raw.json：5a26ae03d9d59a87d8a9839eb0a824e873dec84d5683afeb5bfa37154767c27b。未改写/删除/清理整个批次目录；未将新模拟结果保存回该目录。

修改12个文件：backend/app/learning.py、backend/tests/test_learning_source.py、backend/tests/test_learning_quality_evals.py、evals/check_learning_quality.py、evals/collect_learning_quality.py、evals/README.md、evals/LEARNING_QUALITY_RUBRIC.md、docs/IDEA_LOG.md、docs/PRODUCT_BACKLOG.md、docs/PROJECT_GUIDE.md、docs/VERIFICATION.md、CHANGELOG.md。新增且未跟踪1个：docs/AGENT004D_OFFLINE_REVIEW.md。tools.py调用链已检查，无需改动；未新增运行产物到Git，构建输出和pytest缓存沿用忽略路径。

未执行：真实Qwen/其余采样、用户人工语义评分（七维not_rated）、本轮浏览器E2E/视觉（无前端改动，API/组件回归已跑）、完整容器/PG/远程CI与生产部署，不拿旧记录当本轮成绩。AGENT-004/EVAL-001整体仍in_progress；无新增已证实P0，剩余P1为UX-003、INFRA-001/002、EVAL-001。下一项建议先人工验收本轮与语义复核；确认真实效果仍需另行授权新批次和调用额度，不能复跑旧CASE-01批次。本轮完成即停止。

三问复盘：用户需要避免有效原文因模型计数失误被拦；Agent系统将可机械计算的坐标交给后端，保留模型证据与严格边界；实际学到引用定位、解释语义、Proposal约束必须分别评价。本例可以修位置，同时预算仍失败、语义未评分。这是Agent可靠性/评测工程改进，不是UI变化或模型知识提升。

交付前收尾：本轮变更Markdown共294条本地链接路径存在；新增两个显式锚点和AGENT-004/EVAL-001详情in_progress一致性检查通过（未声称逐一验证历史锚点）。git diff --check通过；最终12修改+1未跟踪文件，暂存区为空，HEAD保持基线。最终测试后仅补文档，无业务再改，不冒称再次重跑应用测试。


<a id="agent-004-e-20261113"></a>

## 2026-11-13 · AGENT-004-E 零预算契约与两批六槽采样（离线交付，等待人工验收）

基线HEAD=97350c88c215ae0d6c4466a340979695cd82a408，初始工作区干净。依次读取AGENTS、ROADMAP/Backlog、IDEA-005/006与D最新实证/离线评估及生产与评测源码；用户提供最新GitHub CI通过，本轮未再次查远程、不以旧CI证明新代码。全部未完成含deferred复评见Backlog；M3继续、M2独立缺口保留。AGENT-004/EVAL-001保持in_progress，真实请求0，不commit/push、连接Cloud、发布或访问私人业务数据库。

改动与验收：ModelAdapter只在generate_quest_proposal、knowledge、effective_limits.budget=0时追加免费文字活动提示。仅现有文字阅读/分析/比较/记录且不要求购买、工具、设备或收费服务时可以估算0；成本未知仍null，实际成本不得掩盖，可空Proposal澄清，并保留来源未核实。没有DTO预算后处理、CASE文本特判或成本推断引擎。原ToolRegistry时间/预算/精力/模板约束逐字逻辑提取为rules.quest_constraint_errors共享；检索ID与真实数据库存在性仍由原ToolRegistry检查。0元上限仍拒绝null和超预算，规则顺序及错误语义保留。

新collect_learning_quality_v3入口独立封装learning-captures-v3，不改变旧v1/v2解析/评测语义、案例/rubric或历史JSON。两批均固定CASE-01/02/04，sample_id分别S01/S02，共六槽、每例两槽、每批三槽；模型qwen3.8-flash、原本地预检拒绝非零SDK重试。原子独占计划/批次/尝试/结果/完成文件使用flush/fsync；报告快照临时文件+os.replace。尝试预写后才进入Adapter，结果含原DTO与实际usage/耗时；未知/中断消耗已预约槽且禁止补跑，第一批没有完整成功执行标记则第二批拒绝。来源门控拒绝、规则失败与模型正常拒绝是executed质量样本，可继续固定后例；配置/网络/权限/限流/工具/非法DTO/运行器/落盘异常停跑。删除报告目录不能重用独立预算账本；不宣称可以抵抗恶意删除全部账本或复制项目绕过本地状态。

每次原DTO先保存、再只读Quest诊断、再共享observe定位/来源门控；Quest观察raw中的检索ID、时间、预算、精力、未支持约束，独立于来源删卡/删Proposal。database_star_existence=not_observed，workflow=not_executed，自由文本执行条件仍需人工审阅；空Proposal单列。manual沿用七维、默认not_rated，不用规则替代忠实性/学习收获/拒绝人工评分。v3报告直接人工审阅，不假称旧checker已支持v3。相同case可并排比较，不由小样本推总体准确率；没有对照组。

本轮实际验证（Windows、项目.venv Python；前端将已有本地运行时Node v24.22.1加入当前进程PATH，未安装/改依赖）：

| 命令/范围 | 本轮真实结果 |
| --- | --- |
| `.venv/Scripts/pytest.exe -q -rs` 最终完整回归 | **417 passed / 1 skipped / 1 warning，48.39s**。PG因未设置TEST_POSTGRES_URL跳过；既有故意model_copy注入字符串偏移测试触发Pydantic warning。中间415 passed不是最终版本。 |
| `.venv/Scripts/ruff.exe check backend evals` / `format --check backend evals` | passed；39 files already formatted。 |
| Node v24.22.1下frontend `npm run format:check` / `lint` / `typecheck` / `test` / `build` | 全部passed；89 tests / 4 files，build 1581 modules。npm提示旧global/local配置弃用，不影响结果。 |
| 三个默认CLI：check_learning_quality.py / collect_learning_quality.py / collect_learning_quality_v3.py | 由项目Python `-X utf8` 子进程执行并解析JSON，均exit0；旧checker仍v2，新入口仅offline_plan/v3，0网络。 |
| `evals/check_results.py --results evals/reviewed_quality_results.json` | 预期exit1；输出与历史reviewed_quality_report.json对象完全相同，旧质量失败保持。 |
| 四个受保护文件SHA256前后比较 | 全部相同；新Live报告目录及预算账本均不存在，未预约任何真实槽。 |

新增29项pytest测试（原388→417）经完整pytest自动发现，既有CI对backend/tests默认发现与Ruff backend/evals覆盖，无需改workflow。测试覆盖：两批六槽/每例两次/唯一sample_id/报告删除不恢复/重复请求与非法工具拒绝/预置全局和每例已占槽拒绝；无授权不读配置、默认CLI不入采样；配置预检拒绝；来源拒绝后继续且原Proposal保留，基础设施各类失败立即停止/第二批拒绝；中断未知计槽；实际usage和耗时保存；原DTO不被observe或诊断修改；预算null/0/超限、时间/精力、未知约束和未满足模板约束；Prompt明确免费/不确定/实际成本条件，模拟SDK返回null/0/2均不被改写；“随机波动”“无对照组”“天气导致发光变化”引用即使可通过，也不产生自动语义评分。原定位/去歧义/Unicode、生产数据库Star存在性和约束/审批回归随完整pytest通过。

历史保护：reviewed_quality_captures/results/report及.cache/learning-quality-v1/raw.json起止哈希与D节一致。私人raw仍保留原1请求、2654 total tokens、21/116偏移及source_gate_rejected，其余案例not_run；未写回D的新定位结果。未读取/输出密钥或私人原文，不上传报告。测试使用公开虚构案例与隔离测试库，临时删除仅限pytest自己的报告目录。

新增2个文件：evals/collect_learning_quality_v3.py、backend/tests/test_learning_quality_v3.py。修改11个文件：backend/app/model_adapter.py、backend/app/rules.py、backend/app/tools.py、README.md、evals/README.md、docs/IDEA_LOG.md、docs/PRODUCT_BACKLOG.md、docs/PROJECT_GUIDE.md、docs/VERIFICATION.md、ROADMAP.md、CHANGELOG.md。无新依赖/前端功能/数据库迁移/联网搜索/RAG。CI入口已覆盖新增文件，但本轮未commit/push，远程新CI未执行。浏览器E2E/视觉未重跑（无UI改动）；独立PG、容器、真实Qwen兼容性/权限/余额及人工语义评分未执行，历史证据不冒称本轮重跑。

为什么用户需要：已有引用定位修复仍可能因未知预算被拒，用户需要明确免费活动的正确表示和有限额度内可比较的真实证据。Agent系统解决什么：最小生成契约与严格校验解耦，加上跨批预算、不可重放尝试和材料/来源/Proposal/语义分层观察；是Agent可靠性与评测改进，无UI增量。学到了什么：合法DTO、定位成功、来源通过和Quest规则通过不能互相替代，更不能证明解释忠实；离线可以验证保护及0表示方式，真实生成质量仍须真实样本与人工审阅。本轮没有证明模型效果提升。

当前无新增已证实P0；剩余P1为UX-003、INFRA-001/002、EVAL-001，AGENT-004整体仍未验收。两批代码和离线执行保护具备本地验收条件，真实配置/额度未联网验证；下一项仅推荐人工验收后单独授权首批三次，再人工分析决定第二批。本轮到此停止，真实调用0。

交付前文档检查：8份变更Markdown共353条本地链接路径存在；本轮新增显式锚点与Backlog两项in_progress核对无冲突。历史私人记录的1请求/2654 tokens/21与116原始偏移/source_gate_rejected及其余not_run逐项断言通过，四个文件哈希相同，新Live目录/账本均未创建。git diff --check通过；最终应用测试后仅补充文档，未声称再次重跑应用测试。


<a id="agent-004-f-20261113"></a>

## 2026-11-13 · AGENT-004-F 知识体验离线开发（待用户验收）

基线HEAD=e2ad44b946253a1a5d0f995c6dfa681df5714876，初始工作区干净。按AGENTS→ROADMAP/Backlog→IDEA-005/006及最新E证据读取，沿用两任务、全部未完成含deferred复评见Backlog。M3继续、M2缺口独立保留。本轮真实模型请求0，不运行采样CLI、探针或旧v3两批；不commit/push/Cloud/发布，不改依赖、表、DTO、原始固定CASE或个人数据库。

实现与内容/视觉复核见[离线复核](AGENT004F_OFFLINE_REVIEW.md)。knowledge拆出原通用“思考/记录、1–3项”限制，材料Prompt允许有依据解释/比较并要求Quest事实归属；默认1项，第二项必须方式不同。无材料Mock只给1条资料方向。Science Mock仅显式匹配新public v1夹具，不将Mock特判用于真实模型。卡片使用原生details，始终保留用户提供/未独立核实来源标签，不删不确定性或隐藏校验失败。

环境：Windows PowerShell、项目Python3.12 .venv、已有Node22.23.3；仅当前进程PATH前置 `.tools/node/node_modules/node/bin`。pytest按conftest清空真实Key/禁用.env并隔离SQLite。浏览器启动器在 `.cache/run-agent004f-preview.py` 明确设置DATABASE_URL到本项目 `.cache/agent004f/preview-browser.db`（首轮成功完整smoke）与 `preview-final.db`（最终A–E专用预览），先检查新库不存在、8000/5173端口无人占用，执行项目根目录Alembic upgrade head；MOCK_MODE=true/MODEL_API_KEY空，项目缓存PLAYWRIGHT_BROWSERS_PATH。所有服务在finally终止，无新安装。

| 实际命令/检查 | 最终结果及边界 |
| --- | --- |
| `.venv/Scripts/pytest.exe -q -rs` | **418 passed / 1 skipped / 1 warning，41.51s**。PG因未配置独立TEST_POSTGRES_URL跳过；既有故意model_copy字符串偏移测试触发Pydantic warning。初版417及中间418不是最终重跑成绩。 |
| `.venv/Scripts/ruff.exe check backend evals` / `format --check backend evals` | 均passed，39 files already formatted。 |
| frontend `npm run lint` / `typecheck` / `test` / `build` / `format:check` | 均passed；**90 tests / 4 files**。旧npm global/local配置弃用提示仍在，不影响结果。 |
| `.venv/Scripts/python.exe .cache/run-agent004f-preview.py` 首轮成功启动后内部 `node e2e/smoke.mjs` | collect→审批→档案→关系→Quest审批→编辑→反馈→偏好→审计，四方向、知识卡片刷新、键盘及1440/390通过。真实失败/retry浏览器fixture未启用，明确SKIP；相关已有组件回归通过不替代此浏览器项。 |
| 最终同启动器内部 `node e2e/knowledge-preview.mjs` | A/B/C/D限定/D冲突/E在1440与390均通过；解释实际字号≥17、默认引用隐藏、Enter/Space展开/收起、无横向溢出、无pageerror、预览不新增Quest/偏好。在首次smoke后修正字号、材料卡片多余提示与D延伸问题，再执行此最终专项。没有把首次smoke说成最后修改后全量重跑。 |
| 助手直接打开截图观察 | 初次桌面/移动/移动展开/冲突结果已观察；修复样式优先级后再次直接观察最终桌面A结果和移动A卡片，确认解释深色大字、发现优先、来源换行和折叠层级。具体本地截图/输出路径见离线复核，用户本人尚未验收。 |
| 历史保护SHA256 | 起止核对 `.cache/learning-quality-v1/raw.json`、v3的raw/预算账本/尝试与结果、旧公开captures/results/report和learning_quality_cases均相等；无complete标记，未创建batch-2。其余tracked历史输入未出现在diff。 |

本轮遇到并解决的检查失败：首次Alembic在backend目录执行，找不到script_location；改为根目录后成功。第二次浏览器默认用户缓存未找到Chromium，改用项目已有 `.cache/browsers` 后成功，没有安装。初始保护快照宽泛包含 `.cache/pytest` 的Fake临时raw/账本，完整回归重建这些fixture导致总断言失败；按真实历史目录排除当前pytest临时输出后，历史逐文件哈希全部相等，未改写历史。首次截图发现全局panel字体覆盖解释字号，增强选择器并加入浏览器实际字号断言后复验通过。

新增覆盖：科学材料→有效来源/约束→显式审批→幂等→独立Quest保留原材料归属与0预算；SDK内存传输验证knowledge独立策略和其他方向原提示保留；前端展开可见性与历史无卡片Run。原引用歧义/非法引用/Unicode定位、注入材料不执行、预算null/0、时间/精力/真实Star引用/审批幂等回归随完整pytest执行，未更改确定性门控。约束模式仍严格使用共享固定模板（knowledge改为有材料比较、无材料取资料的一步文字模板），不能声称已支持任意活动的自动成本或语义安全判断。

历史v3第一批依据用户提供：CASE-01-S01 executed/retained，Quest2/2规则通过；CASE-02-S01 invalid_model_output失败；CASE-04-S01未执行；两次真实请求6197 Tokens、无complete。本轮不把它们重算为新Prompt成绩，不更改状态。旧D/E日期下的采样建议保留历史语境，当前仅验收F，未来比较须独立新批次/授权。

未执行：真实Qwen、Linux/新远程CI、PG、完整容器、屏幕阅读器人工测试、用户本人体验。真实模型能否给出自然机制解释、避免重复作业、节制免责声明和严格保留来源，仍须新授权真实样本验证。Mock是手工演示，Prompt断言只证明拼接契约，不证明生成质量。

为什么用户需要：立刻理解兴趣相关知识，避免重复作业。Agent问题：校正生成目标与来源归属，而不是用更多评测掩盖体验不足；卡片层级是UI/UX价值，不是模型能力提升。学到什么：规则通过与知识收获需分别判断；弱材料不能制造机制课，视觉层级也须直接看截图。当前无新增已证实P0；剩余P1仍为UX-003、INFRA-001/002、EVAL-001。AGENT-004/EVAL-001仍in_progress，本轮离线切片完成，停在用户验收，不自动采样。

交付收尾：7份变更Markdown共324条本地链接路径存在；未逐一检查历史锚点。git diff --check通过；HEAD仍为用户指定基线，暂存区为空。本轮应用测试之后仅补充文档和执行只读核对，不宣称再次运行应用测试。


<a id="agent-004-g-20261118"></a>

## 2026-11-18 · AGENT-004-G 独立知识体验采样准备与真实预检停止

任务：AGENT-004 / EVAL-001（G切片），当前仍M3穿插M2；正式状态见Backlog。基线HEAD `aad9ddba7ab7b6c4b0cb6aacb477584344dbb0b0` 与用户要求一致，初始git status --short为空。按AGENTS、ROADMAP、Backlog、IDEA-005/006、PROJECT_GUIDE与最新F验证阅读；指定Adapter/learning/schemas/rules、固定材料/案例、checker/v3/rubric均已检查。F的远程CI成功为用户本轮提供信息，本轮未访问远程CI。

范围：新增evals/run_knowledge_experience_g.py与backend/tests/test_knowledge_experience_g.py，独立于旧v1/v3实验入口与账本。仅复用v3纯落盘与只读Quest诊断函数；固定G-01科学、G-02 CASE-01、G-03 CASE-04、G-04相同科学上下文。科学材料固定LF规范化SHA256=f8858622dbe048582169f99cf6308e593e35359fe360029704de1974f7c0ae96。原材料没有修改或案例特判。原始DTO与修正后DTO分开，完整实际messages/payload/schema、源码哈希/基线、usage与耗时留证；人工七维默认not_rated。只记录非法DTO的Pydantic字段路径/类型，未知额外字段名脱敏，不记录非法值、响应或异常全文。

额度：默认只显示计划、不读配置/私有缓存/网络；--allow-live才采样。正式固定.cache/knowledge-experience-g-budget独占创建，尝试先独占写入flush/fsync；总四槽、每sample一次、已有账本或报告拒绝新批次，删除报告不解锁。中断/未知消耗预约，合法来源/Quest失败继续、网络/限流/工具/DTO/存储/运行器失败停止。无恢复、补跑或输出目录CLI。实际工具输入记录通过仅采样进程中的SDK代理捕获，调用仍复用生产ModelAdapter.proposals/request，不改生产Prompt。

实际命令/结果（Windows PowerShell、项目既有.venv Python3.12、前端进程PATH前置已有.tools/node/node_modules/node/bin，无依赖安装）：

| 检查 | 本轮真实结果 |
| --- | --- |
| 首轮 `.venv/Scripts/pytest.exe backend/tests/test_knowledge_experience_g.py -q -rs` | 16 passed / 1 failed；失败是测试替换sample后又调用被替换函数，已修正测试顺序，不涉及生产或放松保护。之后新增3项保护，以下完整回归验证最终版本。 |
| `.venv/Scripts/pytest.exe -q -rs` | **438 passed / 1 skipped / 1 warning，43.74秒**；PG因未配置独立TEST_POSTGRES_URL跳过；warning为既有非法model_copy偏移测试，非本轮模型请求。 |
| `.venv/Scripts/ruff.exe check backend evals` | passed。 |
| `.venv/Scripts/ruff.exe format --check backend evals` | passed，41 files。新增两文件此前运行ruff format。 |
| `npm --prefix frontend run lint` / `run typecheck` | 均通过。 |
| `npm --prefix frontend test` | 4 files / **90 passed**。 |
| `npm --prefix frontend run build` | passed，Vite 6.4.4构建；未改前端源码。 |
| 默认G入口 | 完整pytest中独立进程审计禁止socket/sqlite/.env/.cache读取，runpy执行main，返回offline_plan、max_requests=4；无真实请求。 |
| 历史保护 | 开始保存11份evals/reviewed*.json和.cache/learning-quality*/预算文件字节SHA256至忽略目录knowledge-g-historical-before.json；预检前逐一核对全部不变，交付时再核对。 |
| 正式配置预检 | **失败并停止**：既有validate_live_config拒绝“必须显式配置 MOCK_MODE=false”。之后仅只读核对mock_mode=true/effective_mock=true、bailian/qwen3.8-flash、retries=0、max_tokens=2048、timeout=30秒；没有输出Key/业务空间URL，没有更改配置或降低校验。 |
| 正式 `--allow-live` | **未执行**；用户要求任何预检失败即停。真实请求0，G-01/02/03/04均not_run，Token/门控/Quest检查不适用，G正式账本和raw报告均未创建。 |

保护测试20项（参数化展开）：默认入口/授权、固定材料及科学上下文相同、Mock/缺Key/型号/重试/北京地址预检拒绝、四唯一槽、来源/Quest不合规留样继续、报告删除不解锁、timeout/rate_limit/非法工具/非法DTO/SDK错误/中断停跑、诊断脱敏、双请求阻断、初始/预约存储失败、预占满槽、只读不修改原DTO、独立进程离线审计。测试SDK均Fake，报告均在隔离pytest目录；没有访问个人数据库或正式审批。

未执行：真实Qwen、真实卡片/Quest语义体验、相同科学材料输出差异、用户本人评分、浏览器E2E（无UI变动）、远程新CI、PG/完整容器。所有旧测试与CI仅作为历史，不称本轮重跑。配置失败未产生合法DTO，不能展示Fake为真实内容，也不能声称“技术成功但体验无聊”。详细逐例状态与用户待评价内容见[审阅记录](AGENT004G_EXPERIENCE_REVIEW.md)。

为什么用户需要：从F的Mock展示转向真实知识收获与参与感的证据；本轮真实目标受配置阻塞。Agent解决问题：建立有限真实调用与原始/确定性/人工证据分层，而不是新增模型能力或UI效果。学到什么：Mock配置、离线契约通过和真实质量是独立条件；缺少真实输出时必须保留未知。剩余已知P0无新增，P1仍UX-003、INFRA-001/002、EVAL-001；整体AGENT-004/EVAL-001不done。下一项先处理本地Mock开关，再使用既有四次授权取得真实样本，不重复索要授权。

交付范围：新增采样器、保护测试、独立审阅文档；局部更新IDEA_LOG、PRODUCT_BACKLOG、PROJECT_GUIDE、VERIFICATION、ROADMAP、CHANGELOG、evals/README。生产Prompt/学习卡片/Quest规则/前端/依赖/固定材料与旧正式报告未变；没有commit/push/Cloud/发布，没有上传私人raw/密钥/本地业务空间配置。

最终只读收尾：历史11份文件集合与字节哈希均不变；8份变更Markdown共349条本地链接路径存在（未逐一验证历史锚点）；HEAD不变、暂存区为空、生产及固定材料无diff、G账本/raw不存在。git diff --check通过。应用完整回归后仅补文档和只读核对，未冒称再次运行应用测试。


<a id="agent-004-g-live-20261118"></a>

## 2026-11-18 · AGENT-004-G 续执行：真实四例已采集，体验问题保留

本次继续G，不开启新开发。用户明确Mock为正常开发默认值，授权在同一PowerShell进程临时MOCK_MODE=false、MODEL_MAX_RETRIES=0，原最多四次授权继续有效。开始HEAD仍aad9ddba7ab7b6c4b0cb6aacb477584344dbb0b0，工作区为前轮7份文档修改与3个新增文件，未产生额外源码差异；入口实际存在evals/run_knowledge_experience_g.py，其正式参数为--allow-live。G账本、报告目录及raw.json均经Test-Path确认为False。读取AGENTS、最新路线/Backlog/想法/验证和入口，不重新设计实验。

执行命令在一次exec_command的同一PowerShell进程中完成：先保存Env:MOCK_MODE/Env:MODEL_MAX_RETRIES是否存在与原值；try中设置false/0；项目Python -X utf8子进程导入run_knowledge_experience_g.preflight与Settings，执行原完整validate_live_config和基线/材料/上下文预检，确认effective_mock=false及正式路径不存在；仅exit0后调用 `.venv/Scripts/python.exe -X utf8 evals/run_knowledge_experience_g.py --allow-live` **一次**。finally依据原变量存在性恢复原值或删除临时变量，输出Process environment restored: True。没有打印Key、完整配置或业务空间URL。

预检passed：bailian/qwen3.8-flash、effective_mock=false、retries=0、北京业务空间专属HTTPS compatible-mode/v1、现有API Key非空/非占位检查均通过。Key检查仅为既有本地验证，不虚称联网探针或供应商额度验证；随后真实请求成功。最大输出仍2048 Token、timeout仍30秒。没有.env/.env.example/默认配置/采样器/生产源码修改，没有隐藏重试、探针、自动检索或修复调用。

| 样本 | 实际状态 | input / output / total Token | 耗时ms | 来源门控 | Quest只读规则 |
| --- | --- | --- | --- | --- | --- |
| G-01 | executed，合法DTO | 2281 / 816 / 3097 | 14719 | corrected→retained | 失败：预算null，超过0预算要求 |
| G-02 | executed，合法DTO | 2260 / 858 / 3118 | 12776 | corrected→retained | 通过 |
| G-03 | executed，合法DTO | 2219 / 645 / 2864 | 12078 | corrected→retained | 通过 |
| G-04 | executed，合法DTO | 2281 / 1009 / 3290 | 15469 | corrected→retained | 失败：预算null，超过0预算要求 |

合计真实请求4次，input=9041、output=3328、total=12369。没有网络/非法工具/Schema/存储失败，入口exit0。四例各只有一个Quest，时间/精力/公开检索ID均通过；预算null未被自动改0。这里的“预算未知或超过上限”实际原因是未知，不是测得收费。未执行生产Workflow、数据库Star存在性验证、正式审批或独立Quest保存，不将采样完成标记complete当作产品验收通过。

位置记录：G-01原0/165→0/144；G-02原34/85→20/72；G-03原15/46→13/45；G-04原0/91→0/85。均唯一连续原文定位后exact_quote=true、metadata_match=true、card_retained=true、proposals_removed=0；未覆写raw_output。来源通过不代表语义相关，G-03无关材料仍生成卡片就是实证。G-01/G-04的context、实际payload、完整messages、tool_schema均完全相同，source版本/哈希相同，输出存在采样差异。

助手候选语义审阅：科学卡片有化学反应与某些体系限定，G-01包含三种用途，G-04偏统一机制不可推广；两者并没有自然展开酶催化作用，内容重点仍是认识限制。科学Quest在描述中预告答案，G-01要求写三个例子，G-04明确两栏/记下/重述；防御性说明跨字段重复。G-02不编造机制但仍是证据分类作业。G-03不编造机制却将无关材料包装成写问题/数相关词/写结论的8分钟Quest；规则通过与体验价值明显分离。没有同次多Quest重复，但各样本套路近似。独立来源归属在description/rationale保留，代码只读确认persist_approved_quest会保存这些字段，未实际审批验证；科学Quest预算失败也不应进入正式合规建议。所有manual仍not_rated，没有代填用户分。完整卡片/Quest原文和逐项候选审阅见[报告](AGENT004G_EXPERIENCE_REVIEW.md)。

实验限制：科学输入沿用CASE-01“现象与限制”请求与“观察记录能说明什么”Star，确实可能引导边界叙述；相同输入的两次比较有效，但没有直接机制问法对照，不能把问题全部归因于Prompt或声称普遍质量结论。无新调用额度或修复开发，本批已耗尽且禁止重跑。

保护/验证：原11份历史文件字节SHA256不变；续执行前另保存.env/.env.example、G入口/测试、backend/app Python及frontend/src共28份保护哈希，执行后全部不变。raw.provenance源码哈希逐项匹配当前文件；四份账本result与raw各行完全相等；attempt数=4、complete存在；七维manual全not_rated。实际messages/payload/schema科学两例一致。raw与10份账本JSON共11份文件哈希保存至被忽略的.cache/knowledge-g-live-evidence-sha256.json，仅用于只读收尾保护。

本轮没有改源码/依赖，因此未重跑pytest、前端lint/typecheck/test/build或浏览器E2E。上节438 passed/1 skipped、前端90 passed与Ruff为前轮实际结果，不冒称本轮重跑。PG/完整容器/远程新CI/用户本人体验仍未执行。本轮实际检查为完整Live预检、四次真实Adapter调用、结果/账本一致性、来源/规则报告、源码/配置/旧证据哈希、文档链接与git diff --check。

为什么用户需要：结束只看Mock的证据缺口，直接看到真实卡片与Quest。AI Agent问题：定位生成目标与材料相关性/规则之间的实际差距，同时确认独立额度保护与原始证据链。学到什么：一次一个Quest不等于没有作业感，引用门控无法判相关性，零预算提示仍未使两条科学结果填0；同一输入也可输出不同长短的相近玩法。本轮是获得证据，没有声称生产能力提升。M3穿插M2维持，AGENT-004/EVAL-001仍in_progress；无新增已证实P0，剩余P1仍UX-003、INFRA-001/002、EVAL-001。下一项推荐用户亲自审阅趣味与参与意愿，不自动开启修复。

本次仅追加IDEA_LOG、Backlog、CHANGELOG、VERIFICATION并更新独立审阅文档，前轮源代码文件原样保留。没有commit/push/Cloud/发布，没有修改或删除任何历史账本，没有提交raw、Key或本地业务空间配置。先前“0次/未执行”段落是当时历史快照，当前G采样以本节四次为准。

原始raw.json SHA256：`1a260026eb4f4c4ab1a23a3e619e024bcec71221a494f22d070e1a8d8b5600d9`。

续执行最终收尾：11份旧证据、28份配置/源码保护、11份本批raw/账本哈希再次全部相同；审阅文档四条takeaway及全部Quest标题/步骤与raw逐字相等；5份本轮变更Markdown共188条本地链接路径存在（未检查所有历史锚点）。git diff --check通过，HEAD未变、暂存区为空。没有再执行采样器。


<a id="agent-004-h-20261118"></a>

## 2026-11-18 · AGENT-004-H 发现式知识互动离线产品切片

当前M3穿插M2；AGENT-004/EVAL-001仍in_progress，等待用户体验与真实质量验证。开始HEAD为aad9ddba7ab7b6c4b0cb6aacb477584344dbb0b0，工作区包含G的7份文档修改与3个新增文件，未覆盖、重置或清理。先阅读AGENTS、ROADMAP、Backlog、IDEA-005/006及最新F/G验证；用户新需求并入IDEA-006，全部未完成含deferred的复评见Backlog同日H条目。真实Qwen额度0，实际请求0，没有执行正式G/v3采样命令。

实现：Discovery严格可选DTO（question/reveal）仅随Run保存；knowledge空候选复用已有succeeded状态，有卡片时标明内容已生成，无卡片时标明本次探索已结束，具体不足保留在questions，避免将时间冲突也误归因为材料问题。Collect/其他方向及有候选审批路径保持原规则。精确引用失败仍去掉卡片与候选；模型显式返回无卡片零候选时保留简短不足说明。前端排除知识卡片的误导空状态和澄清标题，卡片结果仍能获得焦点；详情直接查看，无虚假恢复审批入口。Run ID的React key隔离揭晓状态；原生按钮支持Enter/Space、aria-expanded/controls，来源先显示，揭晓后才显示解释/延伸/原文入口；没有新API、写入、依赖、迁移或工具链。旧Run不迁移，旧卡片缺字段可读取，真正审批/编辑/反馈/幂等规则不变。

实际环境：Windows PowerShell、项目.venv Python3.12、已有.tools Node22与frontend/node_modules。pytest使用conftest隔离测试库，Mock+Fake SDK、禁用真实Key；浏览器启动器.cache/run-agent004h-preview.py明确新库.cache/agent004h/preview-final.db、MOCK_MODE=true、MODEL_API_KEY空、端口8000/5173无占用后才执行alembic upgrade head并启动本地API/Vite。没有访问wonder.db/个人服务，没有修改.env或API Key配置。启动器finally关闭服务。

| 实际命令/检查 | 本轮结果 |
| --- | --- |
| 初轮 `.venv/Scripts/pytest.exe -q -rs` | 15 failed / 423 passed / 1 skipped。11项G测试因生产源码改变触发原production_subject_changed门控；4项旧知识Mock测试仍期待必有Quest，与本轮新契约冲突。G采样器/测试原样保留，未为通过检查放松保护。 |
| 后续应用回归首轮（排除G） | 1 failed / 424 passed / 1 skipped；knowledge Prompt测试期待“不要求书面产出/实质不同”，在新可选Quest提示中保留这些约定后修复。 |
| 最终 `.venv/Scripts/pytest.exe -q -rs --ignore=backend/tests/test_knowledge_experience_g.py` | **425 passed / 1 skipped / 1 warning**。PG缺TEST_POSTGRES_URL跳过；warning为既有故意构造非法model_copy偏移。不能称包含G在内的全套pytest全绿；G旧实验绑定基线源码，保留其拒绝运行行为。 |
| `.venv/Scripts/ruff.exe check backend evals` / `format --check backend evals` | 均通过，42 files formatted。 |
| 前端 `npm --prefix frontend run lint` / `run typecheck` / `test` / `run build` / `run format:check` | 全部通过，4 files / **91 tests passed**，Vite构建成功。初次新测试遇到重复文字选择器，已改为唯一原句；既有四方向测试Mock返回数组而非Run，补成合法Run以消除未处理渲染错误。首次format检查新增浏览器脚本未格式化，已格式化后通过；错误工作目录的单次prettier命令未匹配文件，未产生修改。 |
| `.venv/Scripts/python.exe -X utf8 .cache/run-agent004h-preview.py` | 最终通过：依次运行node e2e/smoke.mjs、node e2e/discovery-preview.mjs。收藏→草稿批准→档案/检索→关联→Quest批准/编辑→反馈→偏好确认→审计，四方向、材料卡、1440/390、键盘/折叠/刷新、知识历史详情、无横向溢出均通过。真实失败/重试浏览器注入夹具未启用，明确skip；后端异常回归不能冒充浏览器注入。 |
| 新预览初次/二次 | 初次按钮按旧名称定位，揭晓改名后等待超时；改为稳定button定位。第二次出现两个learning-takeaway严格选择器冲突，改为明确first/last。最终上述完整浏览器通过，失败截图不作为最终证据。 |
| 内容与视觉观察 | 助手实际查看最终桌面揭晓、移动问题、无关材料结果，以及此前桌面问题/移动揭晓截图；问题未泄露答案、来源可见、焦点清楚、移动换行正常。逐项人工内容复核见H报告；未执行真实语音读屏器人工测试。 |
| 历史/范围保护 | 26份G raw/账本、v1/v3历史JSON、.env/.env.example及G入口/测试SHA256全部相同；G raw仍1a260026eb4f4c4ab1a23a3e619e024bcec71221a494f22d070e1a8d8b5600d9。无固定CASE/材料、rules.py、数据库schema/审批代码/依赖变更。HEAD不变、暂存区为空，无commit/push/Cloud/发布。 |

最初pytest包含G Fake测试与其默认离线审计（不是正式采样、无真实请求），因旧基线锁如实失败后不再运行G；后续显式排除，未改写旧测试或结果。一次工具执行环境中断后依据日志和进程检查恢复，未重复正式入口或使用已有数据库。应用回归最终425项耗时40.39秒；更早一轮日志受长时间中断影响，不作为性能证据。

安全回归：既有精确原文合法/缺失/歧义/错误偏移/Unicode/元数据、注入、预算null/0、时间/精力/StarID、审批授权与幂等均在应用套件中；新增严格DTO非法字段/空白/类型/长度、旧无discovery Run/编辑批准/幂等、无卡零候选说明与409审批拒绝。浏览器揭晓期间请求监听断言零API请求；知识预览前后Quest与偏好相同。真实模型可能输出看似合法但语义不忠实的discovery，现有来源门控不能自动判断，未增加伪语义关键词检查。

G-03对应无关面包固定Mock：无卡片/无Quest/简短说明，零结果的生产通路可用。**这不是G-03真实模型修复成功证据**。真实Qwen、Prompt遵从稳定性、揭晓科学忠实性、无关语义识别、Quest独立价值、0预算填写与用户本人趣味评价均未执行；PG/完整容器/远程新CI未执行。

为什么用户需要：只了解一项知识就能结束，继续玩才参与。Agent解决什么：解除知识结果与必须产出可审批Quest的耦合，保留确定性来源/约束/用户授权边界；按钮属于UI/UX，不称模型能力提升。学到什么：知识、互动与可执行行动是不同结果，合法DTO/精确引用/Mock通过不能代替真实内容质量。G四例12,369 Token与预算null失败历史原样保留。整体仍M3穿插M2；无新增已证实P0；剩余P1为UX-003、INFRA-001/002、EVAL-001。下一项仅用户体验验收，本轮停止，不自动真实采样。

[H离线报告与截图](AGENT004H_OFFLINE_REVIEW.md)、[浏览器预览输出](../.cache/agent004h/preview.json)、[浏览器日志](../.cache/agent004h/browser.txt)。文档修改仅本轮相关追加；最终本地链接/修改范围检查结果见本节收尾补记。

H最终收尾：7份本轮相关Markdown共349条本地链接路径存在（未逐一验证所有历史锚点），git diff --check通过；26份历史/配置/G源码保护哈希仍一致。HEAD保持原基线，暂存区为空；Git状态保存在.cache/agent004h/git-status.txt。最终前端91项、lint/typecheck/build/format:check均通过；后端摘要文案收尾后再次执行上述425项应用回归和Ruff，结果通过。真实Qwen/正式数据库/提交推送均未执行。


<a id="agent-004-i-20261118"></a>

## 2026-11-18 · AGENT-004-I 成熟表达与参与式研发

M3穿插M2，AGENT-004/EVAL-001整体仍in_progress。用户本轮明确范围优先，IDEA-005/006合并来源，全部未完成含deferred复评见Backlog同日I条目。开始实际工作区16个tracked修改、G/H新增文件已存在；HEAD aad9ddba7ab7b6c4b0cb6aacb477584344dbb0b0，未reset/clean/覆盖旧工作。本轮0真实请求，不修改.env、不访问个人数据库、不正式执行G/v3历史采样、不commit/push/发布。

### 根因与最小修复

G的preflight逐字比较baseline的model_adapter.py、learning.py、schemas.py、rules.py，H改变前三者，触发ValueError(production_subject_changed)，11项Fake SDK流程测试提前退出。把原检查原样抽出validate_production_subject；真实preflight仍必须调用它，H/I不能再作为G实验主体。仅Fake安装函数替换冻结检查，让当前adapter/schema流程验证保留原配置校验、额度、落盘、错误脱敏与重放保护。独立单测验证未改主体通过、源码变化拒绝、HEAD变化拒绝。没有删除历史断言、修改历史哈希或排除整个模块。

A历史完整性：新增check_knowledge_g_history.py读取已有H protected.json的22条历史证据哈希（G11份、v1/v3与公开审核证据），不读取配置/数据库、不导入采样入口。当前代码回归在pytest中使用合成证据验证篡改/缺失/越界拒绝；本机另实际读取全部历史文件验证，避免让CI依赖不随代码分发的私有采样目录。

G raw包含当时实际输入、输出、messages、tool_schema、配置、版本/来源哈希；与旧哈希相等覆盖这些字节完整性，四份独立result与raw各行完全相等。10份记录源码哈希已与Git历史字节/CRLF版本核对；未提交G采样器用本轮修改前真实复制的.cache/agent004i/g-sampler-before.py核对，未伪造历史源码。rubric初次仅比较统一LF/CRLF未匹配，进一步确认是既有混合换行：实际文件哈希等于历史记录，规范化后内容等于Git基线，没有重写文件。源哈希不要求当前H/I生产实现相等。证据：[历史文件检查](../.cache/agent004i/history.txt)、[源码及账本一致性](../.cache/agent004i/source-history.txt)。旧G结论4次/12,369 Tokens、G-01/04预算null失败保留。

B当前正确性：只改knowledge提示与固定Mock及卡片展示，没有新增DTO字段/表/工具；Schema、Workflow和rules仍是进入本轮时的H版本。新增直接解释回归；交互测试改为验证解释始终可见、按钮只控制额外答案，保留不可变状态。引用/来源元数据校验、预算null/0、审批编辑与幂等保护不放松。

### 实际环境与检查

Windows PowerShell，项目.venv Python3.12、已有.tools Node22/node_modules；pytest conftest隔离tmp数据库、Mock/Fake、禁读.env。浏览器新库.cache/agent004i/preview-i.db，显式DATABASE_URL、MOCK_MODE=true、MODEL_API_KEY空；默认8000端口已占用，启动器在访问前拒绝，未连接该服务。后改8018/5188，核对两个端口均空闲、新库不存在，alembic upgrade head后启动并最终关闭子服务。临时frontend/vite.preview-i.config.ts只改变预览代理，结束归档到.cache后删除。

| 实际命令/检查 | 本轮结果 |
| --- | --- |
| `.venv/Scripts/pytest.exe -q -rs` 首轮 | 2 failed/444 passed/1 skipped；新增门控测试Fake HEAD错误返回bytes、旧Mock测试仍期待默认discovery，均已修正。未排除G。 |
| 同命令最终全量 | **449 passed / 1 skipped / 1 warning**；PG无独立配置跳过；警告为既有非法model_copy测试触发Pydantic序列化提示。[日志](../.cache/agent004i/pytest-final.txt) |
| `.venv/Scripts/ruff.exe check backend evals` | All checks passed。[日志](../.cache/agent004i/ruff.txt) |
| frontend `npm run lint/typecheck/test/build`（分别执行） | 全通过；4文件91 tests；[测试](../.cache/agent004i/frontend-test.txt)、[构建](../.cache/agent004i/frontend-build.txt) |
| frontend `npm run format:check` | 初次临时预览配置不合格式；预览结束移除后最终通过。[日志](../.cache/agent004i/frontend-format-final.txt) |
| `.venv/Scripts/python.exe evals/check_knowledge_g_history.py` | 22份历史文件通过；另10份源码哈希/四结果一致性检查通过。 |
| `.venv/Scripts/python.exe .cache/run-agent004i-preview.py` | 隔离迁移、smoke.mjs与discovery-preview.mjs通过；1440/390、Enter/Space/焦点/aria、无水平溢出、历史Run及无额外Quest/偏好写入。[浏览器日志](../.cache/agent004i/browser.txt) |

浏览器通用smoke的故障注入/恢复fixture未启用，明确skip；Fake错误路径在pytest验证。PG、完整容器、新远程CI、真实Qwen及用户人工体验均未执行，不引用旧检查作为本轮重跑。

### 实际预览（固定Mock，不是Qwen质量证据）

- A直接解释：成熟自然的完整用途/机制知识、discovery=null、零Quest；[移动](../.cache/agent004i/A-390-card.png)、[桌面](../.cache/agent004i/A-1440-card.png)。
- B互动：同一材料在明确预测请求下提供“光还能帮助脱身吗”，额外揭晓比较光的位置与注意对象；完整解释始终可读，揭晓不重新整段加粗；零Quest。[移动揭晓](../.cache/agent004i/B-390-revealed.png)、[桌面揭晓](../.cache/agent004i/B-1440-revealed.png)。固定规则仅为预览分支，不能证明模型理解何时值得互动；额外解释语义仍需用户验收。
- C无关面包：零卡片、零Quest、简短说明；[移动](../.cache/agent004i/C-390-result.png)。另含弱观察、限定/冲突、无材料案例。完整返回：[preview.json](../.cache/agent004i/preview.json)。助手实际查看A/B移动截图，正文清楚、无大段粗体，来源始终显示“用户提供，未经独立核实”。

### 研发学习记录与复盘

为什么用户需要：用户喜欢有具体知识收获的自然表达，希望有自主探索权，也希望亲写真实研发代码。Agent系统解决什么：分开知识内容、可选互动和需审批的行动；Prompt设目标而非事实保证，纯规则继续约束来源、预算、审批。界面可读性属于UI/UX，不夸大为模型能力提升。学到什么：历史冻结应保护当时实验，当前回归允许实现演进；合法结构/精确引用和Mock不能代替语义质量证据。

[表达规范](AI_VOICE_AND_EXPLORATION.md)记录原则与用户认可示例；[练习入口与TODO](AGENT004I_DEVELOPER_EXERCISE.md)解释Proposal/AgentRequest/Preferences/quest_constraint_errors，指定backend/tests/test_learning_quality_v3.py追加函数。用户填写expected_rejected和核心assert，三参数0/None/1；骨架仅在文档，不冒充已执行测试。

未解决：真实Qwen文风、discovery预测价值/语义忠实、无关材料拒绝稳定性、Quest行动价值和预算0填写可靠性均未验证。无新增已证实P0；剩余P1为UX-003、INFRA-001/002、EVAL-001。下一项仅用户亲写练习与产品验收；完成后停止，不自动采样。

I收尾检查：8份相关Markdown的367条本地链接路径存在（未逐一验证历史锚点），git diff --check通过；最终16个tracked修改、11个untracked，暂存区为空，HEAD未变，状态见.cache/agent004i/git-status.txt。另对本轮开始实际实验目录19份文件逐字哈希复核无变；初次广泛缓存清单误包含pytest临时合成文件，重跑后这些临时fixture自然变化，未将其算作历史采样证据。此前H固定22条清单全部通过。

<a id="agent-004-j-20261118"></a>

## 2026-11-18 · AGENT-004-J 交付收尾与主动接续

当前M3穿插M2，AGENT-004/EVAL-001整体仍in_progress；全部未完成含deferred复评见Backlog同日J条目。先读AGENTS/路线图/Backlog/相关IDEA与G/H/I最新证据；开始HEAD aad9ddba7ab7b6c4b0cb6aacb477584344dbb0b0，16个tracked修改/11个untracked，符合用户报告。旧I的449/1 skipped、前端91 passed仅核对旧日志，不当作本轮新跑；G现存raw与独立账本只读核对4请求/12,369 tokens，H/I记录0真实请求。新需求合并IDEA-006/016，未新建重复任务。用户明确继续开发，I预算练习文件无diff，核心TODO未代写。

### 工程与产品实现

G历史门控仍在：preflight→validate_production_subject检查历史HEAD和四源码；仅Fake测试替换冻结函数。独立只读check_knowledge_g_history.py实际验证既有清单22份文件（含G/v1/v3及公开审核结果），不是用当前源码哈希覆盖历史记录。再次对比四份G独立result与raw各行相等。旧采样证据和账本原样保留；未调用任何正式G/v1/v3采样入口；完整pytest中的Fake/默认离线计划测试不是真实采样。

J增加可选parent_run_id，仅knowledge Explore，None不序列化保持旧payload/幂等哈希。FastAPI Schema先校验，再由main.resolve_continuation在begin_run前读取父AgentRun：存在、原始知识结果、非子Run、有原始材料、状态允许；不存在404，关系不适用409，替换材料422。损坏历史请求返回409且不创建新Run。复用原始用户learning_source，不把上次AI卡片拼回事实。新Run保存父ID和独立请求，旧Run、events/decisions/审批状态不变；允许同原始结果分别提交问题，不允许从接续结果链式继续。

Workflow按父请求兴趣检索当前Star（删除/归档不复活历史Star），ModelAdapter接收新问题+原材料+检索Star+当前明确偏好/限制。Prompt要求缺依据简短说明，不伪装联网；这不是确定性语义保证。固定Mock提供酶作用支持答案和交流机制不足样例。沿用ToolRegistry来源/精确引用与Quest预算/时间/精力/存在性校验；无新表/迁移/工具。正式Quest仍仅用户审批API写入；未自动写偏好。

App卡片入口打开本地Modal，可编辑/放弃；只有明确提交带新问题、父ID、原时间/预算/精力才POST。子Run不再显示接续按钮，含空卡片的子Run在结果/历史显示父ID。LearningResult依然知识直接可读。新增12项后端接续边界测试与1项前端入口测试，浏览器脚本复用隔离Mock服务；仅修复与本轮关联的选择器（新增按钮后揭晓按钮须按名称定位），不重构无关模块。

### 环境与实际检查

Windows PowerShell、项目.venv Python3.12与已有.tools Node22/node_modules。pytest conftest隔离tmp数据库/禁.env/空模型Key；浏览器新库.cache/agent004j/preview-j.db，MOCK_MODE=true、MODEL_API_KEY空、明确DATABASE_URL/PYTHONPATH，8019/5189在启动前核对空闲，新库存在即拒绝。alembic upgrade head后启动API/Vite；临时frontend/vite.preview-j.config.ts只为隔离代理，finally关闭服务并删除此临时配置。没有连接默认8000上的个人服务，没有访问wonder.db或改.env。

| 实际命令 | 结果与证据 |
| --- | --- |
| `.venv/Scripts/python.exe evals/check_knowledge_g_history.py` | 22份既有历史文件全部通过；[日志](../.cache/agent004j/history-before.txt)。另只读G四账本/Token核对与敏感路径忽略检查见[交付审计](../.cache/agent004j/delivery-audit.txt)。 |
| `.venv/Scripts/pytest.exe backend/tests/test_continuation.py -q` | 初轮9 passed；后追加三项上下文/删除Star/损坏历史边界后纳入最终全量。 |
| `.venv/Scripts/pytest.exe -q -rs` | 首轮458 passed/1 skipped；追加三项后最终 **461 passed / 1 skipped / 1 warning**，不排除G。PG未配置独立环境跳过；warning为既有故意非法model_copy的Pydantic序列化提示。[最终日志](../.cache/agent004j/pytest-final.txt) |
| `.venv/Scripts/ruff.exe check backend evals` | All checks passed。[日志](../.cache/agent004j/ruff-final.txt) |
| frontend `npm run lint` / `npm run typecheck` / `npm run test` / `npm run build` | 最终全部通过；**4 files / 92 tests**。初次新增测试错误使用Testing Library不支持的exact选项，导致typecheck/build失败，改用名称正则后重跑全部四项通过。[测试](../.cache/agent004j/frontend-final-test.txt)、[构建](../.cache/agent004j/frontend-final-build.txt) |
| frontend `npm run format:check` | 临时预览配置清理后通过。[日志](../.cache/agent004j/frontend-format.txt) |
| `.venv/Scripts/python.exe .cache/run-agent004j-preview.py` | smoke.mjs、discovery-preview.mjs、continuation-preview.mjs全部通过：1440/390、直接知识/编辑/放弃/明确提交/支持答案/不足/刷新历史；打开修改放弃零写请求、提交一次POST、父Run结构相等、Quest/偏好无变。[浏览器日志](../.cache/agent004j/browser.txt) |

通用smoke仍明确跳过真实故障注入/恢复fixture，没有本轮浏览器故障注入证据；后端Fake异常路径由全量pytest覆盖。PG、完整容器、新远程CI、真实Qwen和用户人工体验未执行，不能以Mock质量代替真实语义质量。

### 实际浏览器预览与研发学习记录

助手实际查看移动端[编辑问题](../.cache/agent004j/J-edit-390.png)、[接续答案](../.cache/agent004j/J-answer-390.png)、[材料不足](../.cache/agent004j/J-insufficient-390.png)，信息完整、来源保留“用户提供，未经独立核实”。桌面/移动截图与原始样例见[交付报告](AGENT004J_DELIVERY.md)、[Mock数据](../.cache/agent004j/continuation.json)。键盘Enter打开、放弃返回原按钮焦点、刷新后父关系存在、无水平溢出均有浏览器断言。

为什么用户需要：读完知识后能自主继续提问，不被强迫创建Quest。Agent解决什么：受控地从历史Run选择原用户材料和兴趣，把生成解释与证据分开，保留单次执行/审批边界。学到什么：Context Engineering首先需要来源、身份、相关性与授权边界；只拼AI历史不是可靠接续。弹窗和按钮属于UI价值，明确父关系/证据选择是Agent工程增量，真实自然交流效果未验证。

[交付报告](AGENT004J_DELIVERY.md)有UI→API→Schema→Workflow→ModelAdapter→校验→Run的Mermaid调用链和关键输入输出表，供后续教学；[原预算练习](AGENT004I_DEVELOPER_EXERCISE.md)保持未填写，不阻塞产品开发。

### 交付边界与待验收

最终建议提交17个tracked修改和14个新增文件，逐项清单见AGENT004J_DELIVERY；全部为公开源码/测试/文档。建议整体原子交付，避免共享文件按G/H/I/J阶段拆出未经验证中间版本。git ls-files确认无.env/数据库/.cache被跟踪，gitignore涵盖密钥/原始采样/账本/缓存，临时预览配置已删除。暂存区为空、HEAD不变，没有git add/commit/push。

尚未验证真实Qwen接续相关性、材料不足拒答稳定性、科学忠实/成熟文风及Quest独立价值。无新增已证实P0；剩余P1为UX-003、INFRA-001/002、EVAL-001；两整体任务不done。下一项仅用户产品验收，预算练习可并行学习；任何真实调用都要新授权，不恢复旧批次。

J收尾：31个建议文件全部在交付清单，460条本地Markdown链接路径存在（未逐一校验所有历史锚点）；短格式密钥扫描未发现匹配，不能代替全面密钥审计。22份历史证据哈希再次相同，.env字节与旧H保护记录相同（未输出内容），暂存区为空。最终17个tracked修改/14个untracked，HEAD未变；git diff --check在移除文档末尾多余空行后通过。状态见.cache/agent004j/git-status.txt。

<a id="ghij-final-delivery-20261118"></a>

## 2026-11-18 · G/H/I/J 最终授权交付：提交前检查快照

用户明确授权在最终检查通过后，32个已审阅文件一次原子commit并正常push到原main触发CI；禁止force push/覆盖分支/部署。本轮只对两份教学/交付文档追加完成事实与32清单，不改业务逻辑或用户预算断言。开始HEAD aad9ddba7ab7b6c4b0cb6aacb477584344dbb0b0，main跟踪origin/main，18个tracked修改/14个untracked，暂存区空。默认Git代理127.0.0.1:7897不可用；仅使用单命令 `git -c http.proxy= -c https.proxy= fetch origin` 后成功，新fetch的main与origin/main相同（0/0）。没有改代理配置或.env。

实际环境仍为项目.venv Python3.12、已有.tools Node22/npm及node_modules。pytest conftest隔离tmp库、Mock/Fake、禁.env，未操作个人数据库。完整重跑 `.venv/Scripts/pytest.exe -q -rs` 实际 **464 passed / 1 skipped / 1 warning in 52.65s**（[日志](../.cache/ghij-final-delivery/pytest.txt)），不是旧461与练习3的推算。PG未配置独立本机测试环境跳过；warning为既有故意非法model_copy的Pydantic序列化提示。

`.venv/Scripts/ruff.exe check --no-cache backend evals` 通过；`format --check --no-cache backend evals` 45 files符合格式。frontend分别执行 `npm run lint`、`npm run typecheck`、`npm run test`、`npm run build`、`npm run format:check` 全通过，4 files/**92 tests passed**（[测试](../.cache/ghij-final-delivery/frontend-test.txt)、[构建](../.cache/ghij-final-delivery/frontend-build.txt)、[格式](../.cache/ghij-final-delivery/frontend-format-check.txt)）。用户的预算练习文件SHA256与开始相同，未改断言/TODO。未重复跑浏览器，J双尺寸浏览器为此前证据，不能称本轮重跑。

本轮只读执行check_knowledge_g_history.py并另比对22份旧证据哈希、G四账本结果和4请求/12,369 tokens，全部一致。当前全量覆盖冻结门控与Fake流程分离、J父关系/材料替换/一次接续/来源失败/当前Star/预算null与0/审批幂等；没有运行正式历史采样或真实Qwen。参数校验和原始用户材料边界保持不变。

提交前核对32清单覆盖全部tracked/untracked差异，没有额外未知文件；敏感路径仍被忽略，.env字节与旧H保护一致，不输出密钥，不暂存.cache原始采样/账本或数据库。最终显式32路径暂存后还会执行cached name-status/check/stat；仅允许这一原子提交。CI属于push后的检查，当前快照不提前宣称CI通过；按本次用户授权使用真实GitHub API核对该SHA的push运行/Jobs/日志，最终结果及SHA/URL保存在最终报告与本地忽略目录.cache/ghij-final-delivery，不为回填本提交SHA再创建第二个文档提交。

为什么需要本轮：将已审阅功能和用户亲写测试完整交付并验证Linux/PG CI。Agent系统解决什么：保护历史证据、接续来源和审批边界的跨环境回归。学到什么：本地完整通过、历史哈希一致和远程CI是独立证据，不能互相替代；真实语义质量仍未验证。M3穿插M2、AGENT-004/EVAL-001整体边界不变，无新增已证实P0；剩余P1仍UX-003、INFRA-001/002、EVAL-001。下一产品问题建议先验收接续材料不足后的自主补充材料路径，未在本轮实现或授权真实采样。

最终暂存检查补记：cached --check首次发现新增G审阅文档末尾额外空行（原untracked不在普通diff --check范围）；仅移除该空行，未改历史正文或raw/账本。随后复核显式32文件的cached name-status/check/stat与无额外改动；文档格式收尾未重跑应用测试，以上全量为本轮实际源码检查。


<a id="agent-004-k-20261123"></a>

## 2026-11-23 · AGENT-004-K 材料不足后的独立重新探索

M3穿插M2。开始读取AGENTS、ROADMAP、Backlog、相关IDEA与J最新证据，HEAD=f51b5b70ce707a9bc22da098b07fc59963ab0a77，与用户基线完全相同，工作区干净。需求合并IDEA-006/016；全部未完成含deferred复评见Backlog本日条目。仅实施K，不放宽J，不改变后端业务/Schema/数据库。

### 本轮实际命令与结果

Windows PowerShell，项目.venv Python3.12、已有.tools Node22及frontend/node_modules。pytest conftest禁.env，使用tmp独立SQLite。浏览器启动器在.cache/agent004k/preview.py，明确DATABASE_URL指向本轮独立 preview-k.db/k2.db/k3.db，Settings.env_file=None，MOCK_MODE=true、MODEL_API_KEY空、重试0、tracing关闭。启动前核对8023/5193空闲与数据库不存在，Alembic upgrade head后启动隔离API/Vite，health核对Mock。finally关闭服务并删除临时frontend/vite.preview-k.config.ts；不访问默认8000服务/个人库，不改.env。Qwen实际请求0，不执行任何G/v3正式采样器。

| 检查 | 本轮结果 |
| --- | --- |
| `.venv/Scripts/pytest.exe backend/tests/test_replenishment.py -q` | 6 passed；三种不足 × None/0，适配入参/根Run/旧Run/幂等/审批/J替换拒绝。 |
| `.venv/Scripts/pytest.exe -q -rs` | **470 passed / 1 skipped / 1 warning，45.07s**；[完整日志](../.cache/agent004k/pytest.txt)。PG集成未配置独立环境跳过；warning为既有故意非法model_copy序列化提示。不是历史464结果。 |
| `.venv/Scripts/ruff.exe check backend evals`、`format --check backend evals` | 全部通过，46 files格式符合；未修改后端产品代码。 |
| frontend `npm run lint`、`typecheck`、`test`、`build`、`format:check` | 最终结果见本节收尾追加；严格逐项失败即停。日志为.cache/agent004k/*-final.txt。 |
| 隔离环境 `node e2e/smoke.mjs` | 完整主要闭环/方向/材料/双尺寸通过；[日志](../.cache/agent004k/smoke.mjs.txt)。故障恢复fixture未启用，明确skip，不能称本轮浏览器真实故障注入通过。 |
| `node e2e/continuation-preview.mjs` | J原有双尺寸流程通过；[日志](../.cache/agent004k/continuation-preview.mjs.txt)。后续K表单隐藏无须重复选择的方向选项后，仅重跑K；普通Explore/J流程未改。 |
| `node e2e/replenishment-preview.mjs` | 最终1440/390 × 有/无材料全部通过；键盘入口/问题焦点、预填、编辑/取消0写请求、空材料/空白/非法URL0写请求、明确提交1请求、新原材料/来源/问题/约束、预算null/0、无parent_run_id、新结果、原历史相等、Quest/偏好不变、无横向溢出/页面异常。[日志](../.cache/agent004k/replenishment-preview.mjs.txt)、[原始Mock响应](../.cache/agent004k/replenishment.json)。 |
| `.venv/Scripts/python.exe evals/check_knowledge_g_history.py` | 22份既有证据只读哈希检查通过；[日志](../.cache/agent004k/history.txt)，没有重放或修订历史结果。 |

初轮失败如实保留：新增前端夹具遗漏uncertainties导致4项失败，补齐夹具后96项通过；接着build发现夹具字段不完整的TS2352，已补全字段。初次K浏览器getByLabel严格匹配包含textarea内容而超时，改用textbox可访问名称后通过。format:check曾检出仍在运行的临时Vite配置和编辑中的文件，格式化源码并清理临时配置后再执行最终检查。这些不是模型质量失败，也不通过删断言绕过。

### 实际观察、学习和边界

助手实际查看最终[桌面编辑](../.cache/agent004k/K-edit-1440-true.png)、[移动编辑](../.cache/agent004k/K-edit-390-true.png)、[移动结果](../.cache/agent004k/K-result-390-true.png)：恢复页只呈现本次问题/材料/来源/约束，不重复方向选择；来源未核实提示可见，提交与取消可访问，卡片直接可读。材料textarea可滚动查看全文，额外原文预览沿用details。

为什么用户需要：保留原问题与约束，换材料后继续探索，减少重新填写。Agent解决什么：用户证据与旧AI内容隔离；明确提交触发独立执行，保留J父关系边界。学到什么：结构化无卡片状态可用于可靠恢复入口；UI恢复便利不等于模型知识或拒答能力提升。简短真实调用字段/时机说明见[K报告](AGENT004K_DELIVERY.md#模块03一次真实调用会发生什么)。

未执行：真实Qwen、用户人工产品验收、PG/完整容器/远程CI；不宣称补材料必然正确或已修G-03。AGENT-004/EVAL-001整体仍待验收，剩余P1为UX-003、INFRA-001/002、EVAL-001；无新增已证实P0。本轮交付后停止，等待用户验收，不自动commit/push/采样。


K最终收尾：最终源码完成后重新逐项执行前端 lint、typecheck、test、build、format:check，全部退出0；4 files / **96 tests passed**，16.20s，日志[test-final](../.cache/agent004k/test-final.txt)、[lint](../.cache/agent004k/lint-final.txt)、[typecheck](../.cache/agent004k/typecheck-final.txt)、[build](../.cache/agent004k/build-final.txt)、[format](../.cache/agent004k/format-check-final.txt)。本轮后端最终仍为470/1 skipped；之后未改后端代码/测试，未机械重复运行。K最终精简表单在新preview-k3.db中重跑并通过双尺寸，smoke/J为本轮前一轮preview-k2.db的实际证据。确认后端五个核心契约文件相对指定基线无diff，暂存区为空、HEAD不变；8个tracked修改与3个新增（含本报告/测试/E2E），不含临时配置、数据库、截图或日志。收尾实际检查31个新增段落本地链接目标均存在（未逐一检查历史锚点），git diff --check通过；未做远程CI或用户验收。


<a id="agent-004-k-final-20261123"></a>

## 2026-11-23 · AGENT-004-K 人工反馈与授权交付收尾

用户亲测通过：无原材料→补充材料，入口可发现、预填问题正确、操作流畅。尚未亲测：已有原材料后的补充/替换。此前470/96及双尺寸记录是上一轮证据，本轮重新执行，不冒称旧结果为新跑。新反馈并入IDEA-006/016及Backlog本日追加，整体AGENT-004/EVAL-001保持原状态。

后续产品问题：无知识材料时Mock仍可能生成“找到一份入门材料”Quest和接受按钮；model_adapter.py仍保留fallback，与知识优先/独立行动价值原则冲突。本轮仅记录、不修复、不重写Quest系统，G-03语义问题也未解决。

开始HEAD=f51b5b70ce707a9bc22da098b07fc59963ab0a77，与指定基线一致，main跟踪origin/main；8个tracked修改、3个新增，暂存区空。使用单命令git -c http.proxy= -c https.proxy= fetch origin后0/0，未改代理配置。全部源码/测试/E2E与文档diff已审阅：只有Explore表单明确提交才POST；K不带parent_run_id，预填只读旧request中的用户问题/材料/来源/约束；旧AI卡片/Quest不自动作材料，原Run保持不变；后端main/schemas/learning/model_adapter/workflow/tools及用户预算练习未改，来源/预算null与0/审批/幂等/J父材料保护规则保持。

本轮显式审阅清单（仅这11路径允许暂存）：CHANGELOG.md、ROADMAP.md、docs/IDEA_LOG.md、docs/PRODUCT_BACKLOG.md、docs/PROJECT_GUIDE.md、docs/VERIFICATION.md、docs/AGENT004K_DELIVERY.md、frontend/src/App.tsx、frontend/src/App.test.tsx、backend/tests/test_replenishment.py、frontend/e2e/replenishment-preview.mjs。未跟踪的3文件是测试/E2E/交付文档；git ls-files未发现.env/数据库/.cache被跟踪。密钥、本机产物、模型raw/账本/截图/日志均不暂存。

为什么用户需要本轮：将已体验认可的恢复流程及可审阅的边界测试交付到main。Agent系统解决什么：验证原始证据与模型内容隔离、主动提交与审批边界在本地/远程一致。学到什么：人工无材料流程认可、已有材料自动化、真实模型质量是独立证据；无材料Quest仍需单独产品取舍，不能因K流程顺畅就宣称Agent决策质量改善。


### 本轮重新执行的检查与证据

环境：Windows PowerShell、项目.venv Python3.12、已有.tools Node22/npm及node_modules。pytest通过conftest禁.env并使用tmp隔离库。浏览器启动器.cache/agent004k-final/preview.py在新库.cache/agent004k-final/preview-final.db执行Alembic upgrade head；启动前确认8023/5193空闲、新数据库不存在，Settings.env_file=None，明确Mock/空Key/零重试/关闭tracing，health核对Mock后运行。未连接个人服务或正式库。finally关闭隔离服务并删除临时Vite配置。

| 实际命令 | 真实结果 |
| --- | --- |
| `.venv/Scripts/pytest.exe -q -rs` | **470 passed / 1 skipped / 1 warning，64.00s**；PG本地独立环境未配置而skip，既有故意非法model_copy序列化warning保留。[日志](../.cache/agent004k-final/pytest.txt)。 |
| `.venv/Scripts/ruff.exe check --no-cache backend evals` / `format --check --no-cache backend evals` | 全通过，46 files格式符合。[check](../.cache/agent004k-final/ruff.txt)、[format](../.cache/agent004k-final/ruff-format.txt)。 |
| frontend `npm run format:check` / `lint` / `typecheck` / `test` / `build` | 逐项检查退出0；**4 files / 96 tests passed，26.42s**。[格式](../.cache/agent004k-final/format-check.txt)、[lint](../.cache/agent004k-final/lint.txt)、[类型](../.cache/agent004k-final/typecheck.txt)、[测试](../.cache/agent004k-final/test.txt)、[构建](../.cache/agent004k-final/build.txt)。 |
| `node e2e/smoke.mjs` | 主要闭环、来源/方向、审批与历史双尺寸通过；故障恢复fixture未启用，明确skip，不称本轮浏览器故障注入通过。[日志](../.cache/agent004k-final/smoke.mjs.txt)。 |
| `node e2e/continuation-preview.mjs` | J双尺寸编辑/取消/提交/材料不足/父关系/旧Run保护通过。[日志](../.cache/agent004k-final/continuation-preview.mjs.txt)。 |
| `node e2e/replenishment-preview.mjs` | K 1440/390 × 有/无原材料全通过：预填、键盘焦点、取消/编辑/空白/非法URL零写请求，主动提交仅1请求，新材料与来源/问题/约束、无parent_run_id、新Run与旧历史不变、Quest/偏好不变。[日志](../.cache/agent004k-final/replenishment-preview.mjs.txt)、[公开Mock结果](../.cache/agent004k-final/replenishment.json)。 |
| `.venv/Scripts/python.exe evals/check_knowledge_g_history.py` | 22份历史证据哈希一致；只读保护检查，没有重放历史采样。[日志](../.cache/agent004k-final/history.txt)。 |

助手重新观察本轮[移动恢复表单](../.cache/agent004k-final/K-edit-390-true.png)，字段/来源/约束/提交完整可见；自动化通过不等于用户已体验有原材料场景。没有阻断性失败。对照开始哈希确认.env、后端核心契约文件与用户预算练习字节不变；11个明确文件凭据模式扫描无匹配（不是全面密钥审计），忽略目录内原始数据/产物不提交。

用户本轮已明确授权通过后commit/push，取代K初交付时的禁止提交快照。提交前将复核具体11路径的cached name-status/check/stat及完整staged diff；推送后核对本次SHA的push Actions终态/各Job，结果保存至.cache/agent004k-final/delivery-result.json并最终报告。此处不提前宣称CI成功，不为回填自身SHA再创建第二个提交。真实Qwen请求0；PG/完整容器/真实模型质量未在本机验证。M3穿插M2边界与剩余P0/P1见本日Backlog，下一项建议已有原材料场景人工体验及单独讨论无材料Quest问题，不自动实现。

收尾文档检查：47个新增/变更段落本地链接目标存在，未逐一重查历史锚点；范围与明确11路径完全相同，保护哈希未变。本轮只追加人工反馈与真实证据，不将文档收尾冒称为再次应用测试。


<a id="agent-004-l-20261123"></a>
## 2026-11-23 · AGENT-004-L / EVAL-001 知识质量离线准备

来源：用户本轮任务书；开始HEAD为5978d72fb4143174f99e95b84d0b35d259d8db0c，工作区干净。本轮真实Qwen授权0/执行0；未改.env、未访问个人正式库、未commit/push/云连接/部署。先核对AGENTS/ROADMAP/Backlog、IDEA-005/006及K最新证据，再审阅model_adapter/learning/schemas/workflow、G历史保护和现有EVAL规范。AGENT-004与EVAL-001整体状态仍见Backlog，准备切片不代表真实质量通过。

交付：[固定四例](../evals/knowledge_l_cases.json)、[评价规范及未来命令](../evals/KNOWLEDGE_L_RUBRIC.md)、[独立入口](../evals/run_knowledge_quality_l.py)、[Fake SDK保护回归](../backend/tests/test_knowledge_quality_l.py)。案例与标准采用CRLF→LF SHA256冻结，未来正式调用前校验；不能根据输出倒改。L-01相关完整科普、L-02无关包装、L-03有限月光观察、L-04相同科普原文主动问酶作用与普遍性。引用/偏移/规则为自动证据；相关、忠实、限定、无据扩展、成熟自然与信息价值、Quest独立价值、恰当拒答及科学正确性分别人工记录not_rated，引用通过不能代替科学或语义分。

入口仅adapter_dto，公开合成Star摘要与固定父上下文，不查数据库；L-04不依赖先生成的L-01答案，不发送AI卡片。父Run真实性、审批/幂等由隔离API回归覆盖，不能称完整Workflow真实模型基线。默认仅打印计划、不读.env/数据库、不联网、不创建账本；子进程audit测试阻止socket/sqlite/.env/.cache访问。正式专用.cache/knowledge-quality-l-budget尚未创建；Fake账本仅在pytest临时目录。

未来需要新明确授权，窗口最多4次、L-01→02→03→04、每例一次、零重试；--allow-live和精确--authorization双条件，严格Mock/Host/Qwen配置预检，预写fsync尝试，失败/未知不补用，旧目录阻止重入，基础设施/SDK/结构失败停跑。报告分开原DTO/原偏移及纠正记录/来源门控/Quest规则/人工项；executed/complete均不表示质量合格。记录实际SDK构造参数白名单、tool_choice/schema/消息、SDK真实input/output/total计数（未知不估算）、源码/案例/标准哈希与Git SHA/dirty。未显式设置temperature等列入unset，temperature=null/not_explicitly_set，不写0；服务端默认值未知。异常只保存分类与安全字段路径，无密钥/隐藏推理。

产品小修：旧mock_knowledge_proposals无论有无知识证据都构造“找到一份入门材料”；现仅返回简洁不足说明和空Quest，复用已有K补充入口。Workflow现成succeeded/409审批保护即可承接，不改真实Prompt/DTO/API/表/迁移。方向回归保留无方向/动手/创意审批，新增合成历史knowledge候选：新Run零Quest，旧Run不重算且旧候选仍可审批/幂等。K浏览器断言无接受按钮、补材料、取消不请求、明确提交新根Run与旧历史不变。

环境：Windows PowerShell；项目.venv Python3.12、.tools Node22.23.3配合本机npm及已有node_modules。pytest conftest禁.env并使用tmp隔离SQLite；浏览器启动器[preview.py](../.cache/agent004l/preview.py)核对专用新库preview-l-rerun.db和8023/5193空闲，Settings.env_file=None、Mock/空Key/零重试/关闭tracing，Alembic upgrade head、health确认Mock后才运行。结束关闭服务并删除临时Vite配置。

| 本轮实际命令 | 结果及证据 |
| --- | --- |
| `.venv/Scripts/pytest.exe -q -rs` | **497 passed / 1 skipped / 1 warning，47.83s**；PG独立环境未配置而skip，既有故意非法model_copy序列化warning保留。[最终日志](../.cache/agent004l/pytest-delivery.txt)。包括G当前合成回归、L授权/四槽/双请求/持久化失败/中断unknown/SDK失败/usage缺失/参数unset/材料及规范篡改与默认无访问audit。 |
| `.venv/Scripts/ruff.exe check --no-cache backend evals` / `format --check --no-cache backend evals` | 通过，49文件格式符合。[check](../.cache/agent004l/ruff.txt)、[format](../.cache/agent004l/ruff-format.txt)。 |
| frontend `npm run lint` / `typecheck` / `test` / `build` | 退出0；4 files / 96 tests通过。[lint](../.cache/agent004l/lint-final.txt)、[类型](../.cache/agent004l/typecheck.txt)、[测试](../.cache/agent004l/test.txt)、[构建](../.cache/agent004l/build.txt)。 |
| frontend `npm run format:check` | 最终退出0。[日志](../.cache/agent004l/format-check-final.txt)。 |
| `node e2e/smoke.mjs` | 1440/390主要闭环/四方向/来源/审批/历史通过；故障重试fixture未启用，明确skip。[日志](../.cache/agent004l/smoke.mjs.txt)。 |
| `node e2e/continuation-preview.mjs` | 双尺寸J接续/取消/回答/不足/历史/父材料边界通过。[日志](../.cache/agent004l/continuation-preview.mjs.txt)。 |
| `node e2e/replenishment-preview.mjs` | 双尺寸有/无原材料K入口、零Quest无接受按钮、预填/编辑/取消/非法输入、一次主动提交新根Run、旧Run/Quest/偏好不变通过。[日志](../.cache/agent004l/replenishment-preview.mjs.txt)。 |
| `.venv/Scripts/python.exe evals/check_knowledge_g_history.py` | 22份G/v1/v3与公开历史文件哈希一致，仅只读核对，未重放正式采样。[日志](../.cache/agent004l/history-final.txt)。 |
| `.venv/Scripts/python.exe evals/run_knowledge_quality_l.py` | 默认离线计划生成，无正式账本。[计划](../.cache/agent004l/offline-plan.json)。 |

助手观察[移动无材料结果](../.cache/agent004l/direction-result-knowledge-390.png)：补充材料按钮与简短说明可见，无正式Quest接受入口；不是用户亲测认可。保留K此前仅无原材料场景人工认可的边界。

失败及修正记录：新案例首次哈希错误使用CRLF字节，已统一LF并补跨平台/篡改测试；旧方向测试仍期待必有Quest，按新验收改为零Quest并保留其他方向与历史审批覆盖。首次全量pytest494 passed/1 skipped，新增usage与规范保护后496 passed/1 skipped；这些不是最终新增历史审批测试后的全量数。首次浏览器smoke在旧方向断言失败，修正后新隔离库重跑三脚本全通过。前端首次npm路径无可执行文件未执行，改为本机npm配合指定Node后通过；一次format:check命中运行中的临时Vite配置，服务退出清理后复查通过，不改生产配置。

未执行：真实Qwen、真实语义/科学评分、PG独立环境、完整容器、用户本轮产品体验。旧轮测试不是本轮重跑；本节只记录上列实际命令。新规范/材料与本轮新链接/修改范围另做本地静态检查，未重查全部历史锚点。

为什么用户需要：用固定可审阅案例验证知识结果，避免继续以Mock演示代替真实质量证据，也消除无材料时被要求完成形式化任务的干扰。Agent系统解决什么：建立不可补用调用预算与输出/来源/语义三层证据，保持原材料与AI结果、建议与正式审批边界。学到什么：精确引用及技术执行成功不能说明回答忠实或有学习价值；零Quest可以是完整结果，当前改善属于确定性产品策略/UX和评测可靠性，尚无Qwen能力提升证据。下一步只有获得明确授权后执行L四例窗口并人工逐维审核，不恢复历史G/v3。

收尾实际检查：git diff --check通过；11个tracked修改、4个新增，暂存区为空；默认L正式账本不存在、临时Vite配置已清理。新增/变更Markdown本地链接目标检查通过（不认证外链/历史锚点），范围仅本项目授权代码/测试/评测及维护文档，详见.cache/agent004l/document-scope-check.json。最终全量497与此前494/496为本轮不同时间的实际重跑，不混用旧轮记录。


<a id="agent-004-l-preflight-20261124"></a>
## 2026-11-24 · AGENT-004-L 正式授权窗口：预检停止，未采样

用户本轮明确授权仅L最多4次Qwen、每例1次、零重试、失败不补跑；要求源码/案例/规范符合既有冻结，任何冻结或证据完整性问题即停止，不得擅自调整条件继续。优先读取AGENTS/ROADMAP/Backlog、IDEA-005/006与L最新实证，并审阅固定案例、rubric、完整runner、当前adapter、共享门控/规则与Fake测试。开始HEAD=5978d72fb4143174f99e95b84d0b35d259d8db0c；原11个tracked修改/4个新增为上轮L遗留，未提交；没有把dirty状态误称新篡改或干净基线。

**决定：真实调用0次，L-01/02/03/04全部not_run；未进入真实配置/SDK预检及Live调用段。** 案例哈希776c3c583fa3dd7cab14c92019f0f40a6d1b4aa553403b85603a8bbad9d67469及规范哈希269e393f08364467cd40e4bf1918ef5351706aace55900a0c9668c13a9e4fff0按CRLF→LF匹配；计划与上轮保存JSON相同。四例公开非敏感数据、固定父上下文、adapter_dto/无数据库、四槽/单例一次/零SDK与外层重试、失败/持久化停跑经离线审阅及测试确认。服务端配置的实际bailian/Qwen/Host/Key有效性未检验；没有凭空声称真实配置已通过。

阻断证据：L的SUITE_HASH/RUBRIC_HASH是预期值，但source_hashes仅在sample创建真实报告时计算；上轮offline-plan.json和document-scope-check.json没有源码哈希，L入口及案例仍未跟踪，旧K提交不能覆盖L改动。定向搜索docs/evals/.cache/agent004l未找到既有L源码冻结清单，无法满足本次“源码哈希符合既有冻结记录”。不是发现源码哈希不匹配，而是此前未保存预期基准。上轮准备遗漏了这一证据，本轮不能通过现在补算哈希冒称历史冻结后继续。当前诊断哈希单独标current_source_hashes_for_diagnosis_only，未改Prompt/Schema/案例/rubric/Temperature/调用入口。

| 本轮实际检查 | 结果 |
| --- | --- |
| `.venv/Scripts/python.exe evals/run_knowledge_quality_l.py` | 退出0，默认离线计划。对比上轮JSON相同；未创建正式输出或账本。[计划](../.cache/agent004l-preflight-20261124/offline-plan.json)。 |
| `.venv/Scripts/pytest.exe -q backend/tests/test_knowledge_quality_l.py --basetemp=.cache/agent004l-preflight-20261124/pytest-tmp` | **26 passed，3.44s**；Fake SDK授权/四槽/单例一次/双请求拒绝/失败停止/未知中断/持久化失败/usage未知/参数unset/案例及规范篡改/默认离线访问保护。[日志](../.cache/agent004l-preflight-20261124/fake-sdk-tests.txt)。 |
| `.venv/Scripts/python.exe evals/check_knowledge_g_history.py` | 退出0，22份历史G/v1/v3等证据哈希一致；不重放正式采样。[检查结果](../.cache/agent004l-preflight-20261124/history.json)。 |
| 本地只读哈希、计划、路径核对 | 案例/规范符合预期，正式.cache/knowledge-quality-l-budget及.cache/knowledge-quality-l均不存在；当前源码哈希仅诊断用途。[预检记录](../.cache/agent004l-preflight-20261124/preflight.json)。 |

计划比较首次按UTF-8读取旧输出失败（UnicodeDecodeError）；两个PowerShell重定向计划实际为gb18030，按该编码读取后JSON一致。没有重写旧计划或将此错误伪装模型失败。固定案例/规范仍按原UTF-8文件哈希；没有修复采样器编码或更改实验条件。

审核报告：[AGENT004L_LIVE_REVIEW.md](AGENT004L_LIVE_REVIEW.md)完整列出四例用户问题、公开材料、固定预期、每例not_run及未观察项目；没有模型输出可展示，不以空卡片/空Quest/拒答伪装成功响应。Token usage全部unknown（无SDK响应），无调用Token总量可相加；所有语义维度not_rated，科学正确性未核实，不给Codex初评分。未生成正式raw.json或attempt，未消耗调用槽。

未设置PYTHONPATH/MOCK_MODE/MODEL_MAX_RETRIES临时覆盖，未进入需要try/finally恢复的正式调用段；调用方环境原值保留，未改.env。没有打印Key、专属Host或.env内容；没有个人数据库或正式Star/Run/Quest写入，无commit/push/云连接/部署。本轮仅新增预检产物和审核/维护文档，既有源码/实验条件保持；链接/修改范围及git diff --check另行检查。未重跑全量pytest、Ruff、前端或浏览器，因为本轮无业务代码/依赖修改；上轮497 passed及96个前端测试是旧轮证据，不称本轮重跑。

为什么用户需要：消费真实额度前确认实验版本可追溯。Agent系统解决什么：防止运行时记录的当前源码哈希被当成事先冻结版本证明，将执行证据与质量评分分开。学到什么：上轮案例/评分标准冻结完整，但源码冻结基准漏存；Fake通过也不能补齐这项历史证据。本轮没有模型质量样本或提升结论。M3穿插M2仍未整体完成，状态/P0/P1只见本日Backlog。下一步明确可追溯源码冻结基准及处理方式，等待用户后续指示；不自行继续第一轮/第二轮采样。

本轮收尾检查：git diff --check通过；41个新增/变更Markdown本地链接目标存在（未认证外链/历史锚点）；8个诊断源码哈希在文档交付后保持相同，前后历史保护检查JSON一致。工作区11个tracked修改、5个新增（含原L遗留），暂存区为空；细节保存在.cache/agent004l-preflight-20261124/delivery-check.json。


<a id="agent-004-l-first-live-20261124"></a>
## 2026-11-24 · AGENT-004-L 新正式冻结基准与首次真实采样

来源：用户本轮明确允许建立当天“首次真实采样前正式冻结基准”，并通过全部预检后直接沿用原最多4次/每例1次/零重试/失败不补跑授权，不是新增4次。此前[预检停止报告](AGENT004L_LIVE_REVIEW.md)及.cache/agent004l-preflight-20261124证据原样保留；未伪造11-23源码记录。本轮先读AGENTS/路线图/Backlog/Idea及最新验证，审阅L完整采样器/案例/规范、实际本地导入链、相关K源码/测试/浏览器diff、未跟踪L文件。8个此前诊断源码哈希仍一致；K生产相关diff仅无材料Mock fallback，Live Prompt/Schema/参数无未审阅变化。

### 基准范围与时间

**首次真实采样前正式冻结基准**实际时间：**2026-11-24T17:17:38.667958+08:00** / 09:17:38.667958Z。HEAD=5978d72fb4143174f99e95b84d0b35d259d8db0c，dirty=true。独立忽略目录[冻结清单](../.cache/knowledge-quality-l-freeze-20261124/manifest.json)、[快照](../.cache/knowledge-quality-l-freeze-20261124/snapshot)、[K差异补丁](../.cache/knowledge-quality-l-freeze-20261124/k-related.patch)；manifest自身SHA256=37415053368862a8056106d0bba99f47acb86e115fd703ec93b3b034aeb0e81f。

23文件逐字节SHA256及CRLF→LF配套值：app/__init__/config/model_adapter/learning/schemas/rules；L入口、check_learning_quality、共享v3纯规则与持久化函数、run_live预检；固定案例/rubric；pyproject.toml/uv.lock；conftest及L/共享评测测试；忽略目录内冻结guard/6项测试/配置预检/一次调用脚本/scope/K补丁。完整快照包含相关未跟踪文件，依赖实际版本与Python版本记录在清单；前端/数据库不在adapter_dto调用链，不扩大其环境验证。无.env/真实凭据/私人材料。新增保护只在忽略目录，无产品/采样源码或依赖变更。冻结后未修改实验相关文件，调用前guard及调用后全23文件校验通过。

### 本轮实际命令与结果

环境Windows PowerShell、项目.venv Python3.12；所有测试只用Fake/临时隔离库，不访问个人库。

| 实际命令/动作 | 结果及证据 |
| --- | --- |
| `.venv/Scripts/python.exe .cache/knowledge-quality-l-freeze-20261124/test_freeze_guard.py` | 新增**6 passed，0.108s**；同字节、含换行的源码变化、缺文件、快照修改、路径逃逸、禁止.env。[日志](../.cache/knowledge-quality-l-freeze-20261124/freeze-tests.txt)。 |
| `.venv/Scripts/pytest.exe -q backend/tests/test_knowledge_quality_l.py --basetemp=.cache/knowledge-quality-l-freeze-20261124/pytest-tmp` | 既有**26 passed，4.06s**，未改测试以绕过保护。[日志](../.cache/knowledge-quality-l-freeze-20261124/fake-sdk-tests.txt)。 |
| `.venv/Scripts/python.exe evals/run_knowledge_quality_l.py` | 默认离线计划通过；固定案例/规范哈希仍匹配原SUITE_HASH/RUBRIC_HASH，四例公开非敏感、顺序L-01→02→03→04；L-04固定公开父上下文不生成父Run。[计划](../.cache/knowledge-quality-l-freeze-20261124/offline-plan.txt)。 |
| `.venv/Scripts/ruff.exe check --no-cache backend evals` | 通过。[日志](../.cache/knowledge-quality-l-freeze-20261124/ruff.txt)。 |
| `.venv/Scripts/python.exe evals/check_knowledge_g_history.py` | 调用前后均通过，22份G/v1/v3等证据一致；只读核对未重放。[前](../.cache/knowledge-quality-l-freeze-20261124/history-before.json)/[后](../.cache/knowledge-quality-l-freeze-20261124/history-after.json)。 |
| 调用方 `. .cache/knowledge-quality-l-freeze-20261124/launch-once.ps1` | try/finally保存/设置/恢复PYTHONPATH、MOCK_MODE、MODEL_MAX_RETRIES。真实Settings离线预检bailian/qwen3.8-flash、mock=false、max_retries=0、max_tokens=2048、timeout=30通过；不打印Key/专属Host。正式L目录未用，调用前重新校验23文件后，仅一次执行用户指定CLI命令。 |
| `.venv/Scripts/python.exe evals/run_knowledge_quality_l.py --allow-live --authorization 'AGENT-004-L:4'` | **退出1，实际1请求**，L-01 failed/invalid_tool_call；L-02/03/04 not_run，未重试/补跑。只有L-01 attempt/result及plan，无complete。[原始报告](../.cache/knowledge-quality-l/raw.json)、[账本](../.cache/knowledge-quality-l-budget)。 |
| 调用后源码/账本/环境核对 | 全23冻结文件未变；报告6项source_hashes按各自算法全部匹配基准（runner原字节，其余LF规范化），suite哈希、HEAD及dirty一致；旧报告字节不变。1个attempt；环境原值及存在性恢复true。[核对](../.cache/knowledge-quality-l-freeze-20261124/postflight.json)、[恢复记录](../.cache/knowledge-quality-l-freeze-20261124/environment-restoration.json)。 |

### 实际结果及证据边界

L-01唯一SDK响应usage为input2620/output495/total3115，耗时12552ms。实际参数qwen3.8-flash、timeout30、max_retries0、max_tokens2048、use_responses_api=false、enable_thinking=false，tool_choice=generate_quest_proposal。Temperature/top_p/seed/penalties均未显式设置，temperature=null/not_explicitly_set，供应商实际默认值未知。后三例usage=unknown（无请求），不伪造SDK返回0。剩余3个未执行槽不能补用。

invalid_tool_call分类在adapter检测invalid_tool_calls、tool_calls数量或名称不符时产生；本次冻结版报告未保存失败响应正文/tool_calls详情，因此无法判明具体分支或还原495输出Token。不能猜测为未调用工具/错误名称/多工具，不能声称模型未生成文本。没有合法DTO：raw_output/validated_output/gate/quest为null，structure_valid=null，来源/引用偏移/确定性修正/预算规则未运行，不将null解释为模型主动拒答/零Quest成功。失败属于工具协议校验，不是已完成的科学/语义评价。

[完整四例审核报告](AGENT004L_FIRST_LIVE_REVIEW.md)逐例保留问题/材料/预期、实际可观察状态/usage及未取得内容的原因；无可展示的合法知识卡片/discovery/Quest/questions，失败响应缺失限制明示、不伪造。全部人工维度not_rated，科学正确性未独立核实，无Codex初评。未自动修复输出、Prompt、Schema或工具；未开展第二轮/追加调用，未访问个人正式库或创建Star/Run/Quest，未修改.env、commit/push/云连接/部署。

本轮未重跑无关全量pytest、前端/浏览器及PG/容器：用户明确不扩大UI范围，且未改业务源码/依赖；此前497后端/96前端是旧轮证据，不称本轮通过。当前M3穿插M2未整体完成，状态与剩余P0/P1只见Backlog。

为什么用户需要：让首次真实采样有可追溯的版本、额度和失败证据。Agent系统解决什么：补齐调用前冻结→一次受控请求→SDK实际usage与停止状态的链条。学到什么：供应商首个响应未满足当前工具协议；Fake/冻结保护通过不能保证Live兼容，更不证明知识质量。本轮没有知识能力或产品策略提升结论。下一步仅人工审阅失败及证据缺口；不自动用剩余3槽继续。

交付收尾：git diff --check通过；冻结目录经git check-ignore确认被忽略。71个新增/变更Markdown本地链接目标存在（不认证外链/历史锚点）；四例完整问题/材料/固定预期均在新审核报告。最终23文件冻结校验、raw/账本校验、先前停止报告哈希通过；工作区11个tracked修改、6个新增（包含前轮遗留），暂存区空。详细结果保存在.cache/knowledge-quality-l-freeze-20261124/delivery-check.json。

<a id="agent-004-m-20261124"></a>
## 2026-11-24 · AGENT-004-M 工具协议诊断与独立采证准备

范围来源：用户本轮任务书；真实Qwen额度0。先读AGENTS/路线图/Backlog、IDEA-005/006与L最新记录，审阅config/adapter/锁定及实际SDK、L采样器/冻结快照/raw/预算。未发现漏存的失败响应字段，L-01具体协议分支与根因不可恢复；未猜测495输出Token。详细字段位置、模拟矩阵、教学代码及精确实验条件见 [M交付报告](AGENT004M_DIAGNOSTICS.md)。

本轮只新增内存白名单协议诊断、公开材料专用M单槽采证/冻结及24项离线测试，原拒绝及Pydantic校验保持。未改Live Prompt/ProposalResult/Temperature/max_tokens/tool_choice/模型/重试/知识Quest策略/config/锁文件；旧L Mock改动是原工作区内容。未改.env、未访问个人库、未重放历史采样、未commit/push/云连接/发布。M正式输出/额度目录均未创建；快照为离线准备，不是请求授权。

环境：Windows PowerShell、项目.venv Python3.12、仓库已有Node22.23.3与frontend/node_modules。pytest conftest禁.env、清空真实Key、Mock/Fake并使用tmp隔离SQLite；实际SDK转换测试只调用本地转换函数，无网络。所有写入限本项目。

| 实际命令/检查 | 本轮结果/证据 |
| --- | --- |
| `.venv/Scripts/pytest.exe -q backend/tests/test_tool_diagnostics_m.py --basetemp=.cache/agent004m/expanded-tmp` | **24 passed，10.08s**；九类矩阵、fail closed、诊断异常、敏感canary、实际SDK本地转换、独立单槽/失败中断/存储/冻结保护。[日志](../.cache/agent004m/m-tests.txt)。 |
| `.venv/Scripts/pytest.exe -q -rs --basetemp=.cache/agent004m/final-tmp` | **521 passed / 1 skipped / 1 warning，72.80s**；未排除历史测试。PG未配置隔离集成环境跳过；warning为既有故意非法model_copy序列化提示。[日志](../.cache/agent004m/pytest-final.txt)。 |
| `.venv/Scripts/ruff.exe check --no-cache backend evals` | 通过。[日志](../.cache/agent004m/ruff.txt)。 |
| Node22下 `npm run lint` / `npm run typecheck` / `npm run test` / `npm run build`（frontend） | 四项退出0；**96 tests / 4 files**，build 1581 modules。[lint](../.cache/agent004m/frontend-lint.txt)、[typecheck](../.cache/agent004m/frontend-typecheck.txt)、[test](../.cache/agent004m/frontend-test.txt)、[build](../.cache/agent004m/frontend-build.txt)。 |
| `.venv/Scripts/python.exe .cache/agent004m/check_evidence.py` | Fake实际调用与L已存请求的messages、tool_schema、tool_options、构造参数全部相同；112份L文件/旧报告字节不变；当前SDK四版本与锁相同。[核对](../.cache/agent004m/evidence-check.json)、[保护清单](../.cache/agent004m/protected-before.json)。 |
| `.venv/Scripts/python.exe evals/check_knowledge_g_history.py` | 22份历史文件哈希通过，仅只读不重放。[日志](../.cache/agent004m/history.txt)。 |
| `.venv/Scripts/python.exe .cache/agent004m/prepare_offline.py` | 默认M计划无网络/SQLite/.env/数据库文件访问；独立23文件快照及manifest哈希/SDK版本验证通过，requests=0。[计划](../.cache/agent004m/offline-plan.json)、[冻结](../.cache/knowledge-diagnostic-m-freeze/manifest.json)、[准备日志](../.cache/agent004m/freeze-plan.txt)。 |
| `git diff --check` 及变更文档本地链接/范围检查 | 通过；忽略目录的离线证据未加入暂存区，最终检查见[交付核对](../.cache/agent004m/delivery-check.json)。 |

真实记录的初次失败：M测试首跑15 passed/1 failed，因共享测试config默认为max_tokens1024，M严格要求L-01的2048；修正测试配置后24项与最终全量通过，未放宽入口校验。首个完整pytest为513 passed/1 skipped，是新增后续8项测试之前的中间运行，不与最终521混为一谈。前端初次命令用了系统Node16：typecheck通过，lint因structuredClone缺失、test/build因fs/promises.constants缺失失败；切换已有Node22后四项全部重跑成功，未升级/改锁文件。

未执行：任何真实模型请求、新M真实窗口、个人数据库、浏览器E2E、PG/容器。原因：本轮真实额度0且只授权离线诊断；没有UI变动，不新增浏览器场景；独立PG/容器环境未提供。历史浏览器及L真实结果不是本轮重跑。没有取得新ProposalResult真实样本或任何语义质量评分，不宣称修复Qwen兼容或提高知识质量。

为什么用户需要：下一次协议失败能够提供分类和安全证据，减少再次无法定位的额度浪费。Agent系统解决什么：补齐SDK解析→工具协议→Schema参数三层可观测性，同时不改变候选校验和审批权限。学到什么：请求/usage不能替代响应证据；非法JSON、调用协议不合格和Schema参数错误属于不同层次，Fake只能验证处理路径，不能还原L或证明真实质量。属于Agent可靠性工程，无UI/UX或模型能力提升结论。

当前M3穿插M2未整体完成；本轮离线切片交付后停止，AGENT-004/EVAL-001整体保持in_progress。无新增已证实P0，剩余P1为UX-003、INFRA-001/002、EVAL-001。下一项仅建议新明确授权后M-01单请求，不能复用L余槽。Git HEAD仍为5978d72fb4143174f99e95b84d0b35d259d8db0c；工作区11个tracked修改、10个未跟踪文件（含既有L遗留），暂存区空，无commit/push。

<a id="internship-demo-20261129"></a>
## 2026-11-29 · M-01正式诊断 / AGENT-007实习展示

来源：用户本轮任务书。读取AGENTS/ROADMAP/Backlog、IDEA-005/006/016、L/M最新实证，复评全部未完成含deferred，新增AGENT-007/IDEA-017。当前M3穿插M2未整体完成，近期展示切片优先。旧任务不设done。

A：M调用前23文件冻结/完整快照/manifest及SDK校验、独立未用窗口、L-01输入/messages/Prompt/Schema/tool_options/实际参数一致；112份L文件、G/v1/v3等22份历史哈希通过。50项L/M Fake通过。临时进程MOCK_MODE=false、MODEL_MAX_RETRIES=0，try/finally恢复，PYTHONPATH=backend;evals；实际原命令 `.venv/Scripts/python.exe evals/run_tool_diagnostic_m.py --allow-live --authorization AGENT-004-M:1 --public-materials-only`。实际1次请求/零重试：executed、structure_valid、conditions=[]，generate_quest_proposal/object，有效1无效0、finish_reason=tool_calls。2620输入+520输出=3140 Token。只读引用检查保留知识卡、原偏移24/85更正20/85、Quest0；语义not_rated，保留超出材料推导的审阅问题，不推断L根因。[完整实际内容/自动检查](AGENT004M_LIVE_RESULT.md)。M冻结/账本/raw共29文件字节保护再次通过。任务B之后源码改变不重新冻结、不重跑M。

B/C：独立真实StateGraph的decide→条件execute_tool/finalize/clarify/stop，工具执行以原SDK tool_call_id生成ToolMessage供下一决策。程序3请求/3只读执行/单步1调用/零重试；实际状态/权限取舍见[交付](INTERNSHIP_DEMO.md)。[两条Fake证据](evidence/autonomous-paths.json)来自生产图和隔离SQLite，模型browse/search不同请求导致实际执行不同工具；不是Qwen实证。Live自主API本轮关闭，实际自主Live0。

D：`powershell -File scripts/demo.ps1`、另一终端`powershell -File scripts/demo.ps1 -Web`。Alembic迁移现有结构，七颗公开合成Star，固定`.cache/intern-demo/demo.db`且seed拒绝其他库，不清空个人库。桌面/移动[截图及2–3分钟讲解](INTERNSHIP_DEMO.md)。本机演示服务保留供用户体验，无公网发布。

E 实际环境：Windows PowerShell、.venv Python3.12、仓库Node22.23.3；pytest conftest禁.env/真实Key/trace、tmp隔离SQLite，浏览器核对目标库与合成ID。

| 实际命令/检查 | 结果与证据 |
| --- | --- |
| `.venv/Scripts/pytest.exe -q -rs --basetemp=.cache/intern-demo/delivery-tmp` | **542 passed / 1 skipped / 1 warning，97.66s**；21项新增图/Fake/API测试、旧Collect/Explore/J/K/审批全量不排除。[日志](../.cache/intern-demo/pytest-delivery.txt)。PG缺隔离环境跳过；warning为既有故意非法model_copy序列化。 |
| `.venv/Scripts/ruff.exe check --no-cache backend evals scripts/seed_demo.py` | 通过，[日志](../.cache/intern-demo/ruff.txt)。 |
| frontend在Node22执行 `npm run lint`、`npm run typecheck`、`npm run test`、`npm run build`、`npm run format:check` | [lint](../.cache/intern-demo/frontend-lint-latest.txt)、[类型](../.cache/intern-demo/frontend-typecheck-latest.txt)、[96项测试](../.cache/intern-demo/frontend-test-latest.txt)、[构建](../.cache/intern-demo/frontend-build-latest.txt)、[格式](../.cache/intern-demo/frontend-format-latest.txt)，最终结果核对记于下方。 |
| `node frontend/e2e/autonomous.mjs` | 1440/390px首页→实际只读图→足迹/摘要/ID/计数/Mock/unknown；审批409，Quest未增，无pageerror/溢出。[日志](../.cache/intern-demo/browser-latest.txt)、[运行JSON](../.cache/intern-demo/browser.json)。E2E_ALLOW_WRITE=true，DATABASE_URL核对专用库，PLAYWRIGHT_BROWSERS_PATH=项目.cache/browsers。 |
| `.venv/Scripts/python.exe .cache/intern-demo/regression_final.py` | 新隔离库`.cache/intern-demo/regression-final/preview-final.db`；smoke.mjs、continuation-preview.mjs、replenishment-preview.mjs全部退出0，双尺寸，原收集/审批/探索/反馈/偏好/知识卡/J/K通过。[日志](../.cache/intern-demo/regression-final-launch.txt)。浏览器故障注入/重试fixture未启用，明确skip，不冒称该浏览器路径通过。 |
| 证据保护/范围 | L112文件不变、G等22历史文件通过、M29文件不变；.cache/intern-demo/m-protected.json、history.txt；未重放采样。git diff --check/最终链接与任务范围核对见交付核对记录。 |

保留首轮失败：图12 passed/3 failed因夹具缺少时间估算而被正确过滤，补夹具不放宽规则；之后15通过再扩至21。前端95 passed/1 failed因新增表单违反旧空档案无文本框，限定已连接且有档案显示后96通过。首次浏览器缺系统默认浏览器，切换项目已有.cache/browsers，未安装外部文件。完整smoke原知识卡键盘焦点竞争超时，改为locator.press Enter后全套重跑成功。新增偏好字段曾引起移动长JSON溢出，改中文数值摘要后双尺寸重跑成功。中间536/539是本轮过程结果；旧521不是本轮最终结果。

F：未验证自主Qwen真实决策、用户体验、知识语义质量、PG/容器；本轮未提交推送，未触发新CI。未来授权建议仅两个公开合成Run，每Run≤3请求/≤3只读执行、合计≤6 Qwen请求，30秒/2048 tokens、tool_choice=auto、零重试、失败不补跑，公开输入/路径预期/证据范围见[精确计划](INTERNSHIP_DEMO.md)。执行前另准备冻结/不可重用账本/准确命令；本轮没有构建/执行额外Live运行器，不挪用M授权。

G：HEAD仍5978d72；未commit/push/暂存、未改.env/依赖、未访问个人正式库、未云连接/部署。保留原L/M工作区和所有历史证据。建议既有L/M准备与本轮M实际结果、自主展示实现/测试/截图/文档分组审阅后提交，本轮不执行Git写入。AGENT-007离线切片交付，用户体验/Live待验收，状态只在Backlog。无新增已证实P0；剩余P1 UX-003、INFRA-001/002、EVAL-001及AGENT-007验收。

为什么用户需要：可向招聘方运行和解释Agent闭环。Agent解决什么：工具决策、执行观察回流、程序预算与审计，保留审批/来源边界。学到什么：结构/引用通过不等于知识正确；Fake动态路径不能代替真实模型证据；未知成本不能视为免费。首页/足迹是UI价值，状态图/执行器/消息关联是Agent工程改进，不虚称模型质量提升。

交付核对追加：frontend最新lint/typecheck/build/format全部通过，96 tests/4 files通过；542后端为最终回归。新增本地文档链接139项检查0断链，git diff --check通过、暂存区空；M29文件字节不变。完整Git文件清单与模式/额度边界见[交付核对](../.cache/intern-demo/delivery-check.json)。本机演示服务保留，停止新增开发/真实请求，等待用户体验及未来独立授权。

<a id="agent007-live-20261129"></a>
## 2026-11-29续轮 · AGENT-007主按钮/正式真实验证/体验收尾

用户实际体验反馈按钮不明显，授权两个公开合成场景、总计≤6真实Qwen请求、每Run≤3请求/≤3工具、单步1工具、零重试、失败不补跑、仅只读专用库；不适用于L/M/日常Live。读取规则/路线/Backlog、IDEA-017/既有Fake证据与上轮542/96验证，复评全部未完成含deferred，维持P1与既有依赖，不把旧AGENT-004/EVAL-001设done。

实际结果：A三轮search_stars(海洋)→get_star_details(demo-ocean)→请求browse_stars(limit5)，前两项实际执行并通过SDK原tool_call_id回流；第三轮读取工具被硬预算拒绝，没有第四次请求、没有最终建议。调用协议均合法，finish_reason均tool_calls，完整用户可见文本均空；3247输入/81输出/3328总Token，Run6161ms。正式运行器对任何safe_error均停全窗口（比用户列举的SDK等故障停跑更保守），因此A预算停止后B not_run、0请求，余3槽不补用。取得真实工具/观察回流，未取得含最终方向的端到端成功。完整公开目标/数据/逐轮响应/usage/关联/诊断：[审核](AGENT007_LIVE_REVIEW.md)、[已审阅公开JSON](evidence/agent007-live.json)。不推测隐藏决策原因，不混用Fake或历史结果。

正式准备先实际保存源码快照/manifest哈希，再独立重算验证源码、案例、原Prompt内容、Schema、SDK/依赖版本、配置、初始库哈希；公开完整初始数据与preflight关联哈希保存。正式入口`evals/run_autonomous_live.py --prepare`与`--allow-live --authorization AGENT-007:2runs:6requests`分开执行，prepare/采样均拒绝已有窗口，不可重放。复用v3 durable_create/snapshot、原配置校验、SDK版本/类型辅助，不改L/M入口。唯一BudgetClient在每次SDK invoke前持久化/fsync attempt，SDK及外层零重试，模型只能选白名单，query_only只读连接。源库`.cache/agent007-live/source.db`七颗合成Star/1明确偏好、Quest/Reflection/Run初始0，前后文件SHA-256相同。Temp环境try/finally恢复并输出确认，trace关闭，未改.env/Key/个人库。日常API仍拒绝自主Live，viewer新增操作仍Mock。

代码审阅发现第三次读取工具旧图会执行无法再观察的第三工具，调用前已修为当场stop；第三次合法final/clarify仍可结束。Prompt只提常量供冻结，内容保持；不在真实失败后修Prompt/配置补跑。按钮缺primary是灰色原因；复用现有紫色样式/Compass/各状态，分钟预算并排换行，表单边线分隔规则建议，研发术语从主按钮移走。用户可见停止原因中文化，真实usage长行移动换行。属于UI可用性与Agent预算/采证工程，不是模型质量提升。

| 本轮实际命令/检查 | 结果 |
| --- | --- |
| `.venv/Scripts/pytest.exe -q backend/tests/test_autonomous.py backend/tests/test_autonomous_live.py --basetemp=.cache/agent007-live/ready2-tmp` | **30 passed，2.08s**，正式调用前；单一预算/attempt、真实消息关联、SDK/持久化失败停B、不可重用、敏感信息/隐藏块不保存、环境恢复、固定SDK无重试配置、第三请求路由。[日志](../.cache/agent007-live/preflight-tests-final.txt)。 |
| `.venv/Scripts/python.exe .cache/agent007-live/preflight.py` | 实际冻结保存后重算通过，独立账本未用、只读源库/完整初始数据核对、配置30秒2048tokens零重试，无真实请求。[预检](../.cache/agent007-live/preflight.json)。 |
| `.venv/Scripts/python.exe evals/run_autonomous_live.py --allow-live --authorization AGENT-007:2runs:6requests`，PYTHONPATH=backend;evals | **实际3请求**，A stopped、B not_run、window closed、环境恢复。[入口输出](../.cache/agent007-live/execution.txt)、[不可重用账本](../.cache/agent007-live/budget/closed.json)。本轮唯一真实调用入口。 |
| `.venv/Scripts/pytest.exe -q -rs --basetemp=.cache/agent007-live/full-tmp` | **551 passed / 1 skipped / 1 warning，72.82s**，全量不排除历史；PG未配置隔离环境skip，warning为既有故意非法model_copy序列化。[日志](../.cache/agent007-live/pytest.txt)。旧542不是本轮结果。 |
| `.venv/Scripts/ruff.exe check --no-cache backend evals scripts/seed_demo.py scripts/prepare_live_demo.py` | 通过；没有依赖/锁文件/数据表变更。 |
| Node22.23.3 frontend分别执行lint/typecheck/test/build/format:check | 全部通过，**96 tests/4 files**，build1581modules。[lint](../.cache/agent007-live/frontend-lint-delivery.txt)、[类型](../.cache/agent007-live/frontend-typecheck-delivery.txt)、[test](../.cache/agent007-live/frontend-test-delivery.txt)、[build](../.cache/agent007-live/frontend-build-delivery.txt)、[格式](../.cache/agent007-live/frontend-format-delivery.txt)。 |
| `node frontend/e2e/autonomous.mjs`，E2E_ALLOW_WRITE=true，DATABASE_URL=专用viewer路径，PLAYWRIGHT_BROWSERS_PATH=项目.cache/browsers | 1440/390px按钮primary/hover色/键盘focus-visible/loading/disabled，延迟响应重复提交仅1次API请求；实际Mock图到足迹，Quest未增、无pageerror/溢出，截图更新。[日志](../.cache/agent007-live/button-browser-final.txt)。 |
| `node frontend/e2e/autonomous-live-review.mjs`，同一专用viewer | 真实A Live足迹读回、usage3328/预算停止/顺序/ID，双尺寸；实际Mock一分钟无结果澄清；明确Mock失败UI夹具，不冒称真实SDK失败。额外Live0，Quest未增。[日志](../.cache/agent007-live/review-browser-delivery.txt)、[证据](../.cache/agent007-live/review-browser.json)。 |
| `.venv/Scripts/python.exe .cache/agent007-live/regression.py` | 新专用`.cache/agent007-live/regression/preview-final.db`，smoke.mjs/continuation-preview.mjs/replenishment-preview.mjs全退出0；Collect/Explore/审批/反馈/偏好/知识卡/J/K双尺寸通过。[日志](../.cache/agent007-live/regression.txt)。浏览器故障注入/retry fixture仍明确skip，未混称通过。 |
| `.venv/Scripts/python.exe scripts/prepare_live_demo.py`及新目录portable/viewer.db重建 | 从审核JSON离线Alembic迁移/种子/真实AgentRun导入成功，幂等再次运行通过；不依赖私库或原始SDK、不调用模型。[便携重建日志](../.cache/agent007-live/portable-viewer.txt)。 |

首轮失败保留：28项测试通过后Ruff发现lambda赋值，改def；扩展SDK失败停B测试暴露默认参数捕获原verify/ledger路径，首跑29通过/1失败且0真实请求，改显式传入后30通过，正式冻结在修正之后。首次按钮hover断言抢在CSS过渡结束前，改等待实际色值；首次Live移动端真实Token JSON长行溢出，局部换行修复后通过。失败UI夹具首轮只拦截列表未拦截详情，超时；补充同一Mock详情响应后通过。均为本轮实际失败，不删日志，不用补发Live验证。

未执行：B、任何第四次或新Live、真实最终建议/最终来源验证、长期稳定性、PG/完整容器、新CI。原因：正式全窗口安全停跑；其余不在本轮环境/授权。真实结果不能证明知识正确，不用Fake替代。AGENT-007维持in_progress等待最终人工验收；无新增已证实P0，剩余P1为UX-003、INFRA-001/002、EVAL-001和AGENT-007验收/结束策略缺口。当前M3穿插M2仍未整体完成。

所有初始39文件保留，本轮追加范围/排除项见[提交建议](COMMIT_REVIEW.md)，没有暂存/commit/push/Cloud/发布。冻结后没有修改参与实验的生产源码/Prompt/Schema/配置。历史163文件及本次正式冻结/原始证据/账本、源库哈希与Git状态/链接检查在下方最终核对追加。截图“before”为首轮实际页面，本轮after/focus/loading/Live足迹为本轮实际浏览器结果，非模型生成。

用户需要：更明显的主操作、可解释真实研发实证。Agent系统解决：统一计数、持久化尝试、只读库、观察关联和最后一轮路由。学到：硬预算保护成功但模型未按时交付；程序安全与产品收束必须分别验证。后续只等待人工验收和提交授权，不扩大基础设施或使用剩余额度。

最终交付核对：21文件正式源码/快照/运行配置及源库再次verify通过；历史163文件与本次冻结/账本/results合计196文件字节不变，正式attempt仅3份、closed存在。179项新增本地链接0断链，git diff --check通过，公开JSON无禁止SDK/密钥字段、变更文件密钥模式扫描0命中。HEAD仍5978d72，17个tracked修改、38个新增文件（含原39文件），暂存区空，依赖/.env相关无diff。完整清单见[交付核对](../.cache/agent007-live/delivery-check.json)。演示viewer本机服务保持运行供最终人工验收，新增操作仍Mock；本轮到此停止，不额外请求或提交。

<a id="agent007-closeout-20261129"></a>
## 2026-11-29最终收束 · AGENT-007预算阶段与命名终态（离线）

来源用户本轮任务书，真实Qwen授权0。读取规则/路线/Backlog、IDEA-017和首次Live/上轮551回归实证，复评全部未完成含deferred，当前仍M3穿插M2。旧Live保持3请求3328Token，A实际search/details并观察回流、第三次browse预算拒绝，无最终；B未执行，旧窗口closed。所有原报告/公开JSON/冻结/源库/账本保留，未重跑。

当前策略：每请求首条SystemMessage明确used_requests、remaining_requests_including_current、request_number、stage。前两轮5工具auto，允许提前finish/clarify；仅剩最后1次时PhaseDecisionClient只绑定submit_exploration_result，named-function格式，不暴露读取工具。Terminal方向+非空已见Star IDs或不足原因二选一，内部复用原finalize/clarify及来源/预算/状态校验；终态提交不计读取执行数、不给审批权限、不自动填建议。错协议/结构/来源/阶段仍关闭，3请求硬上限与零重试保持。详见[收束交付](AGENT007_CLOSEOUT.md)。

兼容性：先核对安装langchain-openai1.7.0/core1.6.9/openai3.28.0/pydantic2.14.0及bind_tools源码名称→对象映射；查阅百炼官方Function Calling文档，明确Qwen非思考required不保证调用且思考模式不支持required/named对象。本实现enable_thinking=false，使用named终态而非required。随后当前SDK通过httpx.MockTransport实际序列化/解析，驱动生产图和隔离SQLite：[公开本地SDK证据](evidence/agent007-closeout-sdk.json)。这是真SDK+假HTTP响应，不是供应商网络兼容或新Qwen结果，合成usage不是实际消费。未保存Key/头/隐藏推理/SDK对象。[官方依据](https://help.aliyun.com/zh/model-studio/qwen-function-calling)。

| 实际检查/命令 | 本轮结果 |
| --- | --- |
| `.venv/Scripts/pytest.exe -q backend/tests/test_autonomous.py backend/tests/test_autonomous_live.py backend/tests/test_autonomous_closeout.py --basetemp=.cache/agent007-closeout/targeted-tmp` | **43 passed，2.88s**；之后扩展6项窗口/冻结检查进入全量。两工具+终态、提前结束/澄清、最后不能检索、无依据、协议/结构/来源、关联与硬上限、当前SDK真实请求体均覆盖。[日志](../.cache/agent007-closeout/targeted.txt)。 |
| `.venv/Scripts/pytest.exe -q -rs --basetemp=.cache/agent007-closeout/delivery-tmp` | **570 passed / 1 skipped / 1 warning，75.16s**；旧Collect/Explore/审批/J/K全量未排除。PG缺隔离环境skip；warning为既有故意非法model_copy序列化。[最终日志](../.cache/agent007-closeout/pytest-delivery.txt)。本轮首个完整回归同570/1/1，122.25s，之后只隔离窗口测试ROOT使未来账本存在不影响测试，再全量重跑；旧551不是本轮结果。 |
| `.venv/Scripts/ruff.exe check --no-cache backend evals scripts/seed_demo.py scripts/prepare_live_demo.py` | 通过。[日志](../.cache/agent007-closeout/ruff-delivery.txt)。无依赖/迁移/产品UI变化。 |
| Node22.23.3 frontend `npm run lint/typecheck/test/build/format:check`（分别执行） | 类型/构建通过，**96 tests/4 files**；最后lint/格式在浏览器临时配置移除后通过。[lint](../.cache/agent007-closeout/frontend-lint-final.txt)、[类型](../.cache/agent007-closeout/frontend-typecheck.txt)、[测试](../.cache/agent007-closeout/frontend-test.txt)、[构建](../.cache/agent007-closeout/frontend-build.txt)、[格式](../.cache/agent007-closeout/frontend-format-final.txt)。 |
| `.venv/Scripts/python.exe .cache/agent007-closeout/regression_final.py` | 专用新库`.cache/agent007-closeout/regression-final/preview-final.db`；smoke/continuation-preview/replenishment-preview三个既有浏览器脚本逐项结果见[日志](../.cache/agent007-closeout/regression-final.txt)，双尺寸；原Collect/Explore/审批/J/K。浏览器故障注入/retry fixture仍明确skip，不混称该路径通过。 |
| `.venv/Scripts/python.exe evals/run_autonomous_live.py --window final-v1 --prepare`，PYTHONPATH=backend;evals | 真实请求0，21文件实际源码快照/manifest哈希保存后重新verify；独立source.db迁移并填七颗公开合成Star/1偏好、Quest/Reflection/Run0，冻结案例/Prompt/阶段工具Schema/策略版本/预算日程/配置/SDK与库哈希，临时环境try/finally恢复。[日志](../.cache/agent007-closeout/prepare.txt)、[新冻结](../.cache/agent007-final-v1/freeze/manifest.json)。 |
| `.venv/Scripts/python.exe .cache/agent007-closeout/preflight.py`及独立verify | 21文件/源码副本/SDK/配置/源库重算通过，公开完整初始库和preflight关联哈希保存。budget与results均不存在、attempt0。[预检](../.cache/agent007-final-v1/preflight.json)。未构造或invoke真实模型。 |

本轮失败如实保留：首个旧知识卡浏览器键盘操作仍抢在应用自动结果聚焦前，原文详情未打开超时；改测试等待应用结果容器真实获得焦点再Enter，保留键盘/详情断言，未修改产品焦点行为。首个format:check正遇浏览器启动器生成临时vite.preview-k.config.ts，报告其格式不符；该临时文件按启动器finally移除后再跑通过，不将临时配置提交。其余应用/SDK/图单测无失败。本轮真实模型请求0、没有产生模型/Token统计改善。

运行器复用原文件，不新建通用平台：受限--window final-v1选原A（完整目标/约束不改）、总3请求、路径.cache/agent007-final-v1，旧prepare/live CLI操作拒绝；新账本不复用旧3槽。未来精确命令为 `.venv/Scripts/python.exe evals/run_autonomous_live.py --window final-v1 --allow-live --authorization AGENT-007-FINAL-v1:1run:3requests`，必须用户另行授权后才能执行。本轮未调用，失败不补跑/零重试/每步单工具/只读/来源权限校验保持。新策略真实SDK/供应商终态行为、方向质量、最终来源实证仍not_run；PG/容器/新CI未执行。

当前离线收束增量可在用户授权后提交，不能宣称真实自主最终闭环已完成；AGENT-007维持in_progress。无新增已证实P0；剩余P1 UX-003、INFRA-001/002、EVAL-001及AGENT-007真实最终闭环/人工验收。分组审阅/排除清单更新于[COMMIT_REVIEW](COMMIT_REVIEW.md)。未暂存/commit/push、未改.env/依赖、未访问个人库/Cloud/部署。本轮新策略未修改旧报告/证据，冻结与历史字节核对、文档链接/secret模式/最终Git状态见下方追加核对。

为什么用户需要：在有限演示额度内交付最终方向或明确不足。Agent解决什么：显式预算感知、最后阶段的工具权限收缩及严格终态门控。学到什么：只阻止第四请求不够，必须把结束阶段传给模型并在SDK和执行器两层限制工具；本地兼容通过仍不等于真实服务成功。是Agent可靠性改进，无新增UI或模型质量提升实证。完成后停止，等待新单场景真实授权及提交授权。

最终核对追加：201份旧历史/冻结/账本/公开证据SHA-256全部不变；新final-v1的21文件源码/快照/runtime/源库独立verify通过，budget目录/results/attempt均不存在，本轮真实调用0。206项本地文档链接0断链、git diff --check通过、公开SDK假传输JSON无禁止字段、密钥模式0命中。HEAD仍5978d72，17个tracked修改、41个新增文件、暂存区空，依赖/.env相关无diff；[完整交付核对](../.cache/agent007-closeout/delivery-check.json)。现有本机审计viewer以后端新代码重启，仍强制Mock新增请求，无自动模型调用；到此停止等待单独真实调用及提交授权。

<a id="agent007-final-live-20261130"></a>
## 2026-11-30 · AGENT-007-FINAL-v1正式海洋A验证与展示收尾

用户明确授权仅已冻结final-v1海洋A≤3次Qwen、零重试、失败不补跑、公开合成隔离库/只读与终态。先读AGENTS/路线/Backlog、IDEA-017及上轮570/96与旧Live实证；复评全部未完成含deferred，P0无新增证据，P1与旧依赖不变。当前M3穿插M2，AGENT-007维持in_progress等待最终人工体验与提交授权。

预检实际通过：21文件源码/完整快照/manifest哈希、SDK/依赖、原Prompt/Schema/案例/配置/两阶段契约、隔离初始库均一致；源库7合成Star/1偏好、Quest/Reflection/Run0，query_only=ON；201份历史SHA-256相同，attempt0/预算目录未用。49项相关Fake测试49 passed，5.15s。没有修改实验条件、补建或重做冻结。预检记录：[本轮](../.cache/agent007-final-review/preflight.json)，旧冻结manifest SHA为73bcd9657e147e25ec4cd2ff7d174a3faaae835792448974762196dab2a3b617。

准确命令`.venv/Scripts/python.exe evals/run_autonomous_live.py --window final-v1 --allow-live --authorization AGENT-007-FINAL-v1:1run:3requests`，PYTHONPATH=backend;evals；SDK/外层无重试，每请求预写/fsync attempt，原窗口不复用，runner及外层PYTHONPATH try/finally恢复，trace关闭。**实际3请求**：search_stars(query海洋)→get_star_details(demo-ocean)→submit_exploration_result(direction/ID)，2次真实只读执行，前两次结果按SDK真实tool_call_id进入下一真实请求。阶段分别exploration/exploration/final，预算0/3→1/2→2/1，第三次仅终态工具。三轮各有效1无效0、conditions=[]、finish_reason=tool_calls，content普通字符串为空，最终方向在工具参数。逐轮Token1018/25/1043、1149/29/1178、981/94/1075；合计**3148输入+148输出=3296 Token**。invoke与采证2115/843/1585ms，Run4933ms。未增加第四次、正式Quest或档案/偏好写入；源库哈希未变，closed3、attempt3。技术协议与含方向的真实工具循环交付成功；人工体验pending、科学关键词未独立核实。完整原样建议及分层审核：[正式报告](AGENT007_FINAL_LIVE_REVIEW.md)、[已审核公开证据](evidence/agent007-final-v1.json)。

旧A3请求3328Token、第三次browse预算拒绝/无最终、B未执行保持；不能以本次结果覆盖旧历史或以两次单样本推断稳定提升/性能改善。未保存隐藏推理、Key、响应头或完整SDK对象。没有新产品/Java/Prompt/Schema/依赖/数据库结构变更；只为既有离线足迹导入增加--final-evidence选择已审核JSON，独立request_key保留旧Run，新增用户请求仍Mock。完整现有分组提交审阅已更新，不含缓存、数据库或原始SDK数据。

| 实际命令/检查 | 本轮结果与证据 |
| --- | --- |
| `.venv/Scripts/python.exe .cache/agent007-final-review/preflight.py` | 上述完整只读预检通过，0请求、环境恢复；没有重复运行会排他写旧preflight的准备脚本。 |
| `pytest -q backend/tests/test_autonomous.py backend/tests/test_autonomous_live.py backend/tests/test_autonomous_closeout.py --basetemp=.cache/agent007-final-review/preflight-tmp` | **49 passed**，正式调用前。[日志](../.cache/agent007-final-review/tests.txt)。 |
| 正式原入口 | **3请求、A executed/complete_loop=true/completed**，窗口关闭。[日志](../.cache/agent007-final-review/execution.txt)、[closed](../.cache/agent007-final-v1/budget/closed.json)。 |
| `.venv/Scripts/pytest.exe -q -rs --basetemp=.cache/agent007-final-review/full-tmp` | **570 passed / 1 skipped / 1 warning，64.88s**，全量含旧Collect/Explore/审批/J/K。PG未配置隔离环境skip；warning为既有故意非法model_copy序列化。[日志](../.cache/agent007-final-review/pytest.txt)。上轮570不是本轮替代证据。 |
| Ruff backend/evals/prepare_live_demo.py | 通过，[日志](../.cache/agent007-final-review/ruff.txt)。 |
| Node22 frontend lint/typecheck/test/build/format:check（分别执行） | 五项通过，**96 tests/4 files**，build1581 modules。[lint](../.cache/agent007-final-review/frontend-lint.txt)、[类型](../.cache/agent007-final-review/frontend-typecheck.txt)、[test](../.cache/agent007-final-review/frontend-test.txt)、[build](../.cache/agent007-final-review/frontend-build.txt)、[格式](../.cache/agent007-final-review/frontend-format.txt)。 |
| `.venv/Scripts/python.exe scripts/prepare_live_demo.py --final-evidence` | 已审阅JSON→专用viewer离线导入成功、再次执行幂等；新目录portable/viewer.db从公开JSON迁移/重建通过，[日志](../.cache/agent007-final-review/portable.txt)。无模型调用，旧失败Run不改。 |
| `node .cache/agent007-final-review/browser.mjs`，PLAYWRIGHT_BROWSERS_PATH=项目.cache/browsers | API核对7合成Star、当前连接Mock、已保存Live run_id；1440/390px最新完整方向/3决策顺序/3296 usage与原证据一致，无pageerror/溢出、Quest未增。[日志](../.cache/agent007-final-review/browser.txt)、[证据](../.cache/agent007-final-review/browser.json)。纯读回，不重放模型请求，截图为本轮实际页面。 |

本轮应用/SDK/图测试未失败；两个本地报告脚本命令最初因PowerShell引号转义语法失败，改为明确文件/patch后完成，不影响冻结或真实调用，未因此补请求。本轮未重跑旧浏览器smoke/J/K全流程（无产品流程变化，本轮最新Live读回已覆盖，旧自动化本轮pytest全量覆盖）；旧浏览器记录属于2026-11-29。未执行PG/容器、新CI、更多场景/重复模型采样、人工体验；未commit/push/Cloud/发布。

为什么用户需要：实习展示需要真实工具循环最终交付，而不只是Mock或工具日志。Agent解决什么：本次实证覆盖自主工具名/参数、只读库、观察关联、受控终态与预算。学到什么：阶段/终态策略在这一次按预期工作，但兴趣引用不能验证模型添加的科学关键词，协议成功、建议交付与人工体验必须分开。当前无新增P0，剩余P1 UX-003、INFRA-001/002、EVAL-001及AGENT-007人工验收，M3不整体done。完成后停止等待用户体验与提交授权。

最终核对：201份历史与本批36份原始安全证据/冻结/账本文件逐字节不变；21文件当前源码/快照/runtime/源库再次verify通过，正式attempt3、closed存在、没有第4次。本轮237项本地链接0断链、git diff --check通过、公开JSON无禁止SDK字段/密钥模式0命中。HEAD仍5978d72，17个tracked修改、45个新增文件、暂存区空，.env/依赖相关无diff；[完整Git与保护清单](../.cache/agent007-final-review/delivery-check.json)。本机viewer保留最新成功Live审计供体验，新增操作仍Mock；到此停止等待最终人工体验及提交授权。

<a id="internship-release-20261130"></a>
## 2026-11-30 · 实习展示版正式交付审阅与本地回归

来源用户本轮明确反馈：已完成人工体验，授权展示版正常commit、push origin/main及Actions/独立PostgreSQL核实。本轮Qwen额度0，未调用模型、未改.env/个人库/依赖、无公网部署/Java/产品功能扩展。读取AGENTS/COMMIT_REVIEW/路线/Backlog/IDEA-017和最近实证，AGENT-007当前仅待正式提交/CI收尾，其他未完成含deferred优先级/依赖不变；M3不整体done。

开始实查17个tracked修改、45个untracked文件，共62文件；分组审阅L/M诊断与无材料知识Mock兼容、自主Agent/终态/受控运行器、公开证据/演示脚本/截图和共享文档。单一主提交使main入口、ModelAdapter诊断模块、测试/固定案例和文档证据依赖一起落地；CI通过后另补小型交付证据文档提交。所有必要未跟踪文件将显式纳入，排除.env/Key/专属Host/数据库/.cache/.tools/私人数据及原始SDK对象。

发现CI要求的ruff format未在此前局部回归中覆盖：8个新增Python文件格式检查失败，执行现有formatter后8文件整理、其余49文件不变；autonomous.py/run_autonomous_live.py/tool_diagnostics.py与实验冻结版本AST相同，后续完整回归通过，未改变Prompt/Schema/控制策略/参数。实验快照与账本不改，不重新冻结或重采；当前工作源码格式变化与调用前快照区分。其余内容为验收/招聘交付说明更新，无新增功能。

| 实际命令/检查 | 本轮结果 |
| --- | --- |
| `.venv/Scripts/pytest.exe -q -rs --basetemp=.cache/release-20261130/pytest-tmp` | **570 passed / 1 skipped / 1 warning，67.37s**，全量含旧Collect/Explore、J/K、审批、L/M与Agent安全；本机PG无独立连接skip，warning为既有故意非法model_copy。[日志](../.cache/release-20261130/pytest.txt)。 |
| `.venv/Scripts/ruff.exe check backend evals`、`ruff format --check backend evals` | 通过，57文件格式符合；初始8文件格式失败不隐去，未删除测试获得绿。[lint](../.cache/release-20261130/ruff.txt)、[格式](../.cache/release-20261130/format.txt)。 |
| Node22 frontend format/lint/typecheck/test/build | 全通过；**96 tests/4 files**，build1581模块。[format](../.cache/release-20261130/frontend-format.txt)、[lint](../.cache/release-20261130/frontend-lint.txt)、[type](../.cache/release-20261130/frontend-typecheck.txt)、[tests](../.cache/release-20261130/frontend-test.txt)、[build](../.cache/release-20261130/frontend-build.txt)。 |
| 原始62文件敏感字段与历史检查 | 201历史+36本批冻结/账本/安全原始输出共237文件逐字节不变；公开JSON无Key/headers/reasoning字段，专属Host仅SHA-256，文档example与测试public-alpha为明确占位。初始Host扫描对文档example误报，经确认后仅增加该具体占位白名单，不放行真实Host。[清单](../.cache/release-20261130/review.json)。 |
| Git远程核对 | main，origin为既有YOLIIIIII/wonder-orbit；fetch后0 ahead/0 behind。初次fetch因失效127.0.0.1:7897代理失败，使用仅当前git命令的空代理覆盖恢复；未改全局/用户代理配置。 |

既有真实实证：final-v1仅海洋A3请求/2只读/3296Token/零重试，search→details→终态成功，无第四请求、Quest或源库修改；用户已人工体验。旧A3请求3328Token无最终、B未执行、L协议失败等原报告不改。单场景不代表长期稳定或科学事实核实。Mock、保存Live足迹与实时调用的区别/准确启动/三分钟讲解/简历表述见[交付说明](INTERNSHIP_RELEASE.md)，共享导航同步，无checkpointer恢复/RAG/多用户权限/公网部署宣称。

本轮不再重跑浏览器全流程（无产品交互变更），保留11-30真实足迹1440/390读回与11-29旧流程隔离浏览器历史；不是本轮重跑。PG/容器本机未执行，独立PG交由本次新Actions实际核验，不能提前称通过。历史VERIFICATION中的.cache链接是本机保留证据，不发布缓存；招聘方使用可移植docs/evidence公开JSON、真实截图和CI URL。后续提交SHA/CI结果单独追加真实记录，不用配置存在代替通过。

用户需要：招聘方可运行、可解释并核实交付。Agent系统解决：把真实工具闭环、只读与审批边界、预算及失败历史一并交付。学到：本地通过不等于CI/干净克隆通过，格式、可移植证据和真实PG步骤也须验收。无新模型能力改进或准确率/性能统计。

### 正式提交、推送与CI交付证据（2026-11-30）

- 主实现提交：[014ec9fc8bedb405d64b5cdb273f52163f776bca](https://github.com/YOLIIIIII/wonder-orbit/commit/014ec9fc8bedb405d64b5cdb273f52163f776bca)，63文件，63文件显式暂存清单与staged diff逐组审阅，727条本地文档路径存在；新增招聘快读与全部必要未跟踪模块/测试/公开证据/截图一并纳入，无.env/Key/专属Host/数据库/.cache/私人数据。
- 正常push origin/main成功（5978d72→014ec9f），无force。推送前若干连接重置/超时，GitHub官方meta确认地址范围后，仅对当前命令指定可达GitHub入口20.205.243.166，保留schannel TLS证书/主机校验，不改hosts/代理全局配置，未使用第三方转发；本地openssl后端不可用的一次尝试已放弃。远端与本地主提交一致，工作区当时clean。
- [本次Actions46401403139](https://github.com/YOLIIIIII/wonder-orbit/actions/runs/46401403139) **completed/success**，backend job141788516534与frontend job141788515920均success。使用公开Actions API及GitHub连接器读取日志核实，不以CI配置存在代替结果。
- 后端日志：迁移upgrade head/alembic check、Ruff检查与格式通过；普通pytest **570 passed / 1 skipped / 1 warning，9.39s**；随后独立步骤`uv run pytest backend/tests/test_postgres.py --override-ini addopts=`在TEST_POSTGRES_URL明确设置下 **1 passed，0.11s**。这是真实PG16容器中独立临时schema的JSON与外键验证，不覆盖完整应用容器、PG回滚或并发。
- 前端日志：format/lint/typecheck/test/build通过，**96 passed / 4 files**；build1.92s，未把单次时长作为性能提升。日志另有Node依赖url.parse弃用提醒，未修改依赖或夸大为安全验证完成。
- 用户本轮明确已完成人工体验，结合上述实现/既有真实海洋A/本地全量/CI/交付，Backlog中AGENT-007当前展示范围done；旧A无最终、B未执行、L失败、科学关键词未核实/单场景限制仍完整。其他任务状态不变，剩余P1 UX-003、INFRA-001/002、EVAL-001；M3不整体完成。
- 当前仅追加本段和状态/交付链接的文档提交，不重跑应用或模型以“补绿色”；文档链接/范围与保护重新检查后正常push，最终头提交的新Actions结果在本轮最终报告另列，避免自引用提交SHA循环。

本轮价值：招聘方得到可运行、可解释、可核验CI的Agent项目。Agent能力没有在此交付轮扩展；学习是把模型实证、规则、人工体验、干净CI/独立PG与真实发布边界分开验收。至此停止新增开发，等待用户后续明确任务。

<a id="infra-001-20261130"></a>
## 2026-11-30 · INFRA-001 本机环境核查：隔离 PostgreSQL 缺失

本轮起点及最终 HEAD：`a293c654feb9d8df7c8a2e8051d4a3b5a044c37c`，起点工作区干净。用户要求恢复原产品路线，仅补 INFRA-001 正式数据库可靠性证据，真实 Qwen 授权0；无commit/push/部署、无完整Compose/并发/RAG/多智能体扩展。读取 AGENTS、ROADMAP、Backlog、IDEA-004、最新CI实证，以及 models.py/db.py、0001迁移、迁移env、conftest和test_postgres.py。未读取.env内容或个人数据库。

### 实际环境与命令

执行目录 `D:\Projects\wonder-orbit`，Windows PowerShell；使用已有 `.venv/Scripts/python.exe`，未安装依赖。**实际 PostgreSQL 服务端版本：未知/未取得**（无可安全使用的隔离服务端）；历史CI的PG16不是本轮版本实测。

| 实际命令/检查 | 本轮结果 |
| --- | --- |
| `git status --short`、`git rev-parse HEAD` | 开始无修改，HEAD符合用户正式交付基线。 |
| `Get-Command docker,psql,pg_ctl,initdb,python -ErrorAction SilentlyContinue`；另查 `podman,uv,wsl` | 首组只有系统python；另组只有wsl.exe。Python `shutil.which` 再核对docker/podman/psql/pg_ctl/initdb均null。 |
| `Get-Service` 按postgres/docker筛选；`Get-Process -Name postgres,docker,'Docker Desktop',podman -ErrorAction SilentlyContinue` | 无匹配服务或运行进程。没有探测端口或连接数据库。 |
| 常见目录/可执行文件 `Test-Path`、`.tools`目录检查 | Program Files/PostgreSQL、Program Files (x86)/PostgreSQL、LocalAppData/Programs/PostgreSQL、D:/Soft/PostgreSQL、D:/PostgreSQL及Docker标准docker.exe未发现；项目.tools只有bootstrap/node/python，无PG运行时。此为指定路径检查，不宣称扫描整机所有磁盘。 |
| `wsl --list --quiet` | exit 1，解码后明确报告“未安装适用于 Linux 的 Windows 子系统”。未执行其建议的安装命令。 |
| `.venv/Scripts/python.exe -m pytest backend/tests/test_postgres.py -q -rs --basetemp=.cache/infra001-20261130/pytest-tmp` | **1 skipped，0.05s，exit 0**，因无显式TEST_POSTGRES_URL。通过子进程环境副本移除TEST_POSTGRES_URL，防止继承未知连接；conftest禁用.env、设置隔离SQLite和Mock。skip不是PG通过，未运行数据库断言。 |

本地原始结果：[环境JSON](../.cache/infra001-20261130/environment.json)、[pytest日志](../.cache/infra001-20261130/postgres-pytest.txt)。缓存不是可移植交付物，本节保留主要结果；pytest日志的中文skip原因受子进程编码影响，源代码skipif和上述原因一致。没有尝试PG连接，PG库/schema创建/写入/回滚/删除均0，真实Qwen请求0。

### 验收缺口与后续解除方法（均未执行）

| 正式验收项 | 本轮结果与原因 |
| --- | --- |
| 空库 `alembic upgrade head` | not_run：无专用临时PG库。 |
| `alembic check` | not_run：同上，未用默认.env/SQLite冒充PG。 |
| `alembic downgrade base` → 再次 `alembic upgrade head` | not_run：同上，未对任何已有数据库执行回滚。 |
| JSON往返、关联外键限制、临时schema/数据清理 | not_run：测试入口skip，未取得数据库实证。 |

源码审阅：0001建立6张业务表，降级按依赖逆序删除；ORM声明JSON及Quest→关联/Reflection的CASCADE、Star的RESTRICT。现有PG测试在随机schema内用ORM建表，写Star/Quest/关联后读tags，并验证删除被引用Star失败，finally中DROP SCHEMA CASCADE。该测试不经过Alembic，清理也没有后置查询断言，不能单独证明迁移回滚或完整清理验收；源码存在不等于本轮通过。目前没有实际运行暴露的缺陷，不推测性修改迁移或业务代码。

解除方法：由用户准备一个专用、可销毁的本地PG实例（建议与既有CI相同主版本16），或在另行提供容器运行时后只启动独立测试PG容器，不启动完整Compose。本轮不自行安装Docker/WSL/PostgreSQL。实例只绑定本机、使用独立端口/测试角色/随机测试库名，不复用个人数据目录或个人数据库。重新执行时先核对host/port/current_database/current_user/version、库为空及本轮创建归属；只将该库的连接注入测试进程的DATABASE_URL/TEST_POSTGRES_URL，明确禁止.env回退和真实模型。再依次执行upgrade head、check、现有集成测试及清理后置查询、downgrade base并确认业务表消失、再次upgrade head/check与集成回归；最后仅删除本轮创建的库/实例并核对清理。以上是后续方案，不是本轮已运行命令或结果。

### 文档交付、边界与复盘

本轮仅更新IDEA_LOG用户来源、Backlog依赖/实证、ROADMAP恢复顺序和本节，不修改业务、测试、迁移、依赖或启动链路；无需更新PROJECT_GUIDE，也无新增已交付功能需要写入CHANGELOG。展示交付、公开证据及全部历史模型实验保持。应用全量pytest、前端lint/typecheck/test/build、浏览器、远程CI均未重跑：只有文档变化和环境核查，旧CI/测试不是本轮成绩。文档链接、差异范围与历史字节保护检查另附于下。

为什么用户需要：避免把部分CI绿灯当作档案可迁移/可回滚保证，并保护个人数据。AI Agent系统解决什么：明确正式记录、来源关系和审计存储的数据库验收边界；本轮只获得环境阻断证据，没有提升模型能力。学到什么：ORM临时schema测试、Alembic迁移循环和清理后置断言是独立证据；缺服务端必须保留未知，skip不算通过。

当前仍M3穿插M2，展示版已正式交付但产品整体未完成。INFRA-001保留planned，未满足验收；无新增已证实P0，未完成P1仍UX-003、INFRA-001/002、EVAL-001。下一项仅推荐提供专用隔离PG后继续INFRA-001，不自动开始其他工作。本轮完成文档核验后停止。

本轮收尾核验：`git diff --check`通过；四份变更文档的424个本地路径均存在，INFRA-001仍为planned且实证链接对应本节；`git diff --exit-code -- backend frontend evals scripts docs/evidence docs/assets`返回0，既有源码、实验及已跟踪公开证据无差异。最终工作区仅上述4份文档修改，暂存区空，HEAD仍为用户基线，无commit/push。历史缓存未重放或改写；本轮新增本地缓存仅.cache/infra001-20261130。


<a id="live-product-20261201"></a>
## 2026-12-01 · AGENT-008 本地 Live 产品化

基线 HEAD `a293c654feb9d8df7c8a2e8051d4a3b5a044c37c`。开始工作区已有 ROADMAP、IDEA_LOG、PRODUCT_BACKLOG、VERIFICATION 四份文档修改，保留并增量维护；无commit/push/公网部署。Windows PowerShell，项目内 Python 3.12 `.venv` 和 Node22；真实Qwen请求0，未修改.env、未连接个人数据库、未执行历史模型实验或付费搜索。正式评测冻结/账本不改。普通网页日常Live无需实验冻结。

### 后端与预算检查

- `python -m pytest backend/tests -q` 全量已运行（最终结果见下方收尾）；新增 `test_live_product.py` 的6例通过：Fake ChatOpenAI/PhaseDecisionClient→真实HTTP API→StateGraph→数据库工具，browse与search两路径、详情回流、末轮终态、usage累计、实际mode/model、同键读回、并发同键/异键、3个可执行Run与9请求原子上限、超时消耗/不泄漏错误、缺配置/错误数据库/启动拒绝。旧Collect/Explore、J/K、审批及历史证据相关测试包含在全量范围中。
- 请求预扣发生在BudgetClient进入SDK前，异常/未知不退；单Run三次、最终阶段只提供终态工具、零SDK重试、单步单工具及来源/约束复用。API串行锁控制本地演示并发，数据库唯一键仍保护重复提交。超额提交可记录failed拒绝记录，但不执行模型；可执行Live Run最多3个。进程内计数只在该服务进程有效，重启重置；不是持久费用平台。
- `python -m ruff check .` 通过；`python -m ruff format --check .` 最终90文件通过。首轮格式检查发现本轮触及的两个历史脚本未格式化，已仅格式化 seed_demo/prepare_live_demo 后通过。
- 初轮Fake HTTP两例因测试Star缺时间估算被真实门控排除而failed；补充合成测试字段后通过，未放宽生产约束。首次API Token类型检查失败已修正为明确可空usage DTO。模型超时包括SDK APITimeoutError，失败事件仅记录公开状态/耗时，不存密钥或隐藏推理。

### 前端检查

项目Node22环境下在frontend执行 `npm run lint`、`npm run typecheck`、`npm test`、`npm run build`、`npm run format:check` 全通过，97 tests / 4 files，build1581模块。首次测试95通过/1失败，旧断言假定全首页无输入框，已限定原建议区域，不删除测试或降低审批断言。保留npm配置弃用提示，未变依赖。UI等待只表示真实请求等待，无流式事件/思考动画宣称。

### 隔离浏览器检查

数据库明确设为 `sqlite:///./.cache/live-product-e2e/browser.db`，首次检查不存在再Alembic upgrade；API始终Mock、空Key、tracing关闭。仅绑定127.0.0.1:8000/5173，运行完停止本轮进程。所有浏览器操作用此库，非个人库。首次Playwright未指定浏览器路径启动失败，使用已有 `.cache/browsers` 后通过，无下载依赖。

- `node e2e/smoke.mjs` passed：Collect草稿批准/放下、档案/搜索/关联、Explore批准/修改、反馈/偏好/足迹、方向/材料、双尺寸只读编辑/失败恢复/无重复写。真实后端故障注入/重试浏览器子项因未启用fixture明确skip，后端与组件重试测试通过，不转写成浏览器通过。
- `node e2e/live-product.mjs` passed：核对隔离库和Mock health、自然语言/点击例子、等待禁用/同一表单重复提交只发一次HTTP、首页直接显示服务端结果、查看本次足迹/真实工具结果、拒绝正式写入/Quest不变、1440/390无横向溢出和pageerror。前移主探索区后重跑该项。截图为真实本机Mock运行，不是假装实时Qwen： [桌面](assets/live-product-home-1440.png)、[移动](assets/live-product-home-390.png)、[桌面足迹](assets/live-product-trace-1440.png)、[移动足迹](assets/live-product-trace-390.png)。已实际查看两种尺寸首页及移动足迹截图。
- `node e2e/continuation-preview.mjs` passed：J双尺寸直接/编辑/取消/明确提交/答案/不足/历史，父Run/Quest/偏好保持。
- `node e2e/replenishment-preview.mjs` passed：K双尺寸有/无材料、键盘/修改/取消/无效请求/新根Run/新来源/约束/历史保护。

### 启动脚本与模式检查

PowerShell Parser核对 `scripts/demo.ps1` 语法通过。实际执行 `powershell -NoProfile -File scripts/demo.ps1 -Live`，仅该子进程注入公开假Key/fake-offline-qwen/https://example.invalid/v1/bailian（非用户真实配置），成功完成随机 `.cache/live-demo/session-<ID>.db` 迁移、合成seed与uvicorn单worker启动；只GET health/stars，确认autonomous_mode=live、mock_mode=true、7颗合成Star、请求数0后停止，**从未POST自主探索到此服务**。因此验证了精确启动路径，不代表实际百炼可达/模型质量。开发中发现seed原先忽略.env会丢失Live配置，改为读取Settings但在连接前严格校验演示库；该完整启动成功覆盖了修复。

默认开关false；Live要求显式百炼provider/name/base/key，HTTPS有效URL且无凭据/查询/fragment、独立live-demo session SQLite、全局mock保持true；缺失启动失败，不回退。Live只授权autonomous，旧Workflow继续Mock；历史viewer health/导入来源标记区分历史证据，历史JSON未改。超时/模型/执行异常Run落failed，保留公开事件与结果；未新增恢复能力。

### 未验证、交付与复盘

真实Qwen网络/计费/用户自然语言质量/用户Live体验本轮未验证（授权0），实际配置缺失时不会冒充Live。PG单例skip是缺TEST_POSTGRES_URL；INFRA-001/002完整验收仍暂缓，本轮不运行PG/Compose/远程CI/跨重启持久预算/公网安全验收。旧测试和既有单场景真实证据不作为本轮真实模型成绩。

为什么用户需要：能够在现场网页提交新目标并直接读结果，不再仅看历史演示。Agent系统解决：把已有自主决策/观察循环接到日常入口，同时以程序约束权限、调用次数与可追溯终态；首页前移、示例和等待是UI/UX价值，不夸大为模型提升。学到：配置必须贯通启动/迁移/seed/API，SDK失败也消耗额度；Fake证明执行契约与安全边界，不能证明真实知识质量。下一轮仅建议PROJECT_GUIDE中的受控web_search/read_source方案，本轮未实现联网工具。

当前仍M3穿插M2，近期重点转为Live产品体验；AGENT-008离线实现交付，用户主动Live验收待进行，因此Backlog保持in_progress。无新增已证实P0；剩余P1 UX-003、INFRA-001/002、EVAL-001及AGENT-008验收，不宣称整体完成。


收尾实测：最后一次全量 `python -m pytest backend/tests -q` 为 **576 passed / 1 skipped / 1 warning，36.84s**；skip为未配置PG，warning为既有Pydantic非法偏移测试的序列化提示。Ruff检查/格式最终通过（90文件）；前端97 tests及lint/typecheck/build/format全部通过。`git diff --check`通过，七份变更文档641个本地路径均存在。`git diff --exit-code -- .env docs/evidence evals`无差异；历史实验/公开证据保持，未重放。暂存区空，HEAD仍为用户基线；当前16份已跟踪文件修改、7个新文件（含4张截图），包含起点已有四份文档修改。只保留项目内实现/文档/合成缓存，所有本轮临时服务已停止，交给用户主动启动Live体验。

收尾补充：明确显示Live会话“额度已用完，已停止真实模型调用”，新增组件测试验证实时模式标记、额度提示、提交禁用、其他生成Mock及零自动POST；前端全项重新运行通过，最终97 tests。此后仅文档更新，未再次运行模型或浏览器；Mock截图不受此Live限定提示变更影响。


<a id="agent009-20261201"></a>
## 2026-12-01 · AGENT-009 统一Live与真实Agentic RAG

起点HEAD `a293c654feb9d8df7c8a2e8051d4a3b5a044c37c`；已有16个已跟踪修改/7个新增均保留，无reset/丢弃、commit/push/云连接/公网部署。初始路径/哈希存本机 `.cache/agent009/starting-work.json`。本批授权Qwen最多60请求、单自主Run最多5、零重试；用户续授权Tavily最多20 Search/Extract请求、40Credits、免费Researcher/Pay as you go关闭（用户提供信息，本轮未改套餐）。所有联调仅新建公开合成SQLite；未访问个人库、未修改或输出.env凭据、未重跑历史真实窗口。

### 真实Qwen与Tavily计量

| 项目 | 本批实际 |
| --- | --- |
| Qwen（qwen3.8-flash） | **56/60请求**，204743 input +15878 output = **220621 Token**；余4请求，未知usage为0。失败/未知按调用前预扣不退，本批技术失败均计入56。 |
| Tavily | **10/20次Basic Search，0次Extract；实际10/40 Credits**，余10请求/30Credits。Search已返回正文，read_source读取缓存不重复扣供应商请求；没有购买/开通付费套餐。 |
| 持久保护 | 两个独立控制缓存存于.cache/live-development-20261201；SQLite事务预扣跨进程并发保护，重启不恢复。实际多次重启后Qwen11、24等既有计数保持，最终56。兼容Development开关关闭也不能绕过本批产品Live持久上限。 |
| 产品进程额度 | LIVE_SESSION_RUNS/LIVE_SESSION_REQUESTS可配置；默认20/60，仅当前服务进程有效。与上述固定持久批次上限同时适用；用户不能靠重启补用本批授权。 |

[公开21条生成Run摘要、额度与完整真实Run](evidence/agent009-live-product.json)的请求数相加为56，另附429拒绝记录和确定性审批/反馈/偏好记录。未知请求不恢复；本批停止在56，不要求耗完。Token/Credits均来自SDK/供应商usage，未查询或虚构货币费用。额度剩4时，新自主Run按当前进程/批次剩余额度（上限5）提前进入最后收束；后续须由用户主动使用，开发不再调用。

### 真实功能验收

全部从本地现有配置加载Key，仅报告provider/model/Key是否存在；SDK零重试。首次用精确 `powershell -NoProfile -File scripts/demo.ps1 -Live -Development -Search` 完成合成库迁移/seed/本机单worker启动。其后修复时以该**同一合成库**显式环境重启uvicorn，不变更.env，不创建实验冻结或借历史账本。当前Development为兼容别名，普通-Live也强制本批持久保护。

| 路径 | 实际结果及边界 |
| --- | --- |
| Collect | 真实模型生成海洋兴趣草稿，awaiting_decision、Live、真实usage；隔离确认API模拟用户明确批准，已保存Star。测试角色将时间10分钟/成本0/低精力作为公开场景编辑值，不冒称模型推断或用户真人体验。 |
| 自主兴趣 | 真实search_stars→get_star_details→web_search→read_source→最终结果，5请求；另一条依据确认后的自然偏好，search→detail→detail→finish，4请求。执行路径由模型选择，未脚本固定工具顺序。 |
| Explore用户材料 | 真实知识卡片生成成功；原材料标为用户提供/未经核实；没有独立价值/未通过约束的候选不自动保存。 |
| J/K | 真实材料J接续、K新根材料探索均成功；公开原材料保留，不把旧AI解释当材料。隔离浏览器覆盖取消、替换、约束、原Run/Quest/偏好不变。 |
| 微型体验 | 首次因额外learning_card被无材料门控拦截；收窄动作Schema后真实生成2条有效候选，约束检查全通过；明确审批API创建Quest，未自动写入。 |
| 反馈与偏好 | 确定性反馈→候选偏好→明确确认自然类别；后续真实自主Run可核对explicit_preferences.categories=[自然]。反馈无新增模型请求、模式rules，不宣称模型自行学习/长期记忆。开发脚本最初错用note/difficulty被422拒绝，按真实契约改用user_feedback后成功。 |
| 无材料Explore联网 | 初次冗余quote+片段字段被门控拒绝；采用服务端片段为权威引文后真实 `/api/agent/runs` knowledge无材料入口成功，web_search→read_source→read_source→finish，共4请求。原AgentRequest/时间/预算/精力保留，不静默截断用户输入。 |
| RAG接续 | 已有真实外部来源的一次明确接续成功，读取继承的真实source_id并返回引用知识；继承来源是实际工具结果，不是前次AI解释。 |
| 额度耗尽 | 在单独进程设产品请求额度1，真实Collect一次201；第二次429/budget_exhausted，没有新增模型调用，持久批次只增加1。没有为耗尽而用满60。 |

### 完整真实网页Run与实际结果

Run **38527fc8-90ff-405a-bff4-4671157e3647**，自然问题“深海里为什么常见蓝绿色的生物发光？请查公开资料，读一个来源后用几句话解释，说明证据范围与未知。”

实际 **3次Qwen、11195 input/640 output=11835 Token**；模型选择web_search→read_source→finish_knowledge。知识卡片实际解释蓝绿光传播与海水吸收差异，以及发光反应的化学参与物，并说明颜色存在例外；实际最终文字、来源ID/URL/原文片段、事件/耗时与usage全部在上述JSON。来源为Kori Science科普网页节选，没有当作独立科研核实。本次未检索兴趣Star，所以star_ids为空、兴趣联系明确来自已确认类别，未伪造Star引用。

`node e2e/agentic-live.mjs` 显式E2E_LIVE_ALLOW=true且数据库路径匹配本批合成session；通过真实网页提交、等待、就地知识卡片、来源链接、足迹、1440/390无横向溢出/pageerror。截图真实生成时批次已用48/60，之后8请求用于Explore修复与额度验证，最终56；未改图伪造最终数值。

[桌面实拍](assets/agent009-live-home-1440.png) · [移动实拍](assets/agent009-live-home-390.png) · [桌面足迹](assets/agent009-live-trace-1440.png) · [移动足迹](assets/agent009-live-trace-390.png)。实际查看了两种尺寸首页截图。它们是本批实时Qwen+Tavily结果，不是Mock/历史窗口回放。

### 发现的问题与修复

- Live范围割裂：统一现有生成入口，不给CRUD/审批/反馈规则增加LLM；缺配置失败，不回退Mock。实际SDK usage、模式、终态与额度展示统一。
- 动作输出混入知识卡片：产品动作Schema移除无关字段，保留历史评测接口，真实复验得2条有效候选。
- 外部引用混用Star ID、漏/平铺引用、改写原文：ID域分开、已读来源门控、已知顶层引用位置归一化；read_source提供原文片段ID/真实偏移，后端根据选定片段生成实际引文。携带片段ID时冗余模型quote不采用；兼容纯quote仍严格逐字检查，未知来源/片段/URL额外字段仍拒绝。
- 知识卡片已有实际兴趣联系但省略重复direction：沿用模型实际interest_relevance，不编造新方向；有矛盾的不足/知识结果仍拒绝。
- Qwen auto会输出普通文本、没有工具调用：查官方文档确认required不能保证Qwen调用；使用命名决策封套，只强制提交格式，模型仍选择实际action/参数。同一原图/工具执行器，SDK消息ID关联保留，足迹标记SDK协议名和实际操作；末轮命名终态不变。
- 持久预算拒绝不计为新增SDK调用；ModelAdapter额度拒绝返回明确429，失败Run有终态。历史3次契约独立保留，正常Live初始化为5次/0已调用，不沿用旧3次展示。

上述失败都是真实记录，未用Mock替代；未通过的尝试仍列在公开case摘要中。修复中也曾出现SimpleNamespace兼容/动作返回类型/纯适配器导入业务DB的离线回归，已在实现中修正，未修改历史冻结文件来获得绿色结果。

### 后端检查

Windows PowerShell、项目Python3.12。实际命令 `python -m pytest backend/tests -q --tb=short`，测试进程移除宿主GIT_CONFIG_*临时环境；这是因为历史Fake runner清理敏感环境后会留下GIT_CONFIG_COUNT、导致git缺VALUE_0。没有改Git配置或历史runner。最后全量结果见收尾追加；此前全量已达到599 passed/1 skipped。conftest显式关闭全部Live/Search并禁用.env、清空测试Key；每个测试数据库/计数缓存独立，外部HTTP仅MockTransport。

新增test_agentic_product覆盖共享Live生成/动作契约、并发60次持久上限/跨实例、单Run5次/末轮收束、失败不退、兼容开关不能绕过持久门控、Tavily Basic/Extract Fake传输与20/40上限/异常停止、无Key/不可用、任意URL/未知来源拒绝、外部恶意指令不能扩写权限、片段精确定位/字段归一化、模型自主封套消息关联。旧Collect/Explore/J/K/审批/历史证据测试全部包含。`ruff check .`与`ruff format --check .`通过，94文件格式符合。

### 前端检查

项目Node22，实际执行 `npm run lint`、`npm run typecheck`、`npm test`、`npm run build`、`npm run format:check`，最终全部通过，**98 tests/4 files**、build1581模块。新增外部知识卡片/真实来源/节选说明与接续入口测试。首轮未用到联网状态变量的lint失败已接入真实提示；一次旧异步焦点断言失败改为等待真实焦点，不删除测试；一次格式失败经Prettier重排后通过。无依赖更改。

### 隔离Mock浏览器回归

新库 `sqlite:///./.cache/agent009/mock-browser.db` 首先确认不存在再Alembic upgrade，空Key/Mock/全部Live与Search关闭、127.0.0.1；前端也只监听本机。设置项目已有PLAYWRIGHT_BROWSERS_PATH=.cache/browsers，无安装下载。实际执行 `node e2e/smoke.mjs`、`node e2e/continuation-preview.mjs`、`node e2e/replenishment-preview.mjs` 全通过：收集/放下/批准/档案检索/关联/体验候选审批/编辑/反馈/偏好/足迹、J/K双尺寸及原数据保护。故障注入真实后端失败/重试浏览器子项未启用fixture而明确skip；对应后端/组件测试通过，不冒称该浏览器子项执行。所有本轮服务已停止。

### 未验证与复盘

本轮不验收个人数据库、PG/Compose、生产多用户、公网安全、语义检索/Embedding、长期质量基线或用户最终体验。源码/浏览器绿不代表所有自然语言总能生成成功；未知工具/不合法输出/来源不足继续明确停止，无Mock兜底。单Run有界检索不能保证覆盖资料，也未做科学事实交叉核验；本批曾发现机构来源原文也有需进一步核实的生物学表述，未当成已解决科学结论。查询隐私过滤是有限规则，不冒称通用隐私识别/Prompt Injection免疫；权限边界由允许列表和无任意HTTP/SQL/代码工具保证。

用户价值：现有页面能从收藏到知识/体验/接续真正调用模型，不强迫先粘贴材料。真正Agent能力增量：在同一图内自主选择兴趣检索或外部检索、消费真实工具观察、复用明确上下文并输出有实际来源的知识；首页/折叠/链接是UI/UX改进，不夸大成模型能力。学到：模型输出契约与供应商协议是产品主路径；用服务端来源/片段ID降低原文重抄错误，比放松门控可靠；RAG忠实引用仍不等于科学正确。程序预算、失败证据和生成质量必须分别验收。

当前仍M3穿插M2；INFRA-001/002暂缓，下一步是用户体验，后续另行选择语义检索/Embedding小切片，不自动开始或增加调用。


收尾补充：本批所有API中的真实ModelAdapter调用（包括旧Live开关）、自主客户端都纳入同一持久开发计量；历史独立评测入口保持原边界且未执行。新增全测试自动隔离计数缓存，避免Fake SDK污染真实开发账本。旧开关的API图/适配器回归单独验证通过后再做最终全量；真实计数仍56/60，没有为了此改动追加真实请求。最终后端/范围检查结果追加于下方。


最终预算收束补充：为避免剩余额度不足5时把最后一个可用请求仍用于读取，新Run取min(5,进程剩余,批次剩余)作为本次阶段上限；Fake HTTP验证批次只余2次时第一轮读取、第二轮强制终态，持久计数恰好60无第61次。收尾未追加真实请求。旧API兼容模式也禁用SDK自动重试，并计入同一批次，独立冻结历史实验契约不变。


最终收尾实测：最后一次全量后端 **601 passed / 1 skipped / 1 warning，77.76s**（原始日志 `.cache/agent009/backend-final.txt`）；skip为未配置TEST_POSTGRES_URL，warning为既有非法引用偏移测试的Pydantic序列化提示，不是PG通过。前端最终98 tests、lint/typecheck/build与format全部通过；Ruff检查/94文件格式通过。7份变更文档653个本地链接目标均存在；起点23个修改/新增路径全部保留，起点截图字节不变。公开记录无凭据/headers/隐藏推理字段，21条生成Run请求数之和56；只读核对持久账本仍为Qwen56、Tavily10/10Credits。新源码/验证/截图可审阅，暂存区空，最终HEAD仍a293c654feb9d8df7c8a2e8051d4a3b5a044c37c；20份已跟踪文件修改、17个新增文件，包含上一轮全部未提交成果。旧evals与既有公开真实证据无diff。所有本轮服务停止；无commit/push/部署，不继续消耗剩余额度。


<a id="quickfix-20261201"></a>
## 2026-12-01 · AGENT-008/009 产品体验快速修复

保留本轮起点全部未提交路径；起点SHA256快照 `.cache/quickfix/start.json`。没有commit/push、云连接、发布、依赖修改、业务表变更、个人库读取或.env改写。只访问明确的 `.cache/live-demo/session-*.db` 合成库及独立控制账本。旧AGENT-009公开证据保留。

根因：用户隔离库 `session-d16acb5fd59048f296771bb46c06bfa6.db` 的深海Run `ea90c505-c725-4946-a27f-2dd7ef8d1a46` request_limit=4/实际3次；宋代Run `64cf7dd5-2ce4-4349-96a2-eb08bde61e37` limit=1/实际1次、clarification_required；猫Run `3ed4ffc8-5fff-45d7-bcfb-dfb17ab71e6b` 零请求被拒。available_product_requests无条件min旧开发账本，product_invoke无条件扣旧账本，导致产品0/60仍被开发56/60限制。末次收束把资料不足当澄清。现在普通Live不读开发Qwen账本；显式Development独立持久批次，产品搜索按合成会话分开。知识起步不足3请求提前零调用；额度不足、搜索服务失败、资料不足、澄清分别标记；来源与审批门控未放宽。

首页只搬移原自主组件，由原灵感入口展开；欢迎区/星球/全部入口/统计/最近Star保留。设置与技术信息折叠，Star详情只预填自主目标再由用户提交。Prompt加入可靠来源选择、本土中文查询、正文编辑和实际已读引用范围；卡片自然分段、小标题、来源中文说明、按来源去重、原文折叠，不展示伪造兴趣联系。手机足迹Token长JSON的真实溢出已修复并复验。

### 真实联调与预算

[全部16个真实Run及实际元数据](evidence/quickfix-20261201.json)：请求数之和51，与持久账本一致。Qwen **51/60，244173 input +13020 output =257193 Token**，余9；每Run≤5，未知usage=0，SDK零重试。Tavily **10/10 Basic Search，0 Extract，实际10/20 Credits**；请求额度已满，开发搜索停止，没有买套餐。独立开发账本 `.cache/quickfix-20261201/`；业务库 `session-quickfix-20261201.db`。跨进程缓存原文复验也计入同一持久Qwen账本，不借重启增额度。

- 三个原问题均从真实网页提交。首条深海技术成功但选泛科普、冗余数字；新检索已选WHOI/期刊，但模型夹带未读论文引文被拒。宋代原文检索成功，输出漏局限字段被拒；猫出现第三次搜索、空方向、超过旧引用上限、缺source_id/空引文等失败。失败Run全部保留，未用Mock替代。
- 修复复验复用**本轮实际检索、已读的公开原文**，用同一AutonomousExplorer/Qwen/引文门控生成新Run，未重新搜索，开发脚本在 `.cache/quickfix/cached-live.py`，不建设新评测设施。Run state明确记录validation_source_run_id与real_qwen_cached_retrieved_sources_no_search。此步骤是开发直接调用同一生产图并保存Run，再用浏览器读取，**不是新的网页端完整搜索成功**。
- 宋代成功Run `51a344bd-6a12-4d5d-8118-ec7cfb2dc09b`：故宫真实节选，3请求；实际片段：“宋人喝茶的第一步是把茶饼弄成粉……先在盏里放茶末，注入少量沸水调成膏状，再连续添水，同时用工具反复搅打”。
- 深海成功Run `0566287b-53bd-4d25-a281-8675d8371baa`：WHOI真实节选，2请求；实际片段：“因为蓝绿色的光在海水中传得最远，能被同类看见”。正文仍有超出所选节选的演化/视觉解释，uncertainties明确未逐条核实；不宣称事实核查通过。
- 猫成功Run `adbf02d5-5936-4dbc-8bc0-71a89b5b5b26`：Wiley猫福利综述真实节选，2请求；实际片段：“猫钻进纸箱，最直接的原因是‘冷’和‘想躲’。”按保温、压力、观察位置分段；综述并不证明每只猫的单一动机，正文解释仍需用户质量判断。
- 已有Star由网页档案→音乐Star详情→从这颗星星探索→明确提交，最终真实search_stars→get_star_details→finish成功。先前因搜索额度已满而尝试多余搜索的失败保留；修正向模型传实际搜索可用性后复验成功。
- 无方向网页自主探索真实browse_stars→get_star_details→finish，3请求成功，没有发起额外搜索或保存业务记录。

### 后端检查

Windows项目Python3.12；`Get-ChildItem Env:GIT_CONFIG_* | Remove-Item`仅清理测试子进程的宿主临时Git变量，再执行 `.venv/Scripts/python.exe -m pytest backend/tests -q --tb=short`：**605 passed / 1 skipped / 1 warning**，75.28s，日志 `.cache/quickfix/backend-verified.txt`。skip缺TEST_POSTGRES_URL，warning为既有非法偏移Pydantic提示。`ruff check .`通过；最终格式检查另见收尾。测试隔离库和Fake用于程序契约，不能替代上述Live证据。新增/调整旧账本满而产品仍可用、幂等、仅余1/2请求零调用、搜索额度与服务失败区分、知识无相关Star等保护。早期失败检查保留在.cache，非最终通过结果。

### 前端检查

项目Node22.23.3，`npm run lint`、`npm run typecheck`、`npm test`、`npm run build`、`npm run format:check`；最后98 tests/4 files通过，最终日志 `.cache/quickfix/frontend-last.txt`。旧“不能联网”断言按真实模式改为当前Mock文案，额度测试先打开入口与技术折叠；来源链接默认可见、原文默认折叠。

### 真实浏览器检查

Playwright项目已有浏览器，无安装。独立前端5174→API8010，未停止用户原8000/5173服务。开发脚本 `.cache/quickfix/live-browser.mjs` 与 `inspect-results.mjs`：首页原入口/星球/统计/最近Star、明确提交、自由问题、Star预填路径、无方向路径、实际结果与来源、1440/390、无pageerror、无横向溢出检查通过。早期脚本Vite临时配置模块解析/标题定位/初始化等待问题导致超时，未计为模型失败；修正临时配置native loader和等待连接后继续。手机足迹长Token文本曾造成405/390溢出，追加定点换行CSS后重跑三个结果通过。三个知识成功结果是在足迹中读取本轮真实保存结果，没有回放Mock。

[首页桌面](assets/quickfix-home-connected-1440.png) · [首页手机](assets/quickfix-home-connected-390.png) · [宋代回答](assets/quickfix-song-answer-1440.png) · [猫回答](assets/quickfix-cat-answer-390.png) · [深海回答](assets/quickfix-deep-answer-1440.png)。实际查看截图，不改图。

### 边界与复盘

为什么用户需要：首页回到熟悉的入口，正常使用不会再被旧开发余额阻断，知识内容更便于阅读和核对。Agent解决：预算范围、阶段终态与真实来源上下文一致，模型看到实际搜索剩余额度和可引用范围；首页折叠与排版属于UI/UX，不是模型能力提升。学到：供应商接受工具调用不等于知识质量达标；可选表达字段不应强迫编造兴趣，真实来源片段门控必须继续拒绝未读来源/缺失来源。Prompt改善仍无法保证每次输出或事实正确。

未完成：三个知识题在最终代码下重新进行完整网页检索→生成的成功验收尚未全部取得；本轮搜索额度已到10，不能继续补跑。已提供真实缓存原文成功结果及失败记录，交用户体验，不把缓存复验冒充新检索。长期质量基线/用户语义验收/PG与Compose仍未完成，不宣称M3整体完成。


收尾：Ruff检查/94文件格式通过，git diff --check通过（仅既有LF/CRLF提示）；7份相关文档661个本地链接目标均存在。起点37个修改/新增路径全部保留，起点所有截图/公开证据SHA256不变，.env无diff。最终前端98 tests及lint/typecheck/build/format全部通过，CSS换行后真实浏览器三个结果重跑通过。

体验服务已切为全新普通产品会话 `.cache/live-demo/session-quickfix-experience-20261201.db`，无模型/搜索调用，health实测Qwen产品0/60、Tavily0/10（20Credits）、无development_batch字段；开发账本仍51/60与10/10。当前前端 http://127.0.0.1:5174 → API8010 保留运行供用户体验，用户原8000/5173服务未停止。临时准确复现当前实例：在项目根目录分别执行 `powershell -NoProfile -File .cache/quickfix/experience.ps1` 与 `.tools/node/node_modules/node/bin/node.exe frontend/node_modules/vite/bin/vite.js --config .cache/quickfix/vite.config.mjs --configLoader native`（重启前先停止本轮8010/5174服务）。日常标准启动仍为README两个窗口的 `powershell -NoProfile -File scripts/demo.ps1 -Live -Search` 和 `powershell -NoProfile -File scripts/demo.ps1 -Web`，对应8000/5173，需先关闭这些端口的旧服务。没有在新产品会话中以开发身份追加真实调用。


<a id="live-rag-release-20261201"></a>
## 2026-12-01 · Live + RAG 阶段性交付审阅

来源：用户本轮明确已完成人工体验，认可当前版本作为阶段性基线，授权正常commit及push origin/main。起点HEAD a293c654feb9d8df7c8a2e8051d4a3b5a044c37c，main；fetch后远程同HEAD。Qwen/Tavily新请求授权均0，实际均0；未执行任何历史真实运行器、Live浏览器分支或新模型实验。AGENT-008阶段性人工验收已记Backlog；不把此认可扩展为全部新联网场景、长期知识质量或产品最终完成。

### 全量审阅与提交范围

按a293c654逐项审阅全部修改/新增：后端Live启动校验、同一模型适配器与自主图、工具/来源/Pydantic契约、持久开发账本与产品进程额度分离、调用前扣次/并发/幂等/零重试、错误与足迹；前端首页最小整合、Star预填、知识与来源呈现、材料/J/K兼容；启动/seed/历史导入脚本、测试、README/导航与两份公开JSON及全部截图。审阅不新增业务功能或专项。

交付完整性修正：.env.example补充实际Live/Search/预算字段；httpx是已有锁定包，从dev提升为Tavily运行时直接依赖，pyproject与uv.lock一致，未升级任何包；两个浏览器入口按当前灵感展开定位，新增脚本输出改到.cache，避免覆盖历史公开截图。Live脚本仍需显式授权，默认分支拒绝执行。

安全检查：待提交文本无常见API Key/私钥/GitHub Token特征；与本机实际Key在内存中比对无匹配，未打印值。两份公开JSON解析并递归核对无有效凭据/headers/隐藏推理payload字段，内容为公开合成场景与实际公开来源，不包含个人数据库。Git忽略.env、.cache、数据库、依赖目录与日志；禁止路径未跟踪。起点全部路径保留，原截图/公开证据字节不变；evals全目录与既有两个开发持久账本SHA256不变，.env只读哈希不变。工作快照仅留本机.cache/release-20261201/start-manifest.json，不提交运行缓存或数据库。

### 本轮后端检查

项目Python3.12，先在本次测试进程移除宿主临时GIT_CONFIG_*变量，再执行 `.venv/Scripts/python.exe -m pytest backend/tests -q --tb=short`：**605 passed、1 skipped、1 warning，66.16s**。skip为缺TEST_POSTGRES_URL；warning是既有非法引用偏移Pydantic序列化提示，非本轮新失败。本轮SQLite测试及Fake SDK/HTTP均隔离，无真实凭据或模型调用。日志仅在.cache/release-20261201/pytest.txt。

`ruff check backend evals`及`ruff format --check backend evals`通过（63文件）。独立新库 `.cache/release-20261201/browser.db` 执行Alembic upgrade head及alembic check通过、无新升级操作；未碰个人库。uv离线同步/锁一致性通过：`uv lock --offline --default-index https://pypi.org/simple --cache-dir .cache/uv`、`uv sync --frozen --offline --cache-dir .cache/uv`与对应`lock --check`。首次误用默认缓存路径的offline lock因缓存缺包失败，随后使用本项目已有缓存成功；最终锁文件只移动根项目httpx依赖声明，版本/包哈希不变。

### 本轮前端检查

项目Node22.23.3：`npm run lint`、`npm run typecheck`、`npm test`（**98 tests/4 files**）、`npm run build`（1581模块）、`npm run format:check`均通过。`node --check e2e/agentic-live.mjs`通过；显式E2E_LIVE_ALLOW=false时执行该脚本在任何请求前拒绝，本轮没有执行真实分支。

### 本轮隔离Mock浏览器与静态检查

临时后端8012/前端5176、独立新SQLite，Mock=true、Live/Autonomous/Search=false、Key为空，监听本机。核对隔离DATABASE_URL和E2E_ALLOW_WRITE=true后执行 `node e2e/live-product.mjs`，E2E_BASE_URL=http://127.0.0.1:5176，PLAYWRIGHT_BROWSERS_PATH使用项目已有浏览器：1440/390首页展开、示例、明确提交、重复提交只一次POST、结果就地可见、真实Mock HTTP/图/工具、足迹、零正式Quest写入、无pageerror/横向溢出全部通过。截图仅写.cache/release-20261201/browser，旧公开图未重拍或改写。此检查只证明产品交互与程序契约，不算Live语义验收。

`git diff --check`通过（仅工作副本LF/CRLF提示）；7份相关文档665个本地链接目标存在（本段追加前计数）。源码/测试/配置示例/锁与导航匹配，主表未变，不需要新业务Alembic迁移。Git网络首轮被已失效本机代理阻断，单次命令使用 `git -c http.proxy= -c https.proxy= fetch origin main`成功，未修改全局/仓库网络配置。

### 远程CI（待推送后核验）

仓库现有MVP checks包含backend/frontend两个job；backend先迁移/检查、全量pytest，再独立设置TEST_POSTGRES_URL执行test_postgres.py。此处只描述现有配置，实际远程结果在推送后另行追加，不以配置存在冒称通过。

### 阶段边界与复盘

仍未完成：修复后全部新联网场景完整验收、长期知识质量、Embedding/语义检索、完整PG/Compose环境验收。独立PG CI即使通过，也不代表完整数据库运行环境或Compose验收。M3继续，现有P1 UX-003/INFRA-001/002/EVAL-001与其他未完成/deferred维持；本轮完成后停止，不开启新开发或实验。

为什么用户需要：把已认可的可运行本地版本转成可追溯、可拉取的开发基线，并提供准确的模式与启动说明。Agent系统价值：交付既有自主决策、受控检索/来源/预算/足迹链路，不新增模型能力。学到：技术成功、引用匹配、用户阶段认可和长期知识质量是不同证据；交付还需配置/依赖/验证脚本与公开证据完整，不能靠本机缓存或历史测试替代远程验收。


### 远程真实结果与阶段交付提交

正常分组提交并推送origin/main（无force）：

- d2f4fd55926879966b466eae4f1886d5855da34d：后端/工具/RAG/预算、启动器、配置示例及测试；httpx现有版本提升为运行时直接依赖。
- 78f1af212855ffa866b4413f60d268fe843aaa34：前端现有首页与知识呈现、类型、回归及浏览器验证入口。
- 8c3d46cdcd71070efd064d0e368c5aa2008592f2：阶段认可、当前README、导航/待办/真实公开证据与全部成功/失败截图。

[GitHub Actions 46671354036](https://github.com/YOLIIIIII/wonder-orbit/actions/runs/46671354036) 对head 8c3d46cdcd71070efd064d0e368c5aa2008592f2的push执行，backend/frontend均success。经GitHub连接器读取job步骤及日志，实际后端605 passed/1 skipped/1 warning（10.65s）；随后单独配置TEST_POSTGRES_URL执行 `uv run pytest backend/tests/test_postgres.py --override-ini addopts=`：**1 passed**，不是skip。PostgreSQL16服务、迁移、alembic check、Ruff均通过；frontend npm ci、format/lint/typecheck、98 tests与build均通过。连接器没有按push分支列运行入口，所以仅发现run ID使用GitHub只读REST API，job步骤/日志用连接器核实；没有调用Qwen/Tavily。

首推后git status --porcelain为空，HEAD与origin/main差异0/0；历史evals、开发账本与原证据哈希不变。.env、数据库、.cache与其他运行缓存未提交。仅停止本轮8012/5176临时Mock检查服务，用户既有服务未动。本追加只归档已完成CI结果，不修改业务代码；最终文档提交的远程检查以交付报告所列最新CI为准，不再为了自引用反复追加提交。


<a id="corefix-20261202"></a>
## 2026-12-02 · AGENT-010 核心链路纠偏与Token保护

基线HEAD c6fd710e657e1bb178b91c70949f70ccfcab7bcb，工作目录D:/Projects/wonder-orbit。本轮未commit/push、未连接Cloud/发布、未改.env、未连接个人数据库。当前仍M3穿插M2。新增请求额度只用独立corefix-20261202账本，旧实验、历史公开证据和额度未覆盖。结构实现交付不等于科学语义验收。

### 实现与验收边界

三方式/显式Star ID/归档和冲突拒绝/选星免主题、初始上下文与检索/最终兴趣引用/外部科学原文分离、一次接续继承与拒替换已实现。原工作流、材料、四方向、审批保持；无新表/依赖/业务模块/记忆平台。微型探索读取autonomous.question，旧questions仍兼容；补方向明确新Run，保留Star/约束，原Run不变。新旧知识、兴趣方向、澄清、资料不足、失败各有显示；原文继续折叠与归组。

记录纠正（2026-12-02）：用户此前已经提供完整 State JSON 及实际 question；原先称只提供关键字段、不含全文的记录错误。离线夹具保留next_action=clarify、stop_reason=clarification_required、safe_error=null及autonomous.question结构；测试问句是合成展示文字，不冒充原始模型原话。没有为显示Bug调用模型。

检查输入后缩短生产Prompt，去掉每轮重复编辑提醒；按任务/已有观察/来源/终态提供契约，灵感任务不提供科学生成工具，但保留模型自主选择Star与兴趣工具顺序。搜索摘要送模≤500字符；读取前3000字符切片，完整审计原文不裁写；合法AIMessage/ToolMessage仍成对。context_characters计入消息及阶段Schema，26000字符默认保护不是精确Token估计。开发账本实际SDK Token达到配置阈值后停止新请求，在途可能超过；请求调用前预扣，失败不退，SDK零重试。

### 本轮离线命令与结果

- Python项目.venv（3.12），PYTHONPATH=backend，隔离SQLite：`.venv/Scripts/python.exe -m pytest -q --disable-warnings`，最终 **614 passed / 1 skipped / 1 warning**（91.29s），完整输出.cache/corefix-20261202/pytest-complete.txt。PG用例因无TEST_POSTGRES_URL跳过，未执行完整PG/Compose验收。之前本轮612项记录为增加两条回归前的检查，不冒充最终数量。
- `.venv/Scripts/python.exe -m ruff check backend` 与 `ruff format --check backend` 通过，48文件格式一致。
- 前端项目Node22.23.3：先实际执行npm run lint/typecheck/test/build，初次新增澄清组件用例因Mock刷新未返回请求而失败（100 passed/1 failed），已修正GET夹具保留原提交，不修改生产逻辑绕过测试。最终使用相同脚本的直接Node入口运行eslint、`tsc --noEmit`、`vitest run`、`tsc -b`和`vite build`，全部通过；**101 tests / 5 files**，1581模块构建成功。输出.cache/corefix-20261202/{lint,typecheck,frontend,build}-delivery.txt。最终前端业务代码后无进一步修改。
- 新回归覆盖三方式、真实选星免主题/ID传递、无效/归档/方式冲突、选星零伪检索、读取档案不套用活动成本、接续继承与拒替换/父Run不变、50000Token停止；现有全部审批/引用/预算/幂等回归一并通过。
- 新建Live隔离库`.cache/live-demo/session-corefix-20261202.db`执行alembic upgrade head与公开合成seed成功；无业务结构变更，无新迁移。Mock新库`.cache/corefix-20261202/mock.db`迁移成功后由受控API填充公开合成Star；没有使用个人数据。
- Playwright项目已有浏览器，`.cache/corefix-20261202/browser.mjs`在1440/390两尺寸拦截全部Agent POST（0模型调用），三方式/澄清/让星屿选新Run/ID保留与自由模式清除ID通过，每尺寸4次合成POST、0 pageerror、无横向溢出。results-browser.mjs实际读取真实A2/B2历史Run、双尺寸知识/方向展示、另对5179 Mock实际HTTP选星生成通过，0额外真实模型调用。[桌面A](assets/corefix-A2-1440.png) / [手机A](assets/corefix-A2-390.png) / [桌面B](assets/corefix-B2-1440.png) / [手机B](assets/corefix-B2-390.png)。手机B已本机目视检查。

首轮本地启动缓存脚本名inspect.py遮蔽标准库，以及Vite缓存配置的react-refresh解析失败均只影响预览启动，无模型请求；改为不同脚本名及已构建产物Vite preview后上述浏览器检查通过。首次Mock seed因专用库路径守卫拒绝，未放宽守卫，改用独立已迁移库与受控API合成种子。旧用户服务未更改。

### 真实联调：全部尝试保留

模型全程qwen3.8-flash，不切换、不重试；完整事件、实际搜索参数、SDK usage、状态及来源保存在[公开JSON](evidence/corefix-20261202.json)。没有隐藏推理或Key。前后使用同一持久账本，服务切换不恢复授权。首轮Run上限5，修复后本地进程AGENT_MAX_REQUESTS=3以容纳剩余授权，产品默认上限仍5。

| 尝试 | 工具路径与结果 | Qwen | 实际Token |
| --- | --- | ---: | ---: |
| A | browse_stars → get_star_details → get_star_details → web_search →最终提交；未读来源被invalid_external_evidence拒绝，无知识交付 | 5 | 13117 |
| B | get_star_details后tool_error；误把原Star未知活动精力/成本当作读取限制 | 1 | 1925 |
| B2 | web_search → read_source → finish_knowledge；选中demo-ocean实际上下文/关联保留，引用3片段同一已读来源 | 3 | 8924 |
| A2 | browse_stars → finish_exploration；档案方向直接提交，0联网 | 2 | 3893 |
| 合计 | SDK未知usage=0，无正式Quest/Star自动写入 | **11** | **27859** |

Tavily合计2次Search请求、2实际Credits（授权≤3请求/6Credits），没有Extract请求。Qwen授权12次/每Run≤5/累计实际≥50000Token停新请求，余1次不足完成新的知识链，停止采样，未补额度、未要求用完。A2/B2为提前结束路径，本轮修复后末轮强制命名提交未实际触发；相关协议路径由离线测试覆盖。

A2实际方向为暗处观察后联系窗边云/陌生音乐；确实基于三颗现存Star，但“有价值”、科学类比与体验质量未经用户认可，不把生成成功写成用户满意。B2搜索词为“marine bioluminescence functions counter-illumination burglar alarm lure prey”，阅读Wikipedia Bioluminescence，返回自然段知识与引文归组；引用源ID/片段存在、已读和原文定位校验通过。内容审阅发现防盗警报/Atolla/化学细节等部分解释超过所选引文的直接支持，回答还含11个动物门等未经本次逐项核对的精确说法；不能把模型自己的uncertainties当作补足证据。**B2结构验收通过，科学依据充分性未通过完整验收**。正式AGENT-010保持in_progress，不能把实现和脚本成功写成全部修复或长期科学质量已完成。

用户报告历史28661Token/invalid_tool_call：检查了实际代码的协议诊断与已签入quickfix/agent009公开JSON，未定位到完全匹配的历史Run和protocol字段；历史根因未知，不把截断、Schema或无关搜索单独断言成已证实根因。当前搜索仍按相关性/可靠性选择，已移除强制site/语言倾向；真实B2选择Wikipedia，不能宣称已取得一手科学来源。

### 交付体验、状态与复盘

当前本机[真实结果足迹5178](http://127.0.0.1:5178)与[零调用Mock交互5179](http://127.0.0.1:5179)已浏览器验证；真实页进入Agent足迹查看最新两条completed。剩余额度不足新链，不为可点击而重置账本；Mock用于操作体验不代表Live知识质量。启动位置/数据流见[PROJECT_GUIDE](PROJECT_GUIDE.md#2026-12-02-核心探索链路agent-010)。本机进程退出后地址失效。

为什么用户需要：选中收藏应直接成为探索起点；真实澄清要看得到并能明确补充，不能让用户靠重复主题或猜失败原因继续。普通UI/UX价值是三方式入口与结果恢复，不能夸大为模型推理提升。

Agent系统解决什么：真实选星上下文、工具观察、最终兴趣引用、外部科学证据各自可追溯；任务/阶段契约收缩、来源门控和持久调用/Token保护减少无效工作并限制失败成本。真实A2零联网提前结束与B2直接搜索/读取提供有限执行证据。

学到什么：完整严格Schema和片段引用只能证明结构与定位，不能保证句子得到证据支持；知识写作与兴趣建议的语义质量仍需审阅。一次真实失败也能揭示“读取兴趣”和“执行活动”的约束层次不同。Token降低需记录SDK实际数，不能把不同场景/策略之间的差异伪装成受控提升率。

其余未完成P1仍UX-003、INFRA-001/002、EVAL-001，新增AGENT-010保留上述语义验收缺口，无新增已证实P0；其他未完成/deferred沿本日完整复评。下一项推荐先依据现有公开原文审核A2/B2及用户体验反馈，再决定后续依据充分性修复；不自动Embedding或新模型采样。

最终静态收尾：git diff --check通过（仅LF/CRLF提示）；上述7份变更文档677个本地链接目标存在，公开JSON可解析且包含4个实际Run；4份变更前端文件Prettier检查、backend Ruff/format再次通过。5178健康为Live、5179健康为Mock，均实际HTTP 200。源代码测试后只追加文档/公开结果，未再次运行模型。


## 2026-12-02 核心修复阶段提交前复核
用户认可AGENT-010当前实现为继续开发基线并授权分组commit/push；科学依据充分性仍未验收。本轮新跑pytest：614 passed/1 skipped(PG环境缺失)/1既有warning，47.06s；Ruff及64文件format通过。前端首次误用宿主旧Node导致lint/test/build失败；改用项目Node22后lint/typecheck、101 tests与build通过。未新增模型或Tavily请求。fetch确认origin/main仍为c6fd710。更正完整State JSON/question记录，不改历史模型输出。


<a id="closing-20261202"></a>
## 2026-12-02 · RETR-001 / AGENT-010 核心智能收尾（待最终验收）

### 阶段基线与范围

用户认可AGENT-010当前实现为继续开发阶段基线，授权正常分组commit/push。三组提交为2d4a60f（后端）、7f0a1da（前端）、0fe4af4（文档/公开证据），已正常push origin/main，无force。前两次直连重置/超时、默认代理127.0.0.1:7897不可用；最终单次命令指定schannel和github.com:443:140.82.112.3完成正常push，无持久网络配置修改。[Actions 46900809779](https://github.com/YOLIIIIII/wonder-orbit/actions/runs/46900809779)对应0fe4af4258ff128144720ddd7ee2d08b4ea56e0d，backend/frontend及独立TEST_POSTGRES_URL pytest步骤均success，迁移/schema/Ruff与前端各检查均success。连接器本次transport失败，实际通过只读GitHub REST jobs核实全部步骤，不把旧CI当本轮CI；未因CI成功宣称科学语义通过。之后新增增量未commit/push，等待最终验收。

### Embedding选择、部署与检索

评估E5-small（多语言384维）、BGE-small-zh（中文优先，512维）及FastEmbed支持列表；选择[intfloat/multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small)官方仓库已有INT8 ONNX，避免PyTorch/GPU与独立向量数据库。版本614241f622f53c4eeff9890bdc4f31cfecc418b3。ONNX118346824字节、tokenizer17082730字节，合计135429554字节；MIT，CPUExecutionProvider两线程，Windows Python3.12实际运行。原站直连被重置，显式hf-mirror固定revision下载，SHA256分别dd476dd0c2514e9b9be83aeb3853fac0763e0bdf4a71645407587d77c48a2d88、0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39，与官方仓库LFS记录相符。运行时再次校验，不自动下载；没有Embedding API、付费开通或Star上传。模型参考：[官方模型卡](https://huggingface.co/intfloat/multilingual-e5-small)、[FastEmbed模型列表](https://qdrant.github.io/fastembed/examples/Supported_Models/)。

命令：项目uv lock/sync --extra semantic --frozen，缓存仅项目.cache/uv；可选新增onnxruntime/tokenizers/numpy及其锁定传递依赖。运行时只读项目.cache/embedding。prepare_embedding.py提供显式可重复下载，verify_semantic.py只用内存合成SQLite。Star原文/描述/标题/标签/类别分块；query/passage前缀、attention-mask mean pooling、384维L2向量，按块最大相似度。首次查询初始化既有Star索引；按当前事务查询和内容哈希同步新增/编辑，删除/归档不参与，回滚后重新校验，Engine隔离/锁/成功后发布/重启重建，无新表与迁移。

混排为0.4关键词覆盖+0.6归一化余弦+0.15完整短语，小幅显式类别0.02、真实Quest反馈±0.015且反馈累计限±0.03；候选偏好完全不读取。纯向量候选最低0.78，并要求首两项差距≥0.015或最高≥0.86，距最高≤0.02。首轮固定0.80误拒英文且无关中文误召回，已据实际失败调整；这些是小样本启发式，不是概率校准，不能保证近似并列/单条档案/其他语言的召回。缺素材/缺包/错误向量等降级keyword并带fallback_reason，零结果product ToolMessage也带诊断；非product保留旧观察数组。

[公开对照JSON](evidence/retrieval-20261202.json)：四个公开合成Star、四个查询（属于开发烟雾集，不是独立统计测试集）。精确“生物发光”：关键词和混排均ocean第一；同义“漆黑水底的动物为什么能亮起来”：关键词空、混排ocean；英文“How do marine animals produce light?”：关键词空、混排ocean；无关房贷查询：两者空。实际耗时见JSON（首次编码含加载与索引耗时单列，后续warm查询另列），不虚构提升率或推广准确率。

### B2离线依据审阅与小范围修正

只读corefix-20261202公开JSON，未重跑任何历史模型/搜索请求，未修改其字节；未引用新网页来替旧输出补证据。

| B2关键表述 | 实际所选引文/已读正文 | 审阅与处理 |
| --- | --- | --- |
| 发光用于反照明、诱饵、交流 | p4直接支持用途概述 | 可保留用途层级，不能推导完整生理机制 |
| 调整背部发光消除下方剪影、反照明为被动隐身 | B2所选p4只列类别，无该机制细节 | 依据不足且部位/主动调节用语需核对，不能当合格机制解释 |
| 防盗警报、Atolla水母行为及同亲缘受益 | 未获所选引用支持；原模型uncertainties也承认Atolla仅搜索摘要 | 应删除这些具体断言，不能靠末尾不确定性弥补 |
| 荧光素氧化与激发态放光 | p2对核心反应有直接描述 | 可限于已读、实际选用片段所支持范围 |
| 钙/镁/ATP、11动物门与食物获取 | p3有文字但B2未选为引用；其中精确统计未独立核对 | 不是凭空捏造，但关键事实与所选引文脱节，不应顺手扩写 |
| 确定用途大全与具体原始综述归属 | 所选引文不支持完整列表/逐条归属 | 缩到一两个有支撑的有趣发现 |

生产Prompt现在要求先围绕已读片段选发现，关键事实贴自然来源/相应引用，不凭记忆补数字/机制/物种，不以通用uncertainties掩盖正文过断言；可靠性看机构/作者/方法与本题相关性，不固定网站或语言。ReadSource可选focus从最多5000字符原文选≤3000字符段落，仍保留原ID和精确偏移；搜索摘要必须实际extract才算正文，空正文失败。保留原来源门控、上下文字符/SDK Token预算；无第二模型核查。以上是证据与生成策略改进，不代表已证明模型事实忠实度提高。

### 新窗口真实联调（零重试，全部尝试保留）

[公开完整结果](evidence/closing-20261202.json)。只连接新建session-closing-20261202.db与本轮持久账本；公开合成demo-* Star，不访问个人库。模型qwen3.8-flash不切换；限Qwen12/Run5/实际累计50000Token停止新请求、Tavily3请求/6Credits。实际两Run后主动停止，不要求用完额度。

| 路径 | 实际工具与结果 | Qwen请求 | 实际input/output/total |
| --- | --- | ---: | --- |
| 混合检索兴趣探索 | browse_stars→search_stars（hybrid、本地E5标记与真实候选、ToolMessage回流）→finish_exploration，成功 | 3 | 6825 / 307 / 7132 |
| 新联网反照明知识 | web_search→read_source（focus选择相关原文）→SDK invalid_tool_calls/no_valid_tool_call，failed，无知识卡 | 3 | 9148 / 1285 / 10433 |

合计6次、15973 input / 1592 output / **17565 total Token**；Tavily1 Search、1 Credit，无Extract付费请求（Search已返回正文）。没有自动重试、补跑、切换模型或重放历史。新联网确实执行搜索/阅读，但没有最终知识结果，不能记科学依据充分性或新知识闭环已验收；诊断只证明SDK一个无效调用，没有保存原始无效响应/隐藏推理，不臆测具体JSON错误根因。所选来源仍为Wikipedia Counter-illumination，而非一手研究，来源可信度改善未获真实证明。Tavily按现有免费套餐Credits记录，Qwen账号实际货币账单不可由SDK usage获取；不虚构费用，Embedding无服务调用费。


### 本轮最终检查与可体验版本

- `.venv/Scripts/python.exe -m pytest backend/tests -q --tb=short`（SQLite隔离，Fake SDK/HTTP，无真实调用）：最终 **626 passed / 1 skipped / 1 warning，42.40s**，日志`.cache/closing-20261202/pytest-final.txt`。PG因无本机TEST_POSTGRES_URL跳过；warning为既有非法quote_end夹具的Pydantic序列化提示。此前621通过为增加用例前，不冒充最终版本。product搜索观察改为含diagnostics对象时，首次完整回归3失败/621通过，旧非product测试依赖数组；已按兼容契约恢复非product数组，相关73项与最终全量通过。最终只重命名一测试函数后，语义10项再次通过（1.92s）。真实E5集成本机实际执行，未skip；无素材/可选依赖的CI会明确skip，不能用普通Mock测试代替真实向量证据。
- 本轮前端用项目Node22.23.3直接执行与package scripts相同的eslint、tsc --noEmit、vitest run、tsc -b、vite build：全部通过，**101 tests / 5 files**，1581模块构建。新开发无前端源码改动，检查用于API兼容回归；不是引用阶段基线的旧测试。Ruff check/format backend、evals及两个新脚本均通过（67文件）。uv lock --check --offline（项目.cache/uv）通过，可选依赖锁一致；prepare_embedding.py --mirror在已安装模型上仅校验、0下载。
- 新独立`.cache/closing-20261202/schema.db`执行alembic upgrade head与alembic check成功，No new upgrade operations detected。业务表没有变更，因此没有新增Alembic迁移；未连接个人库。完整本机PG/Compose验收未执行，远程PG成功仅属于阶段提交CI。
- Playwright使用已有`.cache/browsers`，5180→8020实际GET读取合成Run，1440/390两尺寸混合探索足迹渲染，无pageerror/横向溢出，拦截所有POST且实际0POST。截图`.cache/closing-20261202/hybrid-{1440,390}.png`，报告browser.json。首次误设ms-playwright缓存路径找不到浏览器，未下载或产生请求；改为已有目录后通过。无需重做旧UI/协议验收。
- git diff --check通过（仅既有LF/CRLF提示），7份相关文档689个本地链接目标存在，3份相关公开JSON解析通过；新增公开文本与实际本机凭据内存比对无匹配。公开结果不含SDK messages/headers/api_key/reasoning字段；.env未改，corefix原证据无diff，历史evals未改。没有新commit/push/Cloud连接/公网部署。

当前实际体验：[本地5180](http://127.0.0.1:5180)，API8020，新合成库session-closing-20261202.db。首页或Agent足迹查看本轮混合成功/知识失败；当前Live健康200。已重启加载最终源码，持久账本仍6/12请求、17565/50000Token，Tavily1/3请求、1/6Credits，未重置开发授权。用户手动提交新的Live探索会继续消耗本窗口余额；只查看足迹不调用模型。服务关闭后用项目根目录`.venv/Scripts/python.exe .cache/closing-20261202/serve.py`和`.tools/node/node_modules/node/bin/node.exe frontend/node_modules/vite/bin/vite.js preview --config .cache/closing-20261202/preview.config.mjs --configLoader native`恢复相同会话，先关闭本轮8020/5180旧进程。可迁移的常规配置/模型安装说明在README；不把.cache脚本当生产入口。

### 验收边界与复盘

仍M3穿插M2；无新增已证实P0。RETR-001、AGENT-010本地增量交付但保持in_progress，等待最终用户体验与科学依据验收；其他P1 UX-003、INFRA-001/002、EVAL-001继续保留，不宣称整体完成。新联网最终知识失败，来源可靠性与生成忠实度提升未验证；下一项推荐先用户体验，再做无效调用的最小离线诊断，不自动补跑真实窗口。

为什么用户需要：用同义或英文表达也能重新找到收藏，同时让收藏变化立即体现在下一次检索，而不是依赖用户猜精确关键词。Agent系统解决什么：增加真实本地Embedding的目标检索能力与真实ToolMessage观察/降级诊断，保持明确选星为核心上下文和用户确认写入边界；来源选读/Prompt改进收紧依据，不是增加第二个事实核查Agent，也不是UI改善冒充智能提升。学到什么：E5高余弦不自动等于相关，小样本阈值需要局限说明；精确引用与关键结论支持是两种检查；本次相关原文已读仍可能在工具输出协议失败，检索、生成结构、事实忠实和用户价值必须分开验收。混合结果中的手电筒类比/体验价值也没有因路径成功得到科学或用户认可。

<a id="core-integration-20261203"></a>
## 2026-12-03 · 核心探索整合（AGENT-010 / AGENT-004 / RETR-001）

范围、所有真实场景/调用链/内容审阅/启动/截图与边界见[交付](CORE_EXPLORATION_DELIVERY.md)，公开原始结果见[JSON](evidence/core-integration-20261203.json)。本轮旧验证不是重新执行旧实验；保留closing/corefix原证据，未改.env/个人库，未提交推送部署。

- 最终后端：`.venv/Scripts/python.exe -m pytest backend/tests -q --tb=short --basetemp=.cache/pytest-core-schema-final`，**634 passed / 1 skipped / 1 warning，106.45s**。跳过本机未配置TEST_POSTGRES_URL的PG；warning为既有非法quote_end夹具序列化提示。日志`.cache/integration-20261203/pytest-schema-final.txt`。新增Fake覆盖精简知识契约、JSON失败脱敏、真实链接历史/摘要限长、活动审批反馈/历史、知识不能绕来源、无Star创作零正式写入、灵感终态禁止夹带活动，以及Schema精简保留业务title。完整Ruff check backend/evals/scripts与变更文件format通过。
- 前端用项目Node22.23.3直接运行package scripts等价命令：eslint .、tsc --noEmit、vitest run（**102 passed / 5 files，40.30s**）、tsc -b及vite build（1582模块）通过；日志`.cache/integration-20261203/vitest-release.txt`。新增选星清旧表单回归，旧按钮/默认值测试随真实交互更新。最初npm误用系统旧Node导致ESLint structuredClone/Vite fs.promises失败，切项目Node后通过，没有为兼容旧Node改依赖。
- 初轮回归暴露旧测试预期阶段错误码、旧Prompt、旧15分钟/低精力、展开条件与新的默认行为冲突；更新精确预期后通过。新增活动测试还发现直接调用规则handler没有Pydantic转换，已改走ToolRegistry.call，审批闭环通过。一次并行pytest共享旧basetemp冲突导致5项setup错误；随后所有执行采用独立目录，最终全量通过，非产品数据库故障。
- 隔离schema.db执行`alembic upgrade head`及`alembic check`通过，No new upgrade operations detected。没有业务表改动，不新增空迁移；未执行完整PG/Compose验收。
- 真实浏览器：`CORE_LIVE_ALLOW=true`、PLAYWRIGHT_BROWSERS_PATH项目.cache/browsers，项目Node运行`frontend/e2e/core-integration.mjs`，明确恢复开关仅继续剩余场景/同一账本。真实UI选星/提交、搜索阅读知识、首页灵感→真实ID预填均实际执行。首页导航脚本名称误写后中断恢复，未重放前两例。1440/390截图18张（含独立离线夹具），无pageerror/横向溢出。Live音乐与自由创作被Token门控，未取得模型结果；不以离线图片冒充真实成功。
- 离线浏览器：独立`.cache/integration-20261203/offline.db`、8031/5191，公开明确标记Mock的候选夹具，实际UI审批→记录skipped及“未执行”合成反馈→Star真实关联历史→携带ID/空问题再次探索，双尺寸通过。报告`.cache/integration-20261203/offline-browser.json`，不是Live质量证据。
- 本批固定`.cache/live-demo/session-integration-20261203.db`与`.cache/integration-20261203/{budget,tavily}.sqlite3`；Qwen12次48030 input+3795 output=**51825Token**，Tavily3请求/3Credits，零重试/不切模型。50000停止阈值被最后在途响应越过，之后0新SDK调用；余8请求不再用。重启最终源码后保留同一停止账本，不新建窗口。最终去Schema title、默认已读转小知识契约、短灵感Prompt仅离线验过，未Live复验。
- Git差异/本地链接/JSON/敏感信息检查详见本轮检查产物`.cache/integration-20261203/document-check.json`；截图来自真实渲染，未改历史输出制造成功。无新CI。

为什么用户需要：收藏和探索之间无需反复填写，能重新拾起同一Star和真实反馈。Agent解决什么：服务端选星/小历史上下文与外部科学来源分离，按阶段提供工具，严格来源/活动审批；卡片折叠本身只是UI工程。学到什么：协议成功不等于科学可靠，长灵感不能因真实ID就算高价值；相同请求数的Token差距很大，预算停止必须优先于跑完全场景。M3仍穿插M2，整体不宣称完成；剩余P1与下一项见Backlog，本批不再调用。

本轮最终补充：精简Schema只去元数据title，保留Proposal业务title与required契约；新增防回归通过。选中Star卡片置前/切换清理检索，最终构建后只读UI1440/390复核0POST、0pageerror、0横向溢出，并重新捕获探索/真实海洋历史截图（`.cache/integration-20261203/final-view.json`）。最终格式检查通过。718个本地链接、3份公开JSON与字段白名单检查通过，git diff --check通过；原有CRLF提示非失败。

最终公开文本与本机现有模型/Tavily凭据内存比对0匹配；最终重启健康检查仍12次/51825Token/remaining=0，未新增SDK请求。

<a id="closure-20261203"></a>
## 2026-12-03 · Live MVP收尾阶段（AGENT-010 / AGENT-004 / RETR-001）

完整成功/失败、输入输出Token、启动与截图见[最新交付](CORE_EXPLORATION_DELIVERY.md)及[本批JSON](evidence/closure-20261203.json)。用户已认可旧整合为阶段基线并授权正常commit/push；本轮保留旧证据，不把旧测试当新跑。仍M3穿插M2，任务不因阶段提交改done。

- 最终`.venv/Scripts/python.exe -m pytest backend/tests -q --tb=short --basetemp=.cache/pytest-closure-release`：638 passed/1 skipped/1 warning，96.02s，日志`.cache/closure-20261203/pytest-release.txt`。PG因无本机TEST_POSTGRES_URL跳过；warning为旧非法quote_end夹具。新增原生参数必填、零预算费用、最后一槽不暴露知识及产品账本重建持久化检查。此前634/636属于中间版本，不替代最终结果。没有连接个人库。
- 项目Node22直接运行package scripts等价eslint .、tsc --noEmit、vitest run、tsc -b、vite build：通过，102 tests/5 files、52.36s，1582模块构建。日志`.cache/closure-20261203/frontend-tests.txt`。首轮PATH拼错用了旧Node，lint/test失败后改用绝对Node路径通过；没有改依赖兼容旧Node。最终Prettier发现两文件格式问题，仅格式修正后全范围check通过，未重复业务测试；Ruff check backend/evals/scripts和format检查57文件通过。
- 独立schema.db，DATABASE_URL指向`.cache/closure-20261203/schema.db`、PYTHONPATH=backend执行alembic upgrade head与alembic check，No new upgrade operations detected。无表改动，不新增空迁移。完整PG/Compose本机未执行，不用已有CI代替。
- 项目Node/已有.cache/browsers运行`frontend/e2e/closure-view.mjs`，最终只读3入口、1440/390共10张截图，0pageerror/横向溢出/POST；browser.json记录实际检查。初次脚本相对工作目录错写截图路径，已移回项目并改为基于import.meta.url解析；一次标题定位错误中断，修正后重跑只读，均无模型请求。没有借此修改真实Run。
- 静态检查737本地链接0失效、所有相关JSON可解析、本机实际凭据内存比对0匹配；记录`.cache/closure-20261203/static-check.json`。git diff --check通过（CRLF提示非失败），无删除旧源码/证据、.env未写入、未提交数据库/缓存/模型/密钥。尚未发布或连接Cloud。
- 真实仅`session-closure-20261203.db`与`.cache/closure-20261203/{budget,tavily}.sqlite3`：20 Qwen，43782输入+6729输出=50511Token；2 Search/2Credits/0 Extract、0未知usage、零重试。停止后0请求。产品`session-product.db`另用product-budget.sqlite3，健康核对仍0模型/0搜索，不使用它继续开发采样。
- 已取得Collect审批保存、无Star故事、绘画候选确认→合成未执行反馈→历史关联→候选偏好确认；聆听、多次知识额外字段与最后一槽仍失败，最新原生参数/终态缩契约仅离线验证。灵感185字且有价值判断，接续创意脚本偏任务化，纸笔前提仍不足，不能记质量通过。额度耗尽后不补跑、不估计货币费用。

为什么用户需要：更少重复入口、看见兴趣历史，并能主动开始Live。UI精简属于普通UX工程。Agent解决什么：原意图上下文、按阶段原生参数、严格证据与审批及独立预算，减少把创作误当知识的路径；不新增记忆平台。学到什么：一次绘画短路径2708Token有价值，但不能据此承诺稳定；描述中的Schema与原生参数、末轮剩余权限必须一起校验。科学依据、语义价值和结构成功仍需分别验收。剩余P1与推荐仅见Backlog及交付，不宣称完整MVP完成。

阶段Git/CI补充：0a782a9（Embedding）、c1c98bd（后端/入口）、3202478（UI）、26d5d02（公开证据/文档）已正常push origin/main，无force。远程main SHA确认为26d5d02ffc28fde142f486c4d6191649183e3ab1。[Actions 46950558090](https://github.com/YOLIIIIII/wonder-orbit/actions/runs/46950558090)对应本SHA，REST run和backend/frontend两job conclusion均success；连接器返回的job状态滞后，REST步骤列表仍有不完整/旧in_progress条目，不能据此逐项宣称独立PG步骤通过。原始公开job元数据存本机`.cache/closure-20261203/ci-jobs.json`。重启最终后端后普通Live product_session仍0请求/0Token、Tavily0；开发20请求/50511Token/remaining0，无新增SDK调用。最后只追加CI证据文档，不重跑应用测试。


<a id="rc-unified-20261203"></a>
## 2026-12-03 核心统一与RC验收（AGENT-010 / RETR-001 / AGENT-004 / UX-003 / INFRA-001/002 / EVAL-001）

基线76703132，旧证据未改。用户授权分组正常commit/push main，禁止force与部署。当前M3穿插M2；未标记RC。用户来源/全未完成含deferred复评与任务状态见IDEA_LOG/PRODUCT_BACKLOG。

### 自动化与浏览器

- `.venv/Scripts/python.exe -m pytest backend/tests -q --tb=short --basetemp=.cache/rc-20261203/pytest-release`实际642 passed/1 skipped/1既有warning，96.29s；PG因TEST_POSTGRES_URL未配跳过。此前641为中间版本，新JSON包裹回归增加一项。最后补生成契约Fake转换覆盖后的最终重跑另存pytest-final-release.txt，结果待本段下方补录，不冒充旧测试。
- 前端项目Node22：npm run lint/typecheck/test/build/format:check；此前102 passed，最后历史恢复兼容修订后最终重跑frontend-release.txt，下方补录结果。Ruff check backend/evals/scripts通过，format已执行所改Python文件；无依赖修改。
- `PYTHONPATH=backend DATABASE_URL=sqlite:///./.cache/rc-20261203/migration.db`隔离执行alembic upgrade head/check/downgrade base/upgrade head/check均exit0，两次No new upgrade operations detected。无业务数据结构修改，不新增空迁移。本机Get-Command docker/psql/pg_ctl无可用结果，PG/Compose运行未执行；未连接个人库。
- PLAYWRIGHT_BROWSERS_PATH指向项目.cache/browsers，以项目Node执行frontend/e2e/rc-review.mjs与rc-results.mjs。1440/390共12真实截图，0POST/0pageerror/无横向溢出。首轮结果脚本按重复summary误定位，改为run_id后发现真实autonomous待审批结果未被旧UI判定为可恢复，修复后只读重跑通过；失败未引发模型请求。

### 真实模型与安全边界

仅session-rc-20261203.db，独立rc-20261203/{budget,tavily}.sqlite3：10 Qwen，26370 input+2194 output=28564Token；2 Search/2Credits，0 Extract/0未知usage/零自动重试，未达到停止线，主动不再使用剩余2槽。完整各场景输出/事件在[本批JSON](evidence/rc-20261203.json)，启动与截图见[交付](CORE_EXPLORATION_DELIVERY.md)。不借普通Live补采样。普通Live重启后只读健康确认product_session原6请求/10011Token、剩14，Tavily0；本轮开发新增0。

普通公开隔离Run a3da510d事件证实缺star_ids/额外related_star_ids。新海洋首轮model_type失败，旧代码未记录原始非法值，不能断言是JSON包裹；最终新增参数类型白名单诊断。海洋复验混合检索→联网→已读知识合法终态，但4请求13680Token超目标且未交短兴趣方向。聆听1请求2558Token、后续1请求2634Token，审批→合成skipped反馈→确认明确偏好→下一次上下文与输出实际提及偏好，成功；不代表用户真实执行。新月球知识3请求7490Token，finish_knowledge额外knowledge.take失败，无知识卡。最终改KnowledgeAnswer扁平生成契约，来源仍服务器核验，仅离线验证，未删除take吞错误，不修改旧Run。

### 复盘与候选边界

用户需要统一入口及可理解结果；UI优化不宣称模型能力提升。Agent改进是动作参数绑定、阶段契约/业务DTO分离与确定性已知ID组装，保留LangGraph、ToolMessage、严格引用/审批/事务/幂等。学到：入口代表起点而非真实意图，但放开路由后仍需验短灵感与外部知识的成本/价值；结构正确不等于科学可靠。AGENT-010/RETR-001及EVAL-001不因本批开发完成记done，PG/Compose/UX人工缺口仍留；阻断RC的是最新知识Live和短灵感语义/效率，下一项只推荐新授权定向复验。


最终收尾实际结果：补充扁平生成→业务转换Fake覆盖后，全量pytest-final-release.txt **642 passed/1 skipped/1既有warning，83.01s**。前端最终frontend-release.txt **102 passed/5 files，18.47s**，lint/typecheck/build/format:check通过；最后仅手机模式按钮换行和两列方向样式微调，重新构建/格式并重跑两只读浏览器通过，未重复业务测试。Ruff check及format --check backend/evals/scripts均通过（73文件）。910本地链接0失效，公开JSON解析、实际.env凭据内存比对0匹配，git diff --check通过；CRLF提示非错误。无.env/依赖/旧证据修改，无数据库/模型/缓存提交。普通Live已重启至最终业务代码，Mock服务已恢复；本批开发不继续采样，不将余量重置或记耗尽。


Git交付：本地正常分组三提交794c297（后端/契约）、22a1aef（UI/只读浏览器）、9ee54b7（证据/文档）。两次正常push origin/main分别直连及命令级schannel/固定解析均连接重置；四个TLS主机名校验保留的GitHub地址探测超时，原本机7897代理无监听。未force、未改持久网络配置。GitHub连接器fetch_commit_workflow_runs(push,9ee54b7)返回空；本轮推送未成功、没有本次CI，旧CI不替代。本段仅记录网络失败，未重跑应用测试；后续网络恢复可正常git push origin main再核实CI。


<a id="stability-20261203"></a>
## 2026-12-03 MVP最终稳定性（AGENT-010 / AGENT-004 / RETR-001 / EVAL-001）

基线5ebab97437726dbc1f6953981d3809847ff08c02；REST核实其CI47106561628成功，旧CI不是本批测试。源码/真实细节、复盘和全部失败见[交付](CORE_EXPLORATION_DELIVERY.md)及[公开JSON](evidence/stability-20261203.json)，旧实验未重跑。

### 真实验证
只用session-stability-20261203.db与.cache/stability-20261203/{budget,tavily}.sqlite3。A1/ B/ A2/ A3各1/3/2/2请求；累计20947 input+1432 output=22379Token，1 Search/1Credit/0 Extract，无未知usage、零重试。第8次前19924低于停止线，返回后不再发起。B审计事件knowledge_answer_to_business_dto证实最终扁平契约；引用由服务器实际已读段落组装。A1未记录非法形状，不能猜测SDK根因；本轮补envelope_keys白名单、action白名单、参数类型与SDK诊断，不持久化原始响应/隐藏推理。A3失败后末槽切片修正仅离线，不再用额度采样。B科学依据不全、A2内容越界，均不能记质量通过。

### 后端检查
`PYTHONUTF8=1 .venv/Scripts/python.exe -m pytest backend/tests -q --tb=short --basetemp=.cache/stability-20261203/pytest-release`：644 passed/1 skipped/1既有quote_end warning，82.54s，日志同目录pytest-release.txt。PG缺TEST_POSTGRES_URL跳过。新增末槽真实档案证据→兴趣终态的生成/解析一致性与历史take多字段严格拒收回归，保留既有别名、引用和审批保护。初轮全量641通过/1失败为旧测试用GBK读UTF8文件，已显式encoding修正；后新增夹具缺少provider计数/Star条件不符造成测试失败，已修正合成夹具，未放宽业务规则。Ruff check与format --check backend/evals/scripts均通过73文件。

### 前端检查
项目Node22.23.3，frontend目录执行npm run lint/typecheck/test/build/format:check：105 tests/5 files通过，最终业务测试20.94s。新增灵感/创意/活动主要结果回归，保留有效操作；初轮发现业务activity字段未在TS类型声明，已同步类型。后新增夹具补齐goal/constraints/evidence；格式最后单独修正并check通过，不冒称重跑业务测试。

### 数据库与浏览器
PYTHONUTF8=1、PYTHONPATH=backend、DATABASE_URL=sqlite:///./.cache/stability-20261203/schema.db执行alembic upgrade head及check，No new upgrade operations detected。无表/依赖修改。PG/完整Compose本机环境仍不足，本轮未执行。

项目Node与.cache/browsers执行.cache/stability-20261203/review.mjs：1440/390首页/三方式8截图，0POST/0pageerror/无横向溢出，browser.json。首次工作目录错置将8截图写到项目外，已逐个移回项目并删除本轮创建的空目录，正确cwd重跑通过；未修改外部已有文件。普通Live重启后核对原持久6请求/10011Token/余14不变；Mock及旧证据入口保持。无.env写入、旧账本重置、Cloud或部署。

用户需要/Agent问题/学到什么见本批交付复盘：UI层次属于UX工程；末槽契约同步与来源确定性绑定是Agent稳定性改进，不代表事实核查能力完成。

最终静态检查：本轮改动文档719个本地链接0失效，公开JSON解析通过；实际.env敏感字段内存比对0匹配，git diff --check通过（CRLF提示非失败）。健康核对8000/8041/8042/8043均ok；普通Live仍6请求/10011Token、开发8/22379/remaining0，重启未新增调用。

Git/CI实际结果：修复及全部公开证据提交b2c40cf21512472f87047f20757cdb721e3539a9已正常push main，工作区检查干净；[Actions 47111873705](https://github.com/YOLIIIIII/wonder-orbit/actions/runs/47111873705) REST run及backend/frontend两job均completed/success，head_sha精确匹配。GitHub连接器对已知基线也返回空列表，故使用GitHub REST回退核对。此段仅补交付元数据，未重跑应用测试；无RC tag、无发布。

<a id="content-value-20261203"></a>
## 2026-12-03 内容价值、阅读与MVP试用（AGENT-010 / RETR-001 / AGENT-004 / EVAL-001）

基线06e17907，未改.env、个人库、旧账本和旧证据。仍M3穿插M2，本批交付开发预览，不标RC；任务状态与完整未完成/deferred复评只见Backlog。用户需要可读且有实际新发现的结果；排版属于UX工程，程序候选读取/契约权限收敛属于Agent调用链改进，不能混称模型能力提升。

### 后端检查
最终源码实际执行`.venv/Scripts/python.exe -m pytest backend/tests -q --tb=short --basetemp=.cache/content-20261203/pytest-final-source`：**650 passed / 1 skipped / 1 warning，95.06s**，日志pytest-final-source.txt。PG因本机无TEST_POSTGRES_URL跳过，warning为既有非法quote_end夹具。Ruff check backend/evals/scripts及format --check通过73文件。无结构变更，不新增空Alembic迁移；本批启动隔离库实际upgrade head通过。完整PG/Compose未执行，独立待办；没有连接个人库。
离线覆盖有主题/无主题/末槽单请求、真实候选ID、结构失败明示降级、空库零调用、120分钟档案不符合30分钟、明确知识意图仍走原Agent、历史扁平KnowledgeAnswer拒额外take等。初轮2失败、次轮1失败分别是旧调用链断言和事件固定下标预期，已修正并完整重跑；中间测试不替代最终。明确需求语言识别为有限规则，非通用语义分类器。

### 前端与阅读检查
项目Node22.23.3直接运行package scripts等价eslint .、tsc --noEmit、vitest run（**105 passed / 5 files，16.94s**）、tsc -b、vite build（1582模块）均通过，日志frontend-final.txt；Prettier覆盖src/e2e/配置检查。无依赖变更。
CONTENT_LIVE_ALLOW=true、PLAYWRIGHT_BROWSERS_PATH项目.cache/browsers运行`frontend/e2e/content-value.mjs A/B/B2`，真实UI提交及1440/390截图；公开[结果与computed](evidence/content-20261203.json)。最终B2主标题23px，正文16px/#39314f/行高28.8px，按钮14px，辅助13px；两尺寸无溢出/pageerror。查看过实际移动图片，分段/按钮间距清晰，长文68ch限宽。
`frontend/e2e/content-reading.mjs`只读回放既有closure创意、rc活动、stability知识和本轮B2，共8张双尺寸截图，[computed证据](evidence/content-reading-20261203.json)。零POST、零pageerror、无溢出；历史结果不是本轮新生成或质量成功证据。初次检查揭示历史创意13px、步骤浅色和按钮11px，针对语义样式修复后重跑通过：正文/步骤16px深色、小节18px、按钮14px、辅助13px。前两次脚本断言失败已留本地输出，不冒称首轮通过。旧内容科学缺口仍保留，不能由阅读改善修复。

### 新开发额度与实际失败
仅session-content-20261203与content-20261203持久账本，Qwen **6请求，11166输入+1607输出=12773Token**；Tavily **0请求/0Credits/0Extract**，未知usage0，零重试，无切模型或普通Live借用。
A器乐曲：真实混合检索demo-music（hybrid，无降级）→模型误把自己的后续知识方向当用户要求→2请求tool_not_available_in_stage失败，3569Token。B无主题：程序浏览→模型误把“选一个方向”视为明确创作→3请求invalid_arguments失败，7911Token。字面引句校验不足以证明真实用户意图。最终移除灵感契约转交权限，只由用户当前明确语言或方向字段进入原Agent。B2最终1请求1293Token完成、真实demo-drawing、零联网。保留全部失败输出，不改旧Run制造成功，不再复验。
B2新切口涉及柔边/硬边技法，但把exploring状态推断为“没找到抓手”没有原文依据，内容语义仅部分通过。最终有主题路径仅离线验；C新月亮知识因仅余一槽无法完成检索/阅读/回答而**未执行**，不把旧扁平协议成功当本轮重跑。KnowledgeAnswer仍扁平，只加强逐事实段落来源字段描述；不额外核查模型，不称科学充分性已解决。

### 交付边界与复盘
开发请求已耗尽，停止采样。普通Live启动前product账本7请求/12385Token（用户实际使用所留），不得重置；重启后的只读核验另记下方。Live5173、Mock5193、本批历史5197可用；启动见CORE_EXPLORATION_DELIVERY。正常提交推送与新CI结果在后续补录，不用基线CI冒称。
为什么用户需要：核心内容不再以辅助提示字号呈现，减少阅读负担；灵感应提供新切口，用户反馈说明“能运行”不足以说明“值得用”。Agent解决什么：把确定性读取/过滤交给程序，让普通灵感单次专用工具只选择真实档案支持的方向，保留LangGraph/RAG/Embedding、证据和审批。学到什么：即便要求引用户原话，模型也可能把生成的未来方向当当前意图；移除不必要权限比继续扩Prompt可靠。单请求与真实ID仍不能证明推荐价值或无推断；本轮结果必须与用户后续真实反馈分开验收。剩余P1仍AGENT-010/RETR-001、UX-003、INFRA-001/002、EVAL-001；无新增已证实P0。不以追求完美继续采样，下一项仅用户真实试用反馈。

本批工程收尾：779个本地文档链接0失效，新增公开JSON均解析通过，本机实际凭据内存比对0匹配，git diff --check通过（CRLF提示非失败）。普通Live重启最终源码后只读health：product_session仍7请求/12385Token、余13，Tavily0；开发仍6请求/12773Token/余0，没有新增SDK请求。前端最终全范围Prettier通过。未连接Cloud、未部署，未提交数据库/缓存/模型素材。

Git/CI收尾：实现与公开证据提交`9858dfc42073e2980f889342c91ce8e9e7b44380`已正常push origin/main。[Actions 47122246456](https://github.com/YOLIIIIII/wonder-orbit/actions/runs/47122246456)对应本SHA与push事件，run/backend/frontend均completed/success，独立PG测试步骤success；这不替代完整PG回滚/Compose待办。Live5173、Mock5193、旧历史5196、本批历史5197均实际GET200。以下仅文档补录CI，不重跑应用测试、不新增模型请求；完成后转用户真实使用。


<a id="personal-20261203"></a>
## 2026-12-03 个人使用环境（INFRA-008 / IDEA-018）

基线165a9c565eb0d4ece77116cb85626741d7fb4541，用户认可预览并进入个人试用；仍M3穿插M2，不标RC。全部开发与浏览器验证使用临时SQLite、Fake SDK或Mock；真实Qwen **0**，真实Tavily **0**。正式个人目录仅正常首次启动/重启和只读状态核验，无破坏性测试。没有改.env、旧库、旧账本、历史证据或Prompt；没有新增依赖/业务表/云部署。

### 后端检查

实际执行 `.venv/Scripts/python.exe -m pytest backend/tests -q --tb=short --basetemp=.cache/personal-tests/final-pass`：**656 passed / 1 skipped / 3 warnings，64.70s**。本机PG缺TEST_POSTGRES_URL跳过；warning为既有非法quote_end夹具与新增迁移测试触发的Alembic现有path_separator弃用提示。移除重复不可达personal分支后的最终源码再次实际执行同命令、basetemp=.cache/personal-tests/release：**656 passed / 1 skipped / 3 warnings，44.77s**，日志pytest-release.txt。

新增6项定向测试全部通过：临时库Alembic upgrade head空白/重跑、API收藏→编辑→Mock探索→审批→反馈→候选偏好确认、关闭Session/engine并重开后完整响应一致；固定路径拒演示库、seed拒个人模式；独立Qwen/Tavily文件不借开发账本；默认0且Fake transport计数0、实际Fake SDK usage累计达阈值阻止下一请求、进程meter重建不退额度、Run5、unknown usage停止、非法授权失败；WAL一致备份、错误确认目标拒绝、恢复前保护现库、账本不退款、OS操作锁互斥、usage不创建文件、Git忽略数据库/WAL/SHM/账本/预算/备份/个人截图/.env。

初轮定向因缺basetemp父目录4个setup错误，创建项目内父目录后通过；新增Git忽略检查首轮受Windows文本stdin CRLF影响失败，改NUL分隔后6项通过，最终全量也通过。首轮650基线加4项为654 passed；这些不是最终6项版本的替代证据。Ruff check backend/evals/scripts及format --check 76文件通过。无业务schema变动，不创建空迁移；实际临时与启动迁移均执行。完整PG/Compose未本地执行，保留INFRA-001/002。

### 前端检查

项目Node直接执行eslint .、tsc --noEmit、vitest run（**105 passed / 5 files**）、tsc -b、vite build（1582模块）通过；全范围Prettier检查通过。没有依赖变化。正式UI保留八页和布局，仅个人标识、未授权预算及空灵感提示；不是模型能力升级。

### 双尺寸空档案检查

`.cache/personal-tests/serve_empty.py`只启动临时browser-db，配置Fake Key/禁用远程Embedding下载，专用8051/5181；项目Node与.cache/browsers执行 `frontend/e2e/personal-empty.mjs`。1440/390各八页，共16截图；实际API统计stars/quests/completed均0，运行/候选空；浏览器只许GET，**0写请求、0pageerror、无横向溢出、Qwen/Tavily计数0**。灵感空状态引导收藏或新的好奇，自由探索仍显示，明确提示预算未启用。已查看桌面首页和移动探索实际图片。截图全在被忽略的data/private-evidence/personal-first-use，机器记录.cache/personal-tests/browser.json，不把未来个人内容写入公开证据。

初次脚本从错误cwd启动，创建了项目外空目录与一张空档案截图；已将本轮图片移回项目并逐个删除本轮空目录，无外部已有文件修改。脚本改为基于import.meta.url固定项目内路径。另一初轮因“收集星星 +”精确按钮名不匹配超时，改主导航定位后完整通过，不冒称首轮成功。

### 启动、隐私与文档检查

实际 `scripts/personal.py start` 首启与停止后重启均成功，8050/5180仅127.0.0.1监听，使用固定data/personal/archive.sqlite3；无seed和新请求，两类账本0、预算0。普通Live/Mock和历史入口代码保留，不启动旧库写入流程。备份/恢复使用SQLite backup API，恢复仅档案、保留当前账本/授权；本轮恢复验证仅临时库。个人运行stdout/log应存data/personal或private-evidence，不入Git。

修改文档本地链接481项0失效，实际.env敏感值内存比对0匹配，git diff --check通过（CRLF提示非失败）；新源码与文档在本项目内，敏感目录未加入Git。提交与新CI结果后补，不以远程基线成功替代。

### 本轮复盘与保留项

为什么用户需要：合成演示库不能承担长期个人档案，缓存也不适合保存个人预算。Agent解决什么：把真实执行预算与开发实验隔离，持久预扣/未知停止、显式授权及审批边界继续有效；这是Agent运行安全工程，不是模型生成质量提升。学到什么：档案恢复与消费账本不能一起回滚；单SQLite一致快照还需服务停止/互斥保证多文件业务静止。空状态与标识属于UI/UX工程。

无新增已证实P0。AGENT-010/RETR-001、UX-003、INFRA-001/002、EVAL-001等P1和长期质量/素材/规模依赖保留，不因进入试用宣称M2/M3整体完成。下一项是用户日常使用反馈与自行明确预算，不继续集中调优或真实采样。


Git/CI交付：实现提交 `a89a555bb5230d0a9173841b4c323abfb73e9968` 已正常push origin/main；[Actions 47131929411](https://github.com/YOLIIIIII/wonder-orbit/actions/runs/47131929411) 精确对应此SHA/push，run、backend、frontend均completed/success，独立PG测试步骤success（不替代完整PG回滚/Compose验收）。最终源码个人服务再次重启，GET健康/统计/足迹及5180网页200；正式个人统计全0、Run空、Qwen0/Token0/Tavily0/预算0，记录.cache/personal-tests/final-runtime.json。临时浏览器服务已停止。INFRA-008状态收尾只在Backlog维护；以下文档提交只更新真实证据和任务状态，未重跑应用测试。
