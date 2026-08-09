# 人员 C 综述质量复核表

> 依据交接文档第 5、6.2 节逐项复核。问题只记录、不手改产物；
> 本表作为报告的质量控制说明引用。

## 主题一：digital twin applications in supply chain resilience
运行目录：`outputs/runs/20260808_151231_digital-twin-applications-in-supply-chain-resili/`

### 审计与数量门槛

| 检查项 | 结果 |
| --- | --- |
| 初检去重候选 ≥30 | ✅ 31 |
| 最终入选 ≥15 | ✅ 21 |
| 活跃主题 3–6 个 | ✅ 5 |
| citation_audit.pass | ✅ true |
| review_quality_audit.pass | ✅ true |
| 补检闭环证据 | ✅ supplemental_*_round_1 齐全 |
| 残留 .phase2_run.lock | ✅ 无 |

### 阅读复核发现的问题（质量控制记录）

1. **证据句抽取噪声**：个别引用句截断不完整，如 "(X."、"2020) pointing to..."、
   "3.3.2 Supply chain model structure" 残留小节号，影响综述可读性（P011、P001、P008）。
2. **可疑入选**：P014 为医疗健康数字孪生（CVD 方向），与供应链韧性主题不符，
   属于筛选假阳性，已在"应用情境"主题中造成证据薄弱。
3. **薄弱主题**："Application contexts and task adaptation"（2 篇）与
   "Safety, privacy, and governance"（2 篇）证据不足，综述已如实标注
   "not enough complete result statements"，未强行综写——符合系统的保守写作策略。
4. **主题归类牵强**：P018（港口数字孪生节能）归入"安全、隐私与治理"主题，
   语义上更接近应用情境。
5. 引言界定范围清晰，结论只提出证据支持的研究议程，无虚构断言；参考文献完整。

## 主题二：artificial intelligence in logistics and supply chain management
运行目录：`outputs/runs/20260809_094242_artificial-intelligence-in-logistics-and-supply-/`
后端：DeepSeek deepseek-v4-pro（与主题一的本地 qwen3:8b 不同，报告须披露）

### 审计与数量门槛

| 检查项 | 结果 |
| --- | --- |
| 初检去重候选 ≥30 | ✅ 36（OpenAlex 单源为主：原始 66 篇；S2 限流仅返回 1 篇，已记录于 run_state） |
| 最终入选 ≥15 | ✅ 15 |
| 活跃主题 3–6 个 | ✅ 3（分布 8/4/3） |
| citation_audit.pass | ✅ true |
| review_quality_audit.pass | ✅ true |
| 补检闭环证据 | ✅ round_1 新增 18 篇候选（query_errors: 0） |
| 残留 .phase2_run.lock | ✅ 无 |

### 阅读复核发现的问题（质量控制记录）

1. **证据来源偏摘要级**：入选论文以摘要级证据为主（全池 36 摘要 / 12 全文 / 6 不可用），
   "Application contexts" 主题 4 篇全部被系统标注为证据不完整，该主题仅 1 条可追踪
   引句——薄弱但如实标注，未强行综写。
2. **弱证据句**：P009 引句 "AI was introduced to develop... thinking machines" 过于笼统，
   信息价值低（抽取式基线的固有局限）。
3. 主题分布 8/4/3 偏斜于"研究方法与证据基础"，与主题一的 5 主题形成结构差异，
   可在报告中作两主题对比分析。
4. 综述 1108 词（主题一为 1783 词），篇幅差异反映证据密度差异；引言、结论
   均无虚构断言，参考文献完整。

### 两主题对比要点（供报告）

| 维度 | 主题一（数字孪生） | 主题二（AI×物流供应链） |
| --- | --- | --- |
| LLM 后端 | 本地 qwen3:8b | DeepSeek v4-pro（云端） |
| 候选 / 入选 | 31 / 21 | 36 / 15 |
| 主题数 | 5 | 3 |
| 综述篇幅 | 1783 词 | 1108 词 |
| 主要故障模式 | 护栏字面钳制误杀（表述敏感） | 检索池污染 + 双 API 429 限流 |
