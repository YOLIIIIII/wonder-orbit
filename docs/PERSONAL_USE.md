# 个人使用环境

2026-12-03；INFRA-008，来源 IDEA-018。开发预览进入个人试用，不标 RC；长期质量、PG/Compose 保留原待办。

## 启动与停止

在 `D:\Projects\wonder-orbit` 执行：

```powershell
.venv\Scripts\python.exe scripts/personal.py start
```

打开 http://127.0.0.1:5180 ，专用 API 为 http://127.0.0.1:8050 。只监听回环地址；终端 Ctrl+C 停止两个服务。端口占用时拒绝启动，避免误连旧后端。启动仅执行 Alembic upgrade head，不 seed、不调用模型、不清库、不恢复预算。

现有 .env 只读，必须明确配置 MODEL_PROVIDER=bailian、MODEL_NAME、MODEL_API_BASE_URL（HTTPS）、MODEL_API_KEY；缺失即停止，不切换 Mock。Embedding 沿用本地缓存，个人启动强制离线读取，素材缺失沿用检索降级，不自动下载。

底层双终端入口为项目 Python 执行 `scripts/explore_demo.py --mode personal` 和同命令加 `--web`；推荐统一 start。

## 数据与隐私

固定个人库：`D:\Projects\wonder-orbit\data\personal\archive.sqlite3`。个人 Qwen/Tavily 账本分别为 `data/personal/qwen.sqlite3`、`data/personal/tavily.sqlite3`；明确预算为 `data/personal/limits.json`。此目录不属于缓存清理范围，不自动导入演示数据，不新增业务表。

Git 忽略个人目录、`data/personal-backups/`、`data/private-evidence/`、.env 和 SQLite/WAL/SHM。包含个人原文或反馈的截图、报告与测试证据必须存入 `data/private-evidence/`，不能放入公开 docs/evidence。自行复制到其他位置的文件需另行保护，不要强制添加忽略文件。

## 明确授权预算与只读查询

当前默认全部 0；本轮没有为用户授予未来额度。先停止个人服务，由用户自行选择累计阈值并确认：

```powershell
.venv\Scripts\python.exe scripts/personal.py budget --requests <累计请求上限> --tokens <累计Token阈值> --tavily-requests <累计请求上限> --tavily-credits <累计Credits上限> --confirm
.venv\Scripts\python.exe scripts/personal.py usage
```

尖括号需替换为用户决定的非负整数；全部填 0 关闭调用。Qwen 与 Tavily 各自独立，搜索不启用时保持两项 0。参数有有限上限，配置损坏即停止。阈值从个人账本创建起累计，调小不清账，调大代表明确追加授权；重启生效。配置时需停服务以避免竞态，usage 可运行中只读查询，不创建或改写账本。GET /api/health 也不发供应商请求，首次可初始化空账本。

每 Run 最多 5 模型请求、SDK 零自动重试、实际 SDK Token 统计、调用前持久预扣、失败不退款。累计达到 Token 阈值后禁止下个请求；单次响应可能跨过阈值，不能保证刚好停在指定 Token 数。模型 usage 未知或崩溃未记全时个人账本停止新请求，重启不解锁，不得删账本绕过。Tavily 每次按最多 2 Credits 预扣后回填实际值，不明或失败停止服务，因此剩 1 Credit 也不能发新请求。

本地阈值不等于百炼账号免费余量，不是供应商费用的绝对保证；应同时核对百炼/Tavily 账号计费控制。不自动开付费、切换模型或借用演示/开发账本。

## 一致性备份与显式恢复

先 Ctrl+C 停止个人服务，再执行：

```powershell
.venv\Scripts\python.exe scripts/personal.py backup
.venv\Scripts\python.exe scripts/personal.py restore "D:\Projects\wonder-orbit\data\personal-backups\<备份目录>\archive.sqlite3" --confirm-target "D:\Projects\wonder-orbit\data\personal\archive.sqlite3"
```

backup 返回 UTC 时间目录，使用 SQLite backup API 读取已提交 WAL 并检查完整性，不直接复制数据库文件。备份包含存在的档案、两类账本与预算配置；操作锁要求服务停止，保证跨文件业务静止。

恢复只接受个人备份目录中的 archive.sqlite3，必须确认完整固定目标；先验证来源，再备份当前全部文件，最后原子替换档案。当前账本和预算配置不回退，避免恢复历史档案退还消耗。不会覆盖或迁移演示/开发库。建议定期把整个备份目录另存到可靠本地介质，备份含个人数据，不能入 Git。

## 演示与历史入口

普通 Live：两个终端分别执行项目 Python 的 `scripts/explore_demo.py --mode live` 与同命令加 `--web`，地址 http://127.0.0.1:5173 ，原公开合成库和账本保留。

Mock：相同方式使用 `--mode mock` 与 `--mode mock --web`，地址 http://127.0.0.1:5193 。development/evidence/candidate/stability/content 和历史证据入口不变。personal 下调用 seed 会被拒绝。

## 首次使用

右上角“个人档案 · Live”区分演示。空档案统计为 0，各页自然空状态；可手动收藏第一个好奇，无强制引导。无档案的灵感提示先收藏或“新的好奇”；自由探索需先明确启用预算。

本轮截图仅来自临时空库，位于被忽略的 `data/private-evidence/personal-first-use/`，桌面 1440 与移动 390 各八页，不公开个人内容。
