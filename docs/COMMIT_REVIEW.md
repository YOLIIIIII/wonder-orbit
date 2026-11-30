# 建议提交审阅范围

2026-11-30正式执行结果：初始17 tracked/45新增共62文件，加招聘快读INTERNSHIP_RELEASE.md后，63文件已原子提交014ec9fc8bedb405d64b5cdb273f52163f776bca并正常push origin/main，未force。暂存逐路径与敏感字段/Host/JSON检查通过；201历史+36本批证据未变。Actions46401403139两个Job成功、独立PG日志1 passed，现仅追加交付证据文档提交；不是追加业务功能。以下各旧“待授权/不提交”段落保留对应历史语境。


2026-11-30正式交付：用户已完成人工体验并明确授权正常commit/push origin/main和CI核验，以下“等待授权/不提交”为各历史轮次语境，不阻止本轮授权。初始17 tracked+45 untracked已逐组审阅；先将互相依赖的实现/测试/公开证据与展示文档原子提交，CI通过后补交付记录。新增INTERNSHIP_RELEASE.md为招聘快读，8个Python文件仅按既有CI格式整理，冻结不重写。排除项继续生效，不force push、不公网部署、不模型调用。

2026-11-30最终审阅追加：final-v1单场景真实工具循环及最终方向已取得（3请求3296Token），用户体验仍待。加入docs/AGENT007_FINAL_LIVE_REVIEW.md、docs/evidence/agent007-final-v1.json及docs/assets/agent007-final-v1-A-1440.png、-390.png；prepare_live_demo.py的--final-evidence仅用于该已审阅JSON离线导入，不是新Live开关。旧原始/账本/冻结不提交且逐字节保留。最新分组仍按下表；本轮回归/链接/安全字段检查通过后可请求用户提交授权，但当前不暂存/提交/推送，不把“可提交”写成“已发布”。


2026-11-29最终收束追加：离线收束增量可在用户授权后提交；新final-v1窗口21文件冻结及源库/配置校验通过，budget未创建/调用0，SDK假传输不可作为真实成功。旧Live报告/公开JSON不修改。当前没有执行提交，最终人工验收及新真实闭环仍待。

2026-11-29。基线5978d72fb4143174f99e95b84d0b35d259d8db0c，开始本轮已有17个tracked修改、22个untracked文件（39文件）。均保留，无暂存/commit/push。以下是建议审阅分组，不是执行授权，也不是新的任务状态表；同一文档包含多组记录时需按内容审阅，不能整文件误丢旧改动。

| 分组 | 建议检查的文件 |
| --- | --- |
| 既有L/M评测与诊断 | backend/app/model_adapter.py、tool_diagnostics.py；backend/tests/test_exploration_direction.py、test_knowledge_quality_l.py、test_tool_diagnostics_m.py；evals/run_knowledge_quality_l.py、run_tool_diagnostic_m.py、knowledge_l_cases.json、KNOWLEDGE_L_RUBRIC.md、README.md；docs/AGENT004L_LIVE_REVIEW.md、AGENT004L_FIRST_LIVE_REVIEW.md、AGENT004M_DIAGNOSTICS.md、AGENT004M_LIVE_RESULT.md；frontend/e2e/directions.mjs、replenishment-preview.mjs的既有兼容调整。 |
| 自主Agent与有限真实验证 | backend/app/autonomous.py、main.py；backend/tests/test_autonomous.py、test_autonomous_live.py、test_autonomous_closeout.py；evals/run_autonomous_live.py、autonomous_live_cases.json；frontend/src/App.tsx、types.ts、styles.css（包含本轮按钮/停止文案）；docs/evidence/autonomous-paths.json（Fake）与agent007-live.json（已审阅真实公开证据）、agent007-closeout-sdk.json（本地假HTTP传输，非新Live）。两类模式必须分清。 |
| 演示与验收 | scripts/demo.ps1、seed_demo.py、prepare_live_demo.py；frontend/e2e/autonomous.mjs、autonomous-live-review.mjs；learning.mjs为上一轮键盘焦点竞争修正，不冒称本轮新增。docs/INTERNSHIP_DEMO.md、AGENT007_LIVE_REVIEW.md、AGENT007_CLOSEOUT.md、本清单、docs/assets内实际公开合成截图。 |
| 共享文档按内容审阅 | README.md、ROADMAP.md、CHANGELOG.md、docs/IDEA_LOG.md、PRODUCT_BACKLOG.md、PROJECT_GUIDE.md、VERIFICATION.md；保留历史、区分首轮/续轮结果。 |

排除.env/密钥、个人数据库、全部数据库文件、.cache/.tools/node_modules/dist、未经审查原始SDK对象/响应头/隐藏推理。冻结、attempt与原始公开采证留在本机忽略目录并保护，不默认加入提交；需要可携带证据时使用已审核docs/evidence中的JSON，它只有公开合成输入、白名单用户可见响应/安全参数、真实工具结果/关联/usage/哈希，不是原始SDK序列化。

提交前应人工审阅以上公开JSON与截图、检查git diff --cached和密钥扫描。当前不执行任何暂存、提交、推送、Cloud连接或部署；后续只能在用户最终验收及提交授权后操作。HEAD和完整文件清单见本轮VERIFICATION及`.cache/agent007-live/delivery-check.json`。AGENT-007仍待最终人工验收，真实结果缺最终方向/B未执行不能因已有测试标整体done。
