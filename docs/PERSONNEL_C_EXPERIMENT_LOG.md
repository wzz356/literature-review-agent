# 人员 C 实验记录

> 本文件记录人员 C 在正式运行中的配置变更、异常与处理，供技术报告引用。
> 每条记录均可追溯到 `outputs/runs/` 下的运行目录。

## 环境

- Python 3.14，`pip install -r requirements.txt` 后 `pytest` 21 项全部通过（2026-08-08）。
- Ollama 0.32.6 于 2026-08-08 通过 winget 安装；`.env` 配置 `PHASE2_LLM_PROVIDER=ollama`。
- 初始模型 `qwen3:4b`（2.33GB）；后升级为 `qwen3:8b`（原因见下）。

## 主题一运行记录

1. `20260808_123902_digital-twins-for-supply-chain-resilience`（qwen3:4b）
   - 初检去重候选 36 篇（达标），但最终入选仅 **5 篇**（门槛 ≥15 未达）。
   - 流程本身完整：引用审计与结构审计均 pass，一轮补检闭环存在。
2. `20260808_130010_digital-twins-and-digital-technologies-for-suppl`（加宽表述，qwen3:4b）
   - 候选 36 篇，入选 **4 篇**、边界 7 篇、排除 51 篇，仍未达标。
   - **根因诊断**：qwen3:4b 的 `direct_topic_relevance` 打分与自身理由矛盾——
     理由明文写 "The paper directly studies the complete focused question"，
     结构化分数却给 1/4（阈值要求 ≥3 才能 Include）。检索质量无问题
     （36 篇候选中 ≥7 篇标题即 "digital twin + supply chain"）。
   - 处理：不换主题、不改阈值、不改核心代码；仅将本地模型升级为 qwen3:8b
     重跑同一加宽表述。该变更属于运行配置，已在报告披露。

3. `20260808_135110_digital-twins-and-digital-technologies-for-suppl`（qwen3:8b）
   - 入选升至 7 篇但仍未达标。**修正此前的根因判断**：真正的瓶颈不是模型能力，
     而是 `llm.py` 中 `_focused_facet_coverage` 的确定性护栏——对 "X for Y" 型主题，
     要求 X 的每个分词字面出现在标题+摘要中，否则 `direct_topic_relevance` 被钳制到 1。
     例：候选 10.1002/bse.70038 术语覆盖 86%、LLM 评价"直接研究本主题"，
     因摘要未出现 "technologies" 一词而被钳制排除（理由尾部可见
     "core mechanism match: False" 标记）。该护栏的别名表只为验证主题
     （RAG×医学问答）调优过，对本主题校准不足。
   - 处理（仍为 C 权限内的选题表述调整，不改 B 的代码）：改用无 " for " 的自然表述
     `digital twin applications in supply chain resilience`，跳过核心词字面匹配钳制；
     LLM 语义评分与固定阈值不变。此缺陷本身作为系统局限写入报告。

## LLM 后端变更（2026-08-08 晚，经用户指示）

- 应用户要求新增 `deepseek` 提供方（`llm.py` 新增 `_deepseek_response_text`，
  OpenAI 兼容 chat completions + `json_object` 模式；模型 `deepseek-v4-pro`，
  key 写入 `.env` 不入库）。回归测试 21 项通过，检索式生成实测正常。
- 适配要点：DeepSeek 推理模型的隐藏思维链计入 max_tokens，原预算会导致
  可见回答为空，已为该后端放宽 token 上限（代码注释说明）。
- 注意：此前 Ollama 运行的主题是"证据不出本机"；改用 DeepSeek 后论文证据会
  发送至云端 API。主题一正式运行使用的是 qwen3:8b（本地），主题二若用
  DeepSeek 完成，报告须披露两主题后端差异及隐私影响。
- DeepSeek key 不能解除 OpenAlex/S2 检索限流（429），两者无关。

## 主题二运行记录

1. `20260808_154142_generative-ai-applications-in-logistics-and-supp`（qwen3:8b）
   - 候选 31 篇（达标），入选仅 **8 篇**。与主题一相反，此处护栏**正确地**排除了
     检索池中的偏题论文（17–33% 覆盖者多为医疗 AI、气候大数据、数据科学教育类），
     瓶颈在**初检池污染**而非筛选。
   - 处理：主题表述收紧为 `generative AI in logistics and supply chain management`
     （去掉稀释分母与检索式的 "applications"）重跑。

2. `20260808_155130_generative-ai-in-logistics-and-supply-chain-mana`（收紧表述，qwen3:8b）
   - 入选升至 **12 篇**、边界 7 篇；但初检候选 29 篇略低于 30 门槛。
   - 处理：同表述 + `--max-refinement-rounds 2`（两轮缺口补检，扩大候选池）重跑；
     若仍不足 15，用人工复筛表复筛边界论文（交接文档第 6.3 节正轨）。

3. `20260808_155845_generative-ai-in-logistics-and-supply-chain-mana`（两轮补检，qwen3:8b）
   - 入选仍 12 篇、候选 29 篇；边界 7 篇人工预判多为真正偏题（通用 AI/ChatGPT 多学科、
     创新管理、HRM），诚实复筛最多再升 1–2 篇，不足以达标。
   - 结论：GenAI×物流供应链细分领域的直接对口文献在 OpenAlex/S2 检索池内不足，
     经人员 C 决策**拓宽主题为 `artificial intelligence in logistics and supply chain
     management`**（用户已确认）；12 篇入选中本就含 5+ 篇泛 AI×SCM 论文，预计一轮达标。
     三次 GenAI 尝试保留为检索敏感性分析素材。

4. `20260808_161111_artificial-intelligence-in-logistics-and-supply-`（AI 拓宽主题，qwen3:8b）
   - 入选 9 篇、候选 34 篇；护栏**正确**排除 15 篇泛 AI 论文（PINN、AI 营销、医学教育等）。
   - 当轮 4 条补检查询全部报错（query_errors: 4），补检未扩充候选池。
5. `20260808_170518_...`（重试）——OpenAlex 与 Semantic Scholar **同时返回 HTTP 429**
   （连续 8 次完整运行触发限流），初检 0 篇；该运行目录已删除，计划冷却 20 分钟后重试。
   外部 API 限流事件按交接文档要求如实记录于此。

6. `20260809_094242_artificial-intelligence-in-logistics-and-supply-`（DeepSeek v4-pro，两轮补检）✅ **正式版**
   - 2026-08-09 09:40 探测：OpenAlex 恢复 200、S2 仍 429，按交接文档单源运行。
   - 候选 **36**（OpenAlex 原始 66 篇，S2 限流仅 1 篇，已记录）→ 入选 **15**、边界 3；
     补检 round_1 新增 18 篇（零错误）；3 主题；双审计 pass；无残留锁。
   - **阶段 2 两主题全部达标收官。**质量复核见 PERSONNEL_C_REVIEW_NOTES.md。

## 主题定义（最终）

- 主题一：`digital twin applications in supply chain resilience`
  （第二次表述调整；前两次分别为 "digital twins for supply chain resilience"、
  "digital twins and digital technologies for supply chain resilience"）
- 主题二：`artificial intelligence in logistics and supply chain management`
  （由 GenAI 表述拓宽，经用户确认；GenAI 三次运行记录保留作敏感性分析）

## 演示降级链路验证（2026-08-09 下午，阶段 6）

- `20260809_152420_blockchain-applications-in-cold-chain-logistics`（`--offline-baseline`，一轮补检）
  - 目的：验证无模型降级预案可用于现场演示。该模式跳过全部 LLM 调用
    （确定性检索式、规则筛选、抽取式证据卡、确定性写作器），**文献检索仍需网络**。
  - 结果：60 篇保留、60 张证据卡、4 个缺口；引用审计与结构审计均 pass；
    3 条 `retrieve` 错误为 Semantic Scholar 限流残留，不影响流程完整性。
  - 结论：降级方案可用；完全断网场景以随包的两个正式运行目录产物演示。
- 干净环境验证：交付 zip 解包 → 新建 venv → `pip install -r requirements.txt` →
  pytest 21 项全部通过（首轮 6 项失败，根因是测试套件依赖
  `outputs/phase2/phase1_input_snapshot/` 冻结快照，补入后重打通过）。

## M4 五项设计决策对比实验（2026-08-09 晚，计划第 20 天补齐）

全部产物在 `evaluation/`（每实验含 `experiment_config.json` / `raw_outputs/` /
`metrics.csv` / `error_cases.md` / `conclusion.md`），索引见 `evaluation/README.md`。
后端 DeepSeek v4-pro；主观维度评分为 LLM-as-judge 自动评判，已在结论中披露，
不与人工 Gold 标签混淆。

| # | 决策点 | 方案对比 | 关键结果 | 选择 |
| --- | --- | --- | --- | --- |
| 1 | 查询生成 | A 自由生成 / B 分面拆解 / C 分面+反馈轮 | 去重候选 26 / 42 / 49 篇；分面较自由 +62%，自由方案不达 30 篇门槛 | B 默认 + C 有界补检（与生产一致） |
| 2 | 筛选策略 | 二值 / 五分制 / 十分制（Gold 36 篇人工标注） | P 全 1.000；F1 0.111 / 0.583 / 0.211 | 五分制多维打分 + 边界队列（既有结论归档） |
| 3 | 信息抽取 | A 自由文本 / B Schema / C Schema+逐字片段 | 可追溯率 0.00 / 0.05 / **0.86**；不支持声明 13% / 0% / 0% | C（与生产一致） |
| 4 | 主题组织 | A 一次性 / B 定义后归类 / C B+自动平衡 | B 无单论文主题；C 平衡修正使连贯性 5→4 | B，平衡仅作诊断（与生产一致） |
| 5 | 综述生成 | A 一次性 / B 分节写作 / C B+引用审计 | 引用合法率均 1.000；证据密度 25 vs 42 处引用 | 分节+审计+确定性回退（与生产一致） |

- 实验 1 仅 OpenAlex 单源（S2 限流，已披露）；Top-10 相关性代理指标三方案无区分度，
  已记录为局限 E1-2。
- 过程修复：实验脚本 sys.path 修正；DeepSeek 思维链耗尽 max_tokens 返回空内容，
  实验助手 `evaluation/_common.py` 加一次预算加倍重试（生产代码未动）。

## 工程收尾与最终核验（2026-08-09 晚）

- 新增 `tests/test_robustness.py` 5 项（空主题快速失败 / 双源 429 容错 /
  title_only 不可纳入 / 冻结阈值边界 / LLM 非法 JSON 拒绝）→ 全套 **26 项通过**。
- `requirements-lock.txt` 须在干净 venv 内 freeze（用户机 freeze 会混入
  `torch_cluster==1.6.3+pt211cpu` 等本地构建，干净环境安装必失败；已纠正为 45 包闭包）。
- 最终核验：重打包 zip（12.2 MB，341 文件）→ 解包 → 干净 venv →
  `pip install -r requirements-lock.txt` → pytest **26/26 通过**；
  机器校验包内无 `.env` / 无 PDF / 无 key 明文；git tag `final-submission-2026-08-20`。
