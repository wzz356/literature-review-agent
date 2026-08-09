# 人员 C 交接与使用说明

## 1. 交接结论与边界

人员 B 已完成可运行的文献综述核心业务流程：对于任意新的研究主题，系统能够从
检索开始，自动完成筛选、证据卡抽取、主题组织、综述初稿、引用审计和一轮补检闭环。
当前唯一受支持的运行入口是项目根目录的 `phase2_cli.py`。

人员 C 不需要重写这些核心节点。C 的任务是把可运行系统转化为课程可提交、可答辩的
成果：选择正式主题、进行人工评估、整理实验与技术报告、制作演示和最终打包。不要把
模型自动输出当作人工 Gold 标注，也不要手工修改运行目录里的 JSON 来“修正”结果；
所有结论应有原始运行目录或人工标注表可追溯。

已完成的端到端验证主题为：

`retrieval-augmented generation for medical question answering`

它使用 8 组检索式完成初检（36 篇去重候选），经一轮缺口补检后保留 15 篇文献、形成
3 个主题；综述的 36 处正文引用均有效，章节结构审计通过。该验证结果位于：

`outputs/runs/validation_rag_medical_deliverable/`

Semantic Scholar 在该次运行中曾返回 HTTP 429 限流；OpenAlex 仍提供了足够候选，且
限流信息已写入 `phase2_run_state.json`，并不代表流程失败。正式实验必须如实记录此类
外部 API 情况。

## 2. 项目结构

```text
phase2_cli.py                         # 唯一命令行入口
export_review_docx.py                 # 综述 Markdown → Word 导出工具（C 增补）
src/phase2/
  intake.py                            # 新主题检索式、双源初检、确定性筛选降级
  retrieval.py                         # OpenAlex 补检与元数据恢复
  pdf.py                               # OA PDF 下载、解析、分块与摘要降级
  extraction.py                        # Evidence Card 抽取
  themes.py                            # 主题发现、论文归类、主题综合
  gaps.py                              # 覆盖缺口诊断与补检式生成
  review.py                            # 主题式综述、参考文献与双重审计
  workflow.py                          # LangGraph 节点、条件循环、运行锁
  llm.py                               # 可选 Ollama/OpenAI 结构化适配器
  calibration.py                       # 人工 Gold 评估（供 C 使用）
  manual_review.py                     # 人工复筛表校验（供 C 使用）
prompts/                               # 当前版本的结构化提示词
evaluation/                            # M4 五项设计决策对比实验（C 增补，五件套规范）
outputs/runs/<运行目录>/               # 每个新主题独立、可复现实验单元
docs/PERSONNEL_B_GENERIC_WORKFLOW.md   # B 的实现边界和技术选择
docs/phase2_decision_log.md            # 可写入报告的设计决策依据
requirements-lock.txt                  # 干净 venv 依赖闭包（45 个固定版本，复现用）
```

`outputs/phase2/phase1_input_snapshot/` 是历史校准样本的冻结输入，不是新主题的
运行入口；请保留它。旧的 `main.py` 与不再被引用的 V1 提示词已移除，避免出现两个
互相矛盾的入口。

## 3. 环境配置与首次检查

在项目根目录执行：

```powershell
pip install -r requirements.txt
python -m pytest -q
```

推荐使用本机 Ollama，论文证据不会因模型调用被发送给外部服务。安装并启动 Ollama 后：

```powershell
ollama pull qwen3:8b
```

在 `.env` 写入（`.env` 不应提交）：

```dotenv
PHASE2_LLM_PROVIDER=ollama
PHASE2_OLLAMA_MODEL=qwen3:8b
PHASE2_OLLAMA_BASE_URL=http://127.0.0.1:11434
```

人员 C 增补的第三个后端为 DeepSeek（云端，OpenAI 兼容）：

```dotenv
PHASE2_LLM_PROVIDER=deepseek
DEEPSEEK_API_KEY=<自行申请>
DEEPSEEK_MODEL=deepseek-v4-pro
```

注意：DeepSeek 后端会将证据文本发送至云端，正式对比实验须在报告中披露后端差异；
其推理模型的隐藏思维链计入 max_tokens，代码已对该后端放宽上限。OpenAI 仍是可选
后端（`PHASE2_LLM_PROVIDER=openai` + `OPENAI_API_KEY`）。当前测试基线为 **29 项**
（21 项原有 + 5 项鲁棒性场景 + 3 项 Word 导出）。

如果没有任何模型服务可用，不要中断演示准备；使用 `--offline-baseline`
即可得到确定性、可审计的基线结果（跳过全部 LLM 调用，但文献检索仍需网络）。

## 4. 运行一个新主题

完整自动模式：

```powershell
python phase2_cli.py --topic "large language models for scientific literature screening" --run
```

系统默认执行一轮补检并尝试获取开放获取 PDF。终端最后会打印本次的唯一产物路径，
例如：

```text
outputs/runs/20260807_143000_large-language-models-for-scientific-literature/
```

完全不依赖模型服务的基线：

```powershell
python phase2_cli.py --topic "large language models for scientific literature screening" --run --offline-baseline
```

用于调试、不执行补检的快速运行：

```powershell
python phase2_cli.py --topic "你的研究主题" --run --max-refinement-rounds 0
```

正式展示和报告使用前两种命令之一；快速运行不应作为“已实现补检闭环”的证据。可在
一次正式运行时加入 `--llm-evidence`、`--llm-themes` 或 `--llm-review` 做对比实验，
但默认的可追溯写作器更稳定。模型综述候选会经过同样的引文与结构审计，失败时会自动
回退到确定性综述。

## 5. 如何读取一次运行结果

| 文件 | 内容 | C 应检查什么 |
| --- | --- | --- |
| `initial_queries.json` | 6–8 组检索式及其意图 | 查询是否覆盖核心概念、方法、场景和评估面向 |
| `initial_retrieval.json` | 初检的元数据和来源/查询溯源 | 去重候选是否不少于 30 篇；不足时记录原因并重跑或调整主题 |
| `phase2_run_state.json` | LangGraph 状态、节点事件、错误和最终入选集 | `selected_papers` 是否不少于 15；检查外部限流等事件 |
| `fulltext_records.json` | PDF、摘要或不可用的证据来源 | 不把摘要级证据写成全文实证 |
| `screening_v2_reassessments.json` | 相关性分数、理由与最终筛选结果 | 抽查边界论文的理由是否合理 |
| `evidence_cards.json` | 研究问题、方法、发现、局限和支持片段 | 支持片段是否真的来自原文/摘要 |
| `themes.json`、`paper_theme_assignments.json`、`theme_synthesis.json` | 主题定义、归类与主题内综合 | 有 3–6 个活跃主题，且每篇入选论文均被归类 |
| `coverage_gaps.json`、`supplemental_*_round_1.*` | 缺口诊断、补检式和补检结果 | 确认至少有一轮“发现缺口→补检→重筛”证据 |
| `review_outline.json`、`review_v1.md`、`references.bib` | 大纲、综述与参考文献 | 综述按主题讨论而非逐篇罗列，参考文献完整 |
| `citation_audit.json`、`review_quality_audit.json` | 正文引文与章节结构检查 | 两个文件的 `pass` 必须为 `true` |
| `phase2_workflow.mmd` | 本次实际使用的 LangGraph Mermaid 图 | 报告架构图的可追溯来源 |

每个运行目录都带锁，运行完成后不应存在 `.phase2_run.lock`。若存在，说明上一次
运行被异常中断；先确认没有同一目录的进程，再改用新的 `--output-dir` 或新的默认运行
目录，避免覆盖可交付结果。

## 6. 人员 C 的推荐工作顺序

### 第一步：确定两个正式主题并运行

选择范围清晰、可检索、彼此不同的两个主题。对每个主题都运行一次完整自动模式，保留
终端日志和完整运行目录。若初检不足 30 篇或最终入选不足 15 篇，先检查
`initial_queries.json` 和筛选理由，必要时换成更宽的表达后重新运行；不要通过复制论文
凑数量。

### 第二步：复核综述质量并选择最终版本

逐项检查第 5 节的审计文件，并阅读 `review_v1.md`：引言应界定范围，主题节应综合多篇
文献并比较方法/发现，结论只能提出证据支持的研究议程。对明显不通顺、证据不足或主题
过薄的部分，记录在复核表中；可将该记录作为报告的质量控制说明，而不是无痕手改。

### 第三步：完成人工 Gold Standard 与评估

这部分尚未由 B 完成，是 C 的明确任务。冻结历史样本可用下列命令生成：

```powershell
python phase2_cli.py --prepare-gold --sample-size 36
```

在生成的 `outputs/phase2/screening_gold.csv` 中，由至少一名人工标注者填写
`human_label`（只能是 `include`、`exclude` 或 `borderline`）、`human_reason` 和
`notes`。填完全部行后执行：

```powershell
python phase2_cli.py --evaluate-gold
```

结果写入 `screening_strategy_metrics.json`，含三种策略的 Precision、Recall、F1、混淆
矩阵及 FP/FN 案例。报告中必须说明 `borderline` 在二分类指标里按非 Include 处理，且
不要把模型决定伪装成人工标签。

若要人工复筛一次新主题运行中的边界论文，可复制该运行目录的
`screening_v2_reassessments.json` 内容到符合字段要求的 CSV，再用：

```powershell
python phase2_cli.py --topic "同一主题" --manual-rescreen-csv "已完成的复筛表.csv" --run
```

CSV 中已填写的行需要包括 `paper_id`、三项分数、`screening_decision`、
`evidence_source` 和可选理由；程序会校验手填决定是否与固定阈值一致。

### 第四步：写技术报告与答辩材料

报告的系统架构可依据 `phase2_workflow.mmd` 绘制；设计决策可依据
`phase2_decision_log.md`，不要只罗列模块。至少展示：检索式、候选/入选统计、主题矩阵、
一轮补检、综述节选、引用审计和两种主题的结果差异。附录放入完整综述、参考文献、
Gold 表和指标 JSON 的摘录。

### 第五步：演示与打包

演示前在一台干净环境中执行依赖安装、模型检查、一个完整新主题命令和测试命令。若现场
网络或 Ollama 不稳定，准备已验证运行目录和 `--offline-baseline` 命令作为降级方案。
提交包中不要包含 `.env`、API Key 或不必要的调试运行目录。

## 7. 已知限制和处理原则

- 学术 API 可能限流或返回缺失摘要。系统会记录事件并通过另一来源/摘要降级继续；C 应在报告中如实说明，而不是隐瞒。
- 自动筛选与自动主题不是人工真值。Gold Standard 和错误分析属于 C 的评估工作。
- 默认综述刻意优先可追溯和引用正确性；它不会在证据不足时补写“看似合理”的结论。若做 LLM 写作对比，应保留候选稿和审计结果。
- `outputs/runs/` 中的每个目录是一份独立实验记录。保留两个正式主题及验证样例，清理其他调试结果前先确认不再被报告引用。

## 8. 交付前最小清单

> 以下由人员 C 于 2026-08-09 逐项核验勾选；证据见
> `PERSONNEL_C_WORKLOG_20260808.md` 与 `PERSONNEL_C_EXPERIMENT_LOG.md`。

- [x] 两个不同主题均有完整独立运行目录。
  （`20260808_151231_digital-twin-...`、`20260809_094242_artificial-intelligence-...`）
- [x] 每个主题初检候选不少于 30 篇、最终入选不少于 15 篇，或在报告中明确说明无法满足的原因与处理。
  （31/21 与 36/15，均达标）
- [x] 每个主题都有主题矩阵、综述、参考文献、补检文件和两个通过的审计文件。
- [x] Gold CSV 已由人工完整填写，指标 JSON 已生成并解释。
  （36 篇：17I/13E/6B；`screening_strategy_metrics.json`，技术报告第 5 章）
- [x] 报告引用了实际产物和设计决策，而非未验证的功能声明。
  （`docs/技术报告.md`，引用 B1–B12 与各运行目录产物）
- [x] 演示命令、依赖说明、离线降级方案和无密钥打包均已检查。
  （干净 venv + requirements-lock.txt 安装后 29 项测试全部通过；`--offline-baseline` 实测；
  最终 zip 机器校验无 `.env`/密钥/PDF；git tag `final-submission-2026-08-20`）

## 9. 对照《逐日实施计划》的差距与收尾计划（人员 C，2026-08-09 增补）

> 对照桌面《文献综述Agent学习与开发逐日计划.md》全量清单的核验结论：
> §1.1 必须实现 20 条与 M1/M2/M3/M5 里程碑已全部满足（M5 提前 7 天）。
> 以下为差距项与收尾计划，执行进度记录于 `PERSONNEL_C_WORKLOG_20260808.md` 第 8/9 节。
>
> **收尾已于 2026-08-09 晚全部完成**：G1–G4、G6 已执行（见下表），
> G5 为记录在案的不做决策；最终包 `dist/literature-review-agent-personnel-c.zip`
> 经干净 venv + lock 文件安装 + pytest 26/26 复验，git tag `final-submission-2026-08-20`。

### 差距项

| # | 条目 | 计划截止 | 状态 |
| --- | --- | --- | --- |
| G1 | M4 五项设计决策对比实验：仅完成实验 2（筛选三策略）；实验 1（查询生成 A/B/C）、3（抽取三方案）、4（主题组织三方案）、5（综述生成三方案）未做 | 8/13 | ✅ **已完成**（08-09）：五项实验齐备于 `evaluation/`（五件套规范），结论均支持生产设计 |
| G2 | 技术报告需补"五项设计决策"章节（候选方案/最终方案/选择原因/验证方法/结果/错误案例/局限） | 8/17 | ✅ **已完成**（08-09）：技术报告第 6 章 + 答辩材料 Q7 |
| G3 | README 补全（已知局限/常见错误/测试命令/缓存演示模式）、`requirements-lock.txt`、git 初始化与每日提交 | 8/18 | ✅ **已完成**（08-09）：README 全量重写、45 包干净 lock、git 5 个结构化提交 |
| G4 | 鲁棒性场景测试（计划 20 项；挑选空主题、429、无摘要、非法 JSON、补检无新增等关键场景） | 8/18 | ✅ **已完成**（08-09）：`tests/test_robustness.py` 5 项，全套 26 项通过 |
| G5 | arXiv 领域路由、Streamlit 界面、SQLite 缓存/断点恢复 | — | **决策为不做**：§1.1 仅强制双数据源与"界面或 CLI"；记录在案 |
| G6 | 最终提交核验（第 27 天清单、重打包、git tag） | 8/20 | ✅ **已完成**（08-09）：第 27 天清单全绿、zip 重打并干净环境复验、tag `final-submission-2026-08-20` |

### 收尾执行顺序（全部完成，2026-08-09）

1. **S1 = G1 之实验 3/4/5**（抽取/主题组织/综述生成）：✅ 复用冻结证据卡与
   综合矩阵做离线 A/B/C 对比（DeepSeek 后端），五件套齐备于 `evaluation/`。
2. **S2 = G1 之实验 1**（查询生成）：✅ OpenAlex 小规模实测三方案
   （自由 26 篇 / 分面 42 篇 / 反馈 49 篇），版本化 Prompt 入 `prompts/`。
3. **S3 = G2**：✅ 技术报告新增第 6 章（五项实验），原 6/7 章重编号并修正
   交叉引用；答辩材料新增 Q7。
4. **S4 = G3+G4**：✅ git 初始化与结构化提交、README 全量重写、
   干净 venv 依赖闭包 lock（45 包）、鲁棒性测试 5 项（全套 26 项通过）。
5. **S5 = G6**：✅ 最终 zip 重打（12.2 MB，341 文件，无密钥/无 PDF）、
   干净环境复验（lock 安装 + pytest 26/26）、第 27 天核验清单全绿、
   git tag `final-submission-2026-08-20`。
