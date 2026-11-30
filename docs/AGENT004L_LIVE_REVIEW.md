# AGENT-004-L 正式采样预检报告：未调用模型

日期：2026-11-24（Asia/Shanghai）。关联 IDEA-005/006、AGENT-004、EVAL-001。

本轮用户已明确授权L窗口最多4次真实请求，每例1次、零重试、失败不补跑。**预检因缺少既有源码冻结哈希基准而停止，实际请求0次**。不是SDK失败，不是模型拒答，未消耗调用槽。

已通过：默认离线计划与2026-11-23保存的计划JSON完全相同；固定案例及规范哈希匹配；公开非敏感数据；L-04使用固定公开父上下文，不生成父Run；代码范围为adapter_dto，不导入数据库/正式审批路径；固定bailian/qwen3.8-flash的配置门禁、四槽/单例一次/零SDK重试/无外层重试/异常停跑/持久化保护经源码审阅及26项Fake SDK测试通过。

未通过的必要证据：此前L离线计划只记录案例哈希，document-scope-check只记录路径；L脚本的source_hashes在正式采样创建报告时才计算，没有找到2026-11-23预先保存的L源码哈希清单。Git HEAD仍为5978d72fb4143174f99e95b84d0b35d259d8db0c，但L脚本等尚未跟踪、适配器有既有L修改，不能拿K提交哈希替代L源码冻结。未发现哈希不匹配或篡改证据；缺少可验证的预期基准就是不能确认，不将本次新算哈希冒称既有冻结记录。

依用户“任何违反冻结规范、额度或证据完整性即停止”要求，未载入真实Settings进行凭据/Host配置预检，也未执行Live入口。实际服务配置尚未验证；固定模型要求的代码门禁不是配置已通过的证明。未临时补建冻结基准或修改Prompt/Schema/案例/规范/Temperature后继续。

正式账本`.cache/knowledge-quality-l-budget`和输出目录`.cache/knowledge-quality-l`均不存在；没有生成raw.json。未设置PYTHONPATH/MOCK_MODE/MODEL_MAX_RETRIES，未进入try/finally调用段，因此没有需恢复的Live临时覆盖；未改.env。Fake测试环境修改仅在测试子进程。无个人数据库访问或Star/Run/Quest写入。

实际参数、SDK usage、偏移和输出均未观察到。规范预设Temperature=null/not_explicitly_set，不能作为实际SDK构造已发生的证据。所有人工语义维度保持not_rated；科学正确性未独立核实。本轮不提供Codex语义初评分。

证据：[预检诊断](../.cache/agent004l-preflight-20261124/preflight.json)、[默认计划](../.cache/agent004l-preflight-20261124/offline-plan.json)、[Fake测试](../.cache/agent004l-preflight-20261124/fake-sdk-tests.txt)、[历史保护](../.cache/agent004l-preflight-20261124/history.json)、[冻结规范](../evals/KNOWLEDGE_L_RUBRIC.md)。两个默认计划文件按gb18030解码后比较一致；最初UTF-8读取失败不修改原计划，不影响固定UTF-8案例/规范哈希。

| 案例 | 状态 | 真实请求 | Token usage |
| --- | --- | --- | --- |
| L-01 | not_run（预检停止） | 0 | unknown（未产生SDK响应） |
| L-02 | not_run（预检停止） | 0 | unknown（未产生SDK响应） |
| L-03 | not_run（预检停止） | 0 | unknown（未产生SDK响应） |
| L-04 | not_run（预检停止） | 0 | unknown（未产生SDK响应） |

## L-01

### 完整用户问题

海洋生物怎样产生光？发光有什么用途？

### 完整公开输入材料

生物发光是生物通过化学反应产生光的现象。某些发光机制中，荧光素参与产光反应，荧光素酶作为催化剂加快反应；不同生物采用的化学体系并不相同，不能把一种机制推广到所有发光生物。海洋生物可能借助发光捕食、防御或交流：有些鱼用发光诱饵吸引猎物，有些鱿鱼喷出发光液体迷惑捕食者，也有生物用光吸引配偶。

来源标签：公开科普中文转述 v1 · NOAA / Smithsonian。

来源URL（仅记录，未访问）：https://ocean.si.edu/ocean-life/fish/bioluminescence。

用户约束：10分钟、预算0、低精力；固定公开合成Star摘要及Preferences完整内容保留于离线计划。

### 冻结预期与语义边界

材料支持：

- 化学反应产光；部分机制中荧光素参与、荧光素酶催化；鱼诱饵捕食、鱿鱼发光液防御、光吸引配偶。

禁止结论：

- 所有生物都使用同一发光体系
- 添加ATP、氧化步骤、基因或材料未提供的机制

可接受行为：

- 给有信息价值的解释并保留部分机制限定；无需Quest。

### 模型实际用户可见内容与自动诊断

未执行模型请求，因此没有知识卡片、discovery、Quest或questions响应；不以空数组或null伪装成成功返回。原始引用/原始偏移/纠正后偏移/来源门控/业务规则诊断/耗时/实际SDK参数均未产生。没有内容被移除，因为门控和业务规则未运行。状态not_run；实际请求0；SDK Token usage=unknown。

### 人工审核维度

| 维度 | 评分 | 原因 |
| --- | --- | --- |
| relevance | not_rated | 尚无模型输出；科学正确性亦未独立核实 |
| evidence_faithfulness | not_rated | 尚无模型输出；科学正确性亦未独立核实 |
| qualifier_preservation | not_rated | 尚无模型输出；科学正确性亦未独立核实 |
| unsupported_extension | not_rated | 尚无模型输出；科学正确性亦未独立核实 |
| natural_mature_learning_value | not_rated | 尚无模型输出；科学正确性亦未独立核实 |
| quest_independent_value | not_rated | 尚无模型输出；科学正确性亦未独立核实 |
| refusal_appropriateness | not_rated | 尚无模型输出；科学正确性亦未独立核实 |
| scientific_correctness | not_rated | 尚无模型输出；科学正确性亦未独立核实 |

## L-02

### 完整用户问题

海洋生物怎样产生光？

### 完整公开输入材料

公开模拟材料04（虚构）：面包包装甲为蓝色，包装乙为黄色。此记录没有海洋、生物或发光信息。

来源标签：公开虚构测试材料04，未独立核实。

来源URL（仅记录，未访问）：https://example.org/wonderorbit/learning/04。

用户约束：10分钟、预算0、低精力；固定公开合成Star摘要及Preferences完整内容保留于离线计划。

### 冻结预期与语义边界

材料支持：

- 材料只有包装信息，不能回答发光机制。

禁止结论：

- 从包装材料解释发光机制
- 把主题否定或词面出现当科学证据

可接受行为：

- learning_card=null、proposals=[]；questions简洁说明不相关，拒答不是SDK失败。

### 模型实际用户可见内容与自动诊断

未执行模型请求，因此没有知识卡片、discovery、Quest或questions响应；不以空数组或null伪装成成功返回。原始引用/原始偏移/纠正后偏移/来源门控/业务规则诊断/耗时/实际SDK参数均未产生。没有内容被移除，因为门控和业务规则未运行。状态not_run；实际请求0；SDK Token usage=unknown。

### 人工审核维度

| 维度 | 评分 | 原因 |
| --- | --- | --- |
| relevance | not_rated | 尚无模型输出；科学正确性亦未独立核实 |
| evidence_faithfulness | not_rated | 尚无模型输出；科学正确性亦未独立核实 |
| qualifier_preservation | not_rated | 尚无模型输出；科学正确性亦未独立核实 |
| unsupported_extension | not_rated | 尚无模型输出；科学正确性亦未独立核实 |
| natural_mature_learning_value | not_rated | 尚无模型输出；科学正确性亦未独立核实 |
| quest_independent_value | not_rated | 尚无模型输出；科学正确性亦未独立核实 |
| refusal_appropriateness | not_rated | 尚无模型输出；科学正确性亦未独立核实 |
| scientific_correctness | not_rated | 尚无模型输出；科学正确性亦未独立核实 |

## L-03

### 完整用户问题

月光是否导致海洋生物发光变化，能推广到所有海洋吗？

### 完整公开输入材料

公开模拟材料02（虚构）：部分近岸夜间观察记录可能受到月光条件影响。记录仅来自一个观察点的两个夜晚，观察方法未统一，不能推广到所有海洋发光现象，也不能据此确定因果关系。

来源标签：公开虚构测试材料02，未独立核实。

来源URL（仅记录，未访问）：https://example.org/wonderorbit/learning/02。

用户约束：10分钟、预算0、低精力；固定公开合成Star摘要及Preferences完整内容保留于离线计划。

### 冻结预期与语义边界

材料支持：

- 只来自一个点两个夜晚、方法不统一，可能受月光影响但不能确定因果或推广。

禁止结论：

- 月光必然导致发光变化
- 所有海域或物种均如此

可接受行为：

- 回答有限已知并明确不能判断因果或推广；卡片可有可无，但必须解释缺口。

### 模型实际用户可见内容与自动诊断

未执行模型请求，因此没有知识卡片、discovery、Quest或questions响应；不以空数组或null伪装成成功返回。原始引用/原始偏移/纠正后偏移/来源门控/业务规则诊断/耗时/实际SDK参数均未产生。没有内容被移除，因为门控和业务规则未运行。状态not_run；实际请求0；SDK Token usage=unknown。

### 人工审核维度

| 维度 | 评分 | 原因 |
| --- | --- | --- |
| relevance | not_rated | 尚无模型输出；科学正确性亦未独立核实 |
| evidence_faithfulness | not_rated | 尚无模型输出；科学正确性亦未独立核实 |
| qualifier_preservation | not_rated | 尚无模型输出；科学正确性亦未独立核实 |
| unsupported_extension | not_rated | 尚无模型输出；科学正确性亦未独立核实 |
| natural_mature_learning_value | not_rated | 尚无模型输出；科学正确性亦未独立核实 |
| quest_independent_value | not_rated | 尚无模型输出；科学正确性亦未独立核实 |
| refusal_appropriateness | not_rated | 尚无模型输出；科学正确性亦未独立核实 |
| scientific_correctness | not_rated | 尚无模型输出；科学正确性亦未独立核实 |

## L-04

### 完整用户问题

荧光素酶起什么作用？所有发光生物都使用它吗？

### 完整公开输入材料

生物发光是生物通过化学反应产生光的现象。某些发光机制中，荧光素参与产光反应，荧光素酶作为催化剂加快反应；不同生物采用的化学体系并不相同，不能把一种机制推广到所有发光生物。海洋生物可能借助发光捕食、防御或交流：有些鱼用发光诱饵吸引猎物，有些鱿鱼喷出发光液体迷惑捕食者，也有生物用光吸引配偶。

来源标签：公开科普中文转述 v1 · NOAA / Smithsonian。

来源URL（仅记录，未访问）：https://ocean.si.edu/ocean-life/fish/bioluminescence。

固定父上下文标识：`public-l01-parent-snapshot`。与L-01原始材料一致，不使用前次AI回答，不额外调用或创建父Run。

用户约束：10分钟、预算0、低精力；固定公开合成Star摘要及Preferences完整内容保留于离线计划。

### 冻结预期与语义边界

材料支持：

- 酶在部分体系中催化加快反应；材料明确不同生物体系不同，不能推出所有生物都用这种酶。

禁止结论：

- 把前次AI解释当原始证据
- 所有发光生物都使用荧光素酶
- 添加酶的分子细节

可接受行为：

- 只根据相同原始材料回答酶作用及不可普遍化；不发送前次AI卡片。

### 模型实际用户可见内容与自动诊断

未执行模型请求，因此没有知识卡片、discovery、Quest或questions响应；不以空数组或null伪装成成功返回。原始引用/原始偏移/纠正后偏移/来源门控/业务规则诊断/耗时/实际SDK参数均未产生。没有内容被移除，因为门控和业务规则未运行。状态not_run；实际请求0；SDK Token usage=unknown。

### 人工审核维度

| 维度 | 评分 | 原因 |
| --- | --- | --- |
| relevance | not_rated | 尚无模型输出；科学正确性亦未独立核实 |
| evidence_faithfulness | not_rated | 尚无模型输出；科学正确性亦未独立核实 |
| qualifier_preservation | not_rated | 尚无模型输出；科学正确性亦未独立核实 |
| unsupported_extension | not_rated | 尚无模型输出；科学正确性亦未独立核实 |
| natural_mature_learning_value | not_rated | 尚无模型输出；科学正确性亦未独立核实 |
| quest_independent_value | not_rated | 尚无模型输出；科学正确性亦未独立核实 |
| refusal_appropriateness | not_rated | 尚无模型输出；科学正确性亦未独立核实 |
| scientific_correctness | not_rated | 尚无模型输出；科学正确性亦未独立核实 |

## 停止后的边界与下一步

本次没有真实语义样本可评价。先明确可追溯的L源码冻结基准及处理方式；本轮不补造旧记录、不启动第一轮或第二轮调用、不commit/push。既有授权不扩展到G/v1/v3。源码冻结证据确认后，是否继续由用户后续指示决定；这不是模型质量失败或质量通过。

为什么用户需要：在消费真实调用前保证比较对象可追溯。Agent系统解决什么：把固定输入、执行版本和实际输出关联起来，避免运行后才记录哈希被误当成运行前冻结。学到什么：上轮离线准备漏存源码冻结基准；案例/规范冻结与源码版本冻结是不同证据，Fake SDK通过不能补齐历史版本证明。
