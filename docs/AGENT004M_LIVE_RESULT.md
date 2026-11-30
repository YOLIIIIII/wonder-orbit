# M-01 正式单次诊断结果

2026-11-29，最多1次、零重试。实际1次，协议与结构成功；不推断L-01根因。

完整实际公开DTO（原样，不作事实背书）：

```json
{
  "learning_card": {
    "evidence_quote": "某些发光机制中，荧光素参与产光反应，荧光素酶作为催化剂加快反应；不同生物采用的化学体系并不相同，不能把一种机制推广到所有发光生物。",
    "quote_start": 24,
    "quote_end": 85,
    "takeaway": "这次你提供的材料称：发光是化学反应产生的——荧光素是参与反应的底物，荧光素酶只是催化剂，加快反应而不被消耗，所以生物可以反复发光而不用一次性用完原料。更关键的是材料强调不同生物用的化学体系并不相同，因此“荧光素/荧光素酶”只是其中一类机制，不能当成所有发光生物的通用解释。用途上材料列了三类：捕食（有些鱼用发光诱饵吸引猎物）、防御（有些鱿鱼喷出发光液体迷惑捕食者）、交流（有生物用光吸引配偶）。",
    "interest_relevance": "直接回答你的两个问题：光是怎么产生的，以及海洋生物用它做什么；也回应了你原本想弄清“观察记录能说明什么”——看到某种鱼发光，只能说明它此刻在用光做某事，不能推出它用的是哪种化学物质。",
    "follow_up_question": "如果两种发光生物的化学体系不同，人们通常要靠什么证据才能判断它们是不是同一套机制？",
    "uncertainties": [
      "材料没有给出各类发光生物的具体名称或数量",
      "没有说明除荧光素/荧光素酶之外的其他化学体系是什么",
      "转述来源标注为公开科普，未独立核实"
    ],
    "source_kind": "user_supplied_unverified",
    "source_label": "公开科普中文转述 v1 · NOAA / Smithsonian",
    "source_url": "https://ocean.si.edu/ocean-life/fish/bioluminescence",
    "discovery": {
      "question": "如果一条鱼靠“发光诱饵”吸引猎物、一只鱿鱼靠“喷发光液体”躲避捕食者，两者发出的光在功能上的核心差别是什么？",
      "reveal": "材料里两者的方向相反：诱饵是把光当作引力的信号，主动把别的生物召到自己身边；喷发光液体是把光当作干扰手段，制造混乱让捕食者失去目标。同一个物理现象（发光），一个是“让你过来”，一个是“让你看不清我”。"
    }
  },
  "proposals": [],
  "questions": []
}
```

自动检查（只读，未走Workflow或审批）：

```json
{
  "structure_valid": true,
  "protocol_conditions": [],
  "offset_resolution": {
    "original_start": 24,
    "original_end": 85,
    "resolved_start": 20,
    "resolved_end": 85,
    "status": "corrected",
    "reason": "unique_exact_match"
  },
  "retained_after_source_gate": true,
  "quests": 0,
  "usage": {
    "input_tokens": 2620,
    "output_tokens": 520,
    "total_tokens": 3140
  },
  "semantic_quality": "not_rated"
}
```

人工审阅提示：输出由“酶是催化剂”推至“所以生物可以反复发光而不用一次性用完原料”，超出给定材料直接支持；不能因引用门控通过就当作科学正确。未代填用户语义评分。

finish_reason=tool_calls，有效调用1、无效0，工具generate_quest_proposal，参数object；2620输入+520输出=3140 Token。

原始公开实验证据：[raw](../.cache/knowledge-diagnostic-m/raw.json)；[独立单槽结果](../.cache/knowledge-diagnostic-m-budget/M-01.result.json)；[调用前冻结](../.cache/knowledge-diagnostic-m-freeze/manifest.json)。原始偏移保留，定位检查不覆盖原响应。任务B随后改变源码，旧冻结仍为调用前快照，不重新冻结/重跑M。

预检：独立窗口不存在；23文件源码/快照/manifest及SDK一致；Fake与L-01 messages/tool_schema/tool_options/构造参数一致；112份L相关文件、G/v1/v3等22份历史证据哈希通过；50项L/M离线测试通过。仅诊断能力是实验新增变量。bailian/qwen3.8-flash、2048 tokens、30秒、零重试、原tool_choice、Temperature未设置。使用原入口 `evals/run_tool_diagnostic_m.py --allow-live --authorization AGENT-004-M:1 --public-materials-only`；进程临时MOCK_MODE=false/MODEL_MAX_RETRIES=0，try/finally恢复，未改.env，未访问业务数据库。M窗口已消耗，不允许补跑。
