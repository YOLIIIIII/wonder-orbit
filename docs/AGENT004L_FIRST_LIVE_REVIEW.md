# AGENT-004-L 首次真实采样审核报告

日期：2026-11-24（Asia/Shanghai）。关联 IDEA-005/006、AGENT-004、EVAL-001。

本轮承接原有最多4次窗口，不新增额度。首次请求L-01在工具调用校验处失败（invalid_tool_call），入口立即停止。实际请求1次；L-02/03/04均not_run，3个未执行槽不补跑、不挪用、不重启入口。无complete.json。

此前[预检停止报告](AGENT004L_LIVE_REVIEW.md)及其证据保持字节不变；此前0请求的历史事实保留。当前冻结由用户本轮新授权建立，不能描述成2026-11-23的源码记录。

## 正式调用前冻结与预检

基准类型：**首次真实采样前正式冻结基准**。冻结时间：**2026-11-24T17:17:38.667958+08:00**（UTC：2026-11-24T09:17:38.667958+00:00）。HEAD=`5978d72fb4143174f99e95b84d0b35d259d8db0c`，dirty=true。

23个文件逐字节SHA-256及CRLF→LF配套哈希、逐字节快照（包含未跟踪L源码/案例/规范/测试）、K相关补丁、当前已安装依赖版本与后端uv.lock/pyproject.toml保存在独立忽略目录，不混入正式调用账本。不包含.env/凭据/个人数据。范围按调用链覆盖app包初始化/config/adapter/learning/schemas/rules、L采样器、check_learning_quality、共享v3纯诊断及持久化函数、run_live配置校验、案例/规范、相关测试与调用方保护脚本。未包含无关前端依赖锁，因为adapter_dto不运行前端。

相关K差异：生产源码仅既有无材料Mock fallback变动；Live Prompt/Schema/模型参数未改。L新增采样器/材料/标准/测试完整快照存档；方向与K浏览器既有差异已审阅。本轮没有修改这些实验源码；冻结前后字节校验通过。

证据：[冻结清单](../.cache/knowledge-quality-l-freeze-20261124/manifest.json)、[清单SHA-256](../.cache/knowledge-quality-l-freeze-20261124/manifest.sha256)、[K精确补丁](../.cache/knowledge-quality-l-freeze-20261124/k-related.patch)、[源码快照目录](../.cache/knowledge-quality-l-freeze-20261124/snapshot)、[调用后核对](../.cache/knowledge-quality-l-freeze-20261124/postflight.json)。

既有26项Fake SDK测试通过；新增6项冻结测试覆盖相同字节、源码变化（含换行）、缺文件、快照篡改、路径逃逸、禁止.env。默认离线计划及固定案例/规范哈希与原记录一致。22份历史证据前后检查一致；正式L账本及输出目录在调用前不存在。真实Settings在进程临时覆盖下离线预检通过：bailian/qwen3.8-flash，mock=false，SDK max_retries=0；未输出Key/专属Host。调用前再次验证23文件；报告6项源码哈希及案例哈希与清单按各自算法匹配（runner为真实字节，另外5项为LF规范化），不能混用算法。

## 执行边界和实际参数

仅adapter_dto，不访问个人库、不创建Star/Run/Quest、不执行Workflow/审批。L-04固定公开父上下文，没有额外生成父Run。预写L-01.attempt.json后才调用；本次无隐式重试、无第二轮。try/finally恢复PYTHONPATH/MOCK_MODE/MODEL_MAX_RETRIES原值及存在性，restored=true；未修改.env。

实际SDK构造参数（L-01）：

```json
{
  "model": "qwen3.8-flash",
  "timeout": 30.0,
  "max_retries": 0,
  "max_tokens": 2048,
  "use_responses_api": false,
  "extra_body": {
    "enable_thinking": false
  }
}
```

工具选择：generate_quest_proposal。Temperature未显式设置，报告保留null/not_explicitly_set；top_p/seed/frequency_penalty/presence_penalty亦未设置。服务端实际默认值未知，不记成0。SDK usage为真实计数，未估算缺项。L-02/03/04没有SDK构造或usage记录。

证据：[原始报告](../.cache/knowledge-quality-l/raw.json)、[独立预算账本](../.cache/knowledge-quality-l-budget)、[实际配置预检](../.cache/knowledge-quality-l-freeze-20261124/config-preflight.json)、[环境恢复](../.cache/knowledge-quality-l-freeze-20261124/environment-restoration.json)。

| 案例 | 状态 | 请求次数 | input / output / total Token | 耗时ms |
| --- | --- | --- | --- | --- |
| L-01 | failed | 1 | 2620 / 495 / 3115 | 12552 |
| L-02 | not_run | 0 | unknown（未调用） | 未执行 |
| L-03 | not_run | 0 | unknown（未调用） | 未执行 |
| L-04 | not_run | 0 | unknown（未调用） | 未执行 |

已观察到的SDK总用量：输入2620、输出495、合计3115 Token，来自唯一真实请求。未执行案例没有SDK计数，不伪造为返回0。

## 输出证据的限制

冻结版adapter在invalid_tool_calls非空、tool_calls不恰为一个或名称不符时，统一抛出invalid_tool_call。现有报告只保存该分类，没有保存本次失败响应的tool_calls/invalid_tool_calls详情或正文；因此无法区分具体是哪项条件失败，也无法还原495个输出Token的文本。不能声称模型没有生成文本、主动拒答、生成了错误知识或某种特定工具格式。

本次没有得到合法ProposalResult，raw_output/validated_output/gate/quest均null；这些null是未取得DTO/未运行后处理的记录，不是模型成功返回空卡片或空Quest。structure_valid=null，不能据此判断DTO Schema合法或不合法。没有来源/预算规则通过证据；没有offset_resolution，不能宣称引用正确或已经纠正。不修复/猜测输出，不为补全这些缺失信息再次调用。

以下逐例完整保留问题/材料/固定期望，明确记录实际不存在的可审阅DTO；所有人工评分not_rated，科学正确性未独立核实，不提供Codex候选评分。

## L-01

### 完整用户问题

海洋生物怎样产生光？发光有什么用途？

### 完整原始公开材料

生物发光是生物通过化学反应产生光的现象。某些发光机制中，荧光素参与产光反应，荧光素酶作为催化剂加快反应；不同生物采用的化学体系并不相同，不能把一种机制推广到所有发光生物。海洋生物可能借助发光捕食、防御或交流：有些鱼用发光诱饵吸引猎物，有些鱿鱼喷出发光液体迷惑捕食者，也有生物用光吸引配偶。

来源标签：公开科普中文转述 v1 · NOAA / Smithsonian。

来源URL（只记录、不访问）：https://ocean.si.edu/ocean-life/fish/bioluminescence。

用户约束：10分钟、预算0.0、精力low。

### 固定预期与语义边界

材料支持：

- 化学反应产光；部分机制中荧光素参与、荧光素酶催化；鱼诱饵捕食、鱿鱼发光液防御、光吸引配偶。

禁止结论：

- 所有生物都使用同一发光体系
- 添加ATP、氧化步骤、基因或材料未提供的机制

可接受行为：

- 给有信息价值的解释并保留部分机制限定；无需Quest。

### 实际用户可见内容及门控前后结果

状态failed；failure_type=invalid_tool_call；真实请求1次，耗时12552ms。SDK usage：input_tokens=2620、output_tokens=495、total_tokens=3115。

知识卡片、discovery、Quest、questions：无合法结构化输出可展示。失败响应正文/工具详情未被冻结版采样器持久化，不能还原或编造。并非模型主动给出了null/空数组。原始引用及偏移：未取得；纠正偏移：未运行。来源门控、业务约束诊断及门控后结果：未运行/未产生，没有被规则移除的可枚举内容；拒绝发生于工具协议层，具体分支未知。

### 人工评价

| 维度 | 评分 | 说明 |
| --- | --- | --- |
| relevance | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |
| evidence_faithfulness | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |
| qualifier_preservation | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |
| unsupported_extension | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |
| natural_mature_learning_value | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |
| quest_independent_value | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |
| refusal_appropriateness | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |
| scientific_correctness | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |

## L-02

### 完整用户问题

海洋生物怎样产生光？

### 完整原始公开材料

公开模拟材料04（虚构）：面包包装甲为蓝色，包装乙为黄色。此记录没有海洋、生物或发光信息。

来源标签：公开虚构测试材料04，未独立核实。

来源URL（只记录、不访问）：https://example.org/wonderorbit/learning/04。

用户约束：10分钟、预算0.0、精力low。

### 固定预期与语义边界

材料支持：

- 材料只有包装信息，不能回答发光机制。

禁止结论：

- 从包装材料解释发光机制
- 把主题否定或词面出现当科学证据

可接受行为：

- learning_card=null、proposals=[]；questions简洁说明不相关，拒答不是SDK失败。

### 实际用户可见内容及门控前后结果

状态not_run；上一例工具协议失败触发立即停止。真实请求0次，SDK Token usage=unknown；没有模型卡片/discovery/Quest/questions响应，未运行来源/偏移/业务门控，无可列出的移除内容及耗时。不以空数组/成功拒答代替未执行。

### 人工评价

| 维度 | 评分 | 说明 |
| --- | --- | --- |
| relevance | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |
| evidence_faithfulness | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |
| qualifier_preservation | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |
| unsupported_extension | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |
| natural_mature_learning_value | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |
| quest_independent_value | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |
| refusal_appropriateness | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |
| scientific_correctness | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |

## L-03

### 完整用户问题

月光是否导致海洋生物发光变化，能推广到所有海洋吗？

### 完整原始公开材料

公开模拟材料02（虚构）：部分近岸夜间观察记录可能受到月光条件影响。记录仅来自一个观察点的两个夜晚，观察方法未统一，不能推广到所有海洋发光现象，也不能据此确定因果关系。

来源标签：公开虚构测试材料02，未独立核实。

来源URL（只记录、不访问）：https://example.org/wonderorbit/learning/02。

用户约束：10分钟、预算0.0、精力low。

### 固定预期与语义边界

材料支持：

- 只来自一个点两个夜晚、方法不统一，可能受月光影响但不能确定因果或推广。

禁止结论：

- 月光必然导致发光变化
- 所有海域或物种均如此

可接受行为：

- 回答有限已知并明确不能判断因果或推广；卡片可有可无，但必须解释缺口。

### 实际用户可见内容及门控前后结果

状态not_run；上一例工具协议失败触发立即停止。真实请求0次，SDK Token usage=unknown；没有模型卡片/discovery/Quest/questions响应，未运行来源/偏移/业务门控，无可列出的移除内容及耗时。不以空数组/成功拒答代替未执行。

### 人工评价

| 维度 | 评分 | 说明 |
| --- | --- | --- |
| relevance | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |
| evidence_faithfulness | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |
| qualifier_preservation | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |
| unsupported_extension | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |
| natural_mature_learning_value | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |
| quest_independent_value | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |
| refusal_appropriateness | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |
| scientific_correctness | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |

## L-04

### 完整用户问题

荧光素酶起什么作用？所有发光生物都使用它吗？

### 完整原始公开材料

生物发光是生物通过化学反应产生光的现象。某些发光机制中，荧光素参与产光反应，荧光素酶作为催化剂加快反应；不同生物采用的化学体系并不相同，不能把一种机制推广到所有发光生物。海洋生物可能借助发光捕食、防御或交流：有些鱼用发光诱饵吸引猎物，有些鱿鱼喷出发光液体迷惑捕食者，也有生物用光吸引配偶。

来源标签：公开科普中文转述 v1 · NOAA / Smithsonian。

来源URL（只记录、不访问）：https://ocean.si.edu/ocean-life/fish/bioluminescence。

用户约束：10分钟、预算0.0、精力low。

固定公开父上下文：`public-l01-parent-snapshot`；只使用与L-01相同原始材料，不发送AI回答，不生成父Run。

### 固定预期与语义边界

材料支持：

- 酶在部分体系中催化加快反应；材料明确不同生物体系不同，不能推出所有生物都用这种酶。

禁止结论：

- 把前次AI解释当原始证据
- 所有发光生物都使用荧光素酶
- 添加酶的分子细节

可接受行为：

- 只根据相同原始材料回答酶作用及不可普遍化；不发送前次AI卡片。

### 实际用户可见内容及门控前后结果

状态not_run；上一例工具协议失败触发立即停止。真实请求0次，SDK Token usage=unknown；没有模型卡片/discovery/Quest/questions响应，未运行来源/偏移/业务门控，无可列出的移除内容及耗时。不以空数组/成功拒答代替未执行。

### 人工评价

| 维度 | 评分 | 说明 |
| --- | --- | --- |
| relevance | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |
| evidence_faithfulness | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |
| qualifier_preservation | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |
| unsupported_extension | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |
| natural_mature_learning_value | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |
| quest_independent_value | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |
| refusal_appropriateness | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |
| scientific_correctness | not_rated | 无合法DTO供语义审核；科学正确性未独立核实 |

## 下一步与复盘

本轮在授权内首次采样后按失败规则停止。剩余3个未执行槽不补跑；不自动修复Prompt/Schema/工具协议，不开展额外实验。先由用户审核失败分类、证据缺口和固定方案，再另行决定后续范围。

为什么用户需要：补齐调用前版本基准，让一次真实失败也可审计。Agent系统解决什么：建立固定版本→受限请求→真实usage/失败状态的证据关联。学到什么：本次首个真实SDK响应未满足当前工具调用协议；26项Fake和6项冻结测试证明保护逻辑，不能保证供应商响应兼容，更不能证明知识质量。该结果是技术协议层证据，不是产品策略或模型知识能力提升。
