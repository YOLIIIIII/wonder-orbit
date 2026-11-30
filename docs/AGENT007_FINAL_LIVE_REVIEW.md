# AGENT-007-FINAL-v1 · 正式审核报告

2026-11-30（Asia/Shanghai）。本批海洋A：**技术协议成功，实际自主工具决策→执行→观察回流→结构化最终方向交付成功；人工体验待验收。** 仅此单次公开合成场景，不能推广为长期稳定性或知识正确性。

## 授权与预检

用户仅授权已冻结final-v1海洋A最多3次Qwen、零重试、失败不补跑、只读检索/终态、公开合成隔离库。未改变条件、新建运行器、切换模型或重新冻结。

调用前21文件当前源码/副本、Prompt/Schema/阶段、案例、依赖版本、配置、隔离源库与初始公开数据均一致；attempt0、budget未用，201份历史保护文件不变，49项相关离线测试通过。原冻结manifest SHA-256：`73bcd9657e147e25ec4cd2ff7d174a3faaae835792448974762196dab2a3b617`。

bailian/qwen3.8-flash，30秒/2048 tokens/请求，enable_thinking=false，Temperature未显式设置，SDK与外层重试0；前两轮auto，第三轮仅命名submit_exploration_result，parallel_tool_calls=false。模型可提前结束，程序始终核对单调用/阶段/参数/来源/预算。源库PRAGMA query_only=ON，初始7公开合成Star/1偏好、Quest/Reflection/Run0，执行前后库文件哈希相同。

原正式命令已执行，窗口closed，不可再次运行：

```powershell
$env:PYTHONPATH='backend;evals'
.venv/Scripts/python.exe evals/run_autonomous_live.py --window final-v1 --allow-live --authorization AGENT-007-FINAL-v1:1run:3requests
```

runner临时环境try/finally恢复，外层PYTHONPATH也保存后恢复；未改.env/Key，关闭trace，未访问个人库。

## 完整目标与实际路径

我想看看海洋相关的兴趣档案，帮我找一个值得继续探索的方向。今天有10分钟，预算0元。

明确约束：10分钟、0元；偏好自然，1–30分钟、预算上限0，无其他明确精力/文字限制。完整初始库、请求消息、响应白名单、阶段契约、attempt、ID/工具结果均在[已审核公开证据](evidence/agent007-final-v1.json)。没有保存响应头、原始SDK对象、reasoning_content或隐藏推理。

| 轮次 | 阶段；已用/剩余（含本次） | 实际模型工具/参数 | 实际程序行为 | 输入/输出/总Token | invoke与采证耗时 |
| --- | --- | --- | --- | --- | --- |
| 1 | exploration；0/3 | search_stars `{"query": "海洋"}` | 检索源库并返回demo-ocean | 1018/25/1043 | 2115ms |
| 2 | exploration；1/2 | get_star_details `{"star_id": "demo-ocean"}` | 读取已见demo-ocean详情 | 1149/29/1178 | 843ms |
| 3 | final；2/1 | submit_exploration_result `{"direction": "海洋生物发光的用途：用10分钟、0元，从已收藏的\"海洋微光\"档案出发，先快速了解发光在深海中的几种功能假说（伪装、诱捕、通讯），再决定下一步是深入机制还是转向科普视频/图解浏览。", "star_ids": ["demo-ocean"], "insufficient_reason": null}` | 校验结构/已见ID/源库存在性/时间预算后保留最终方向，无读写执行 | 981/94/1075 | 1585ms |

实际模型请求3，只读执行2；合计3148输入＋148输出＝**3296 Token**，Run耗时4933ms。终态提交是结构化结果协议，不是第三次只读执行。三次有效调用均1、无效0、conditions=[]、finish_reason=tool_calls；普通content均空字符串，实际用户可见结果位于终态工具参数。没有第四请求。

第二请求含第一调用ID `call_5a4e6f41d171431c91069546` 对应ToolMessage；第三请求含前两份真实ToolMessage，第二ID `call_04715c9be3574958b28d98ab`。调用ID来自SDK，公开消息关联均已核对。终态只引用本轮真实检索/详情中的demo-ocean，元数据10分钟/0元/collected。

## 完整实际最终建议（原样）

海洋生物发光的用途：用10分钟、0元，从已收藏的"海洋微光"档案出发，先快速了解发光在深海中的几种功能假说（伪装、诱捕、通讯），再决定下一步是深入机制还是转向科普视频/图解浏览。

```json
{
  "direction": "海洋生物发光的用途：用10分钟、0元，从已收藏的\"海洋微光\"档案出发，先快速了解发光在深海中的几种功能假说（伪装、诱捕、通讯），再决定下一步是深入机制还是转向科普视频/图解浏览。",
  "star_ids": [
    "demo-ocean"
  ]
}
```

内容审核边界：档案实际只记录“想知道海洋发光用途”的兴趣，没有科学资料。模型提出的“伪装、诱捕、通讯”等功能关键词超出档案直接内容，属于待查证的探索线索，不能作为已核实的科学结论。规则已验证结构、兴趣来源ID及时间/预算元数据；没有验证外部内容是否正确、相关视频是否免费或10分钟是否足以学习。正式Quest0，Star/偏好未修改。

## 验收分层与历史

- 技术协议：通过本次实际Qwen，包含自主选择、真实只读执行、正确ToolMessage回流、最终named工具/结构解析。
- Agent交付：本次确实产生有兴趣档案依据的方向，未以不足说明替代，complete_loop=true；不等于知识解释已证实。
- 人工体验：pending，需用户判断是否自然、有用、有参与感。AGENT-007整体仍待最终验收，M3不整体完成。
- 首次Live旧A仍为3请求/3328 Token，search→details→请求browse被预算拒绝、无最终，旧B未执行；旧窗口保持closed。本次3请求/3296 Token属于独立新窗口，不改写旧结果。两次单样本不能推出稳定提升、准确率或性能增益。

## 展示与交付

从已审核公开JSON离线导入最新足迹：

```powershell
$env:PYTHONPATH='backend'
.venv/Scripts/python.exe scripts/prepare_live_demo.py --final-evidence
powershell -File scripts/demo.ps1 -LiveEvidence
# 另一终端，项目根目录
powershell -File scripts/demo.ps1 -Web
```

打开 http://127.0.0.1:5173 → Agent足迹 → 最新成功Live运行，查看完整方向、3请求/2工具、3296 Token及真实顺序。首页新请求仍Mock，导入/浏览只回放保存证据，不再调用Qwen。

[桌面截图](assets/agent007-final-v1-A-1440.png) · [移动截图](assets/agent007-final-v1-A-390.png) · [三分钟演示](INTERNSHIP_DEMO.md) · [分组提交审阅](COMMIT_REVIEW.md) · [本轮实证](VERIFICATION.md#agent007-final-live-20261130)。

用户需要可展示的真实最终交付，而不只是工具日志；本轮取得了受控自主循环的实际终态证据。学到：阶段预算与终态门控在这一次真实请求中按预期工作，但正确引用兴趣仍不构成知识事实证据。无新产品/Java重构/部署；完成后等待用户体验和提交授权。
