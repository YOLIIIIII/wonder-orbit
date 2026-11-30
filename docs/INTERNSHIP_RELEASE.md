# 实习展示版交付说明

2026-11-30。星屿是个人兴趣档案与探索伙伴：把零散念头存为Star，需要灵感时从档案中找一个可忽略的方向，不把兴趣强制变成待办。用户已完成人工体验，实现提交014ec9fc8bedb405d64b5cdb273f52163f776bca已正常push origin/main；没有公网部署。[本次CI](https://github.com/YOLIIIIII/wonder-orbit/actions/runs/46401403139)两个Job成功，日志570后端通过/PG独立1通过/前端96通过。

技术栈：Python/FastAPI、Pydantic、LangGraph StateGraph、SQLAlchemy/Alembic、React/TypeScript/Vite。原Collect/Explore是确定性Workflow；独立自主子图由模型选择只读工具和参数，观察回流后再决策，最后一轮仅绑定结构化终态工具。程序控制请求数/权限/来源校验，正式Star/Quest写入仍需用户批准。

## 招聘方快速运行

要求uv、Python3.12、Node22.13+、PowerShell。在克隆后的仓库根目录首次安装：

```powershell
uv sync --frozen --python 3.12
Push-Location frontend
npm ci
Pop-Location
```

默认公开合成库/Mock演示（无需.env或Key）：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/demo.ps1
# 另一终端，仓库根目录
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/demo.ps1 -Web
```

访问 http://127.0.0.1:5173 。若要查看已保存真实足迹，停止原8000后端后离线导入：

```powershell
$env:PYTHONPATH='backend'
.venv/Scripts/python.exe scripts/prepare_live_demo.py --final-evidence
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/demo.ps1 -LiveEvidence
```

前端命令相同。固定专用演示SQLite，不使用个人库。导入成功Live审计不会再次请求模型。

| 模式 | 展示含义 |
| --- | --- |
| 首页新请求Mock | 模拟决策，实际执行只读图/工具，但不是Qwen实时决策 |
| 已保存Live足迹 | 真实Qwen单场景请求与工具结果的离线读回；本次不是实时调用 |
| 真正实时模型调用 | 只在独立授权的实验窗口执行；现有窗口均已用过/关闭，不可补跑，日常自主Live API关闭 |

## 实证与限制

海洋A final-v1：3次真实模型请求、2次只读执行、3296 Token、零重试，search_stars→get_star_details→submit_exploration_result。实际结果回流、最终引用/结构/时间预算校验通过，源库不变、无正式Quest。完整实际内容见[审核](AGENT007_FINAL_LIVE_REVIEW.md)、[公开证据](evidence/agent007-final-v1.json)。旧A3请求3328Token无最终、B未执行、L协议失败等历史保持。

![最新真实足迹](assets/agent007-final-v1-A-1440.png)

这只是单场景成功，不是全面稳定或科学正确性证明。科学关键词未独立核实；没有RAG平台、多智能体、长期记忆、完整LangGraph原生checkpointer恢复、多用户对象权限或公网部署。PostgreSQL独立测试只证明指定JSON/外键集成断言，不替代完整容器、回滚/并发验收。

[三分钟演示流程](INTERNSHIP_DEMO.md#三分钟最终展示流程2026-11-30) · [架构和项目介绍](../README.md) · [验证与CI记录](VERIFICATION.md#internship-release-20261130) · [分组审阅](COMMIT_REVIEW.md)。

## 简历可如实采用的表述

- 基于LangGraph StateGraph实现独立只读自主探索子图，完成模型工具决策、实际检索执行、ToolMessage观察回流及结构化终态提交。
- 使用Pydantic工具白名单、来源ID/时间预算门控、程序请求上限与显式审批，隔离模型决策和正式数据写入权限。
- 建立Mock/Fake SDK/本地HTTP假传输与真实单场景分层验证、独立预算账本及安全执行审计；取得3请求、2工具、3296 Token的真实闭环证据。

不写虚构准确率、性能提升、真实用户规模或未实现能力。本次价值是把可运行且可解释的工程交付给招聘方；学到的是协议成功、规则通过、知识事实与人工体验需要各自证据。
