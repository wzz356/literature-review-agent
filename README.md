# 文献综述 Agent

输入一个自然语言研究主题，系统自动完成：检索式生成 → OpenAlex / Semantic Scholar
双源检索 → 去重 → 摘要/PDF 证据构建 → 语义筛选（Python 冻结阈值做决定）→
结构化证据卡（支持片段逐字可追溯）→ 3–6 个研究机制主题与归类 → 受源约束的综述
（引用审计 + 结构审计）→ 缺口驱动的有界补检（至多两轮）。

## 架构

LangGraph 状态图，14 类节点 + 1 条条件回边：

```text
parse_topic → generate_queries → retrieve → normalize → deduplicate
  → fetch_fulltext → screen → extract → discover_themes → assign_themes
  → build_synthesis → generate_review → audit_citations → analyze_gaps
      ├─(end)→ 结束
      └─(supplement)→ generate_supplemental_queries → retrieve
```

每次运行的实际图导出为运行目录下的 `phase2_workflow.mmd`。
设计决策见 `docs/phase2_decision_log.md`（B1–B12）；五项核心决策的 A/B/C
对比实验见 `evaluation/`（M4）。

## 环境要求与安装

- Python 3.13+（开发使用 3.14）
- 安装依赖：

```powershell
pip install -r requirements.txt        # 或精确复现：pip install -r requirements-lock.txt
```

## LLM 配置（三选一，写入 `.env`，不要提交）

```dotenv
# 1. 本地 Ollama（证据不出本机，推荐课堂演示）
PHASE2_LLM_PROVIDER=ollama
PHASE2_OLLAMA_MODEL=qwen3:8b
PHASE2_OLLAMA_BASE_URL=http://127.0.0.1:11434

# 2. DeepSeek 云端
PHASE2_LLM_PROVIDER=deepseek
DEEPSEEK_API_KEY=<your_key>

# 3. OpenAI
PHASE2_LLM_PROVIDER=openai
OPENAI_API_KEY=<your_key>
```

可选：`OPENALEX_API_KEY`（提升限流余量）、`UNPAYWALL_EMAIL`（全文解析兜底）。
模板见 `.env.example`。

## 运行

```powershell
# 完整自动模式（默认一轮补检，可 --max-refinement-rounds 2）
python phase2_cli.py --topic "your research topic" --run

# 无模型降级（确定性检索式/规则筛选/抽取式证据卡；文献检索仍需网络）
python phase2_cli.py --topic "your research topic" --run --offline-baseline

# 调试快速运行（不补检）
python phase2_cli.py --topic "your research topic" --run --max-refinement-rounds 0

# 综述导出为 Word（生成 review_v1.docx，可用 -o 指定输出路径）
python export_review_docx.py outputs/runs/<运行目录>/review_v1.md

# 测试
python -m pytest -q
```

## 输出文件

每次运行写入独立目录 `outputs/runs/YYYYMMDD_HHMMSS_<主题>/`：

| 文件 | 内容 |
| --- | --- |
| `initial_queries.json` / `initial_retrieval.json` | 检索式与初检候选（含来源溯源） |
| `screening_v2_reassessments.json` | 三项分数、理由与筛选决定 |
| `evidence_cards.json` | 证据卡与逐字支持片段 |
| `themes.json` / `paper_theme_assignments.*` / `theme_synthesis.json` | 主题定义、归类与综合 |
| `coverage_gaps.json` / `supplemental_*_round_*.*` | 缺口诊断与补检证据 |
| `review_v1.md` / `references.bib` | 综述与参考文献 |
| `review_v1.docx` | 综述的 Word 版本（由 `export_review_docx.py` 生成，供提交/编辑） |
| `citation_audit.json` / `review_quality_audit.json` | 双重审计（pass=true 才可交付） |
| `phase2_run_state.json` | 节点事件、错误与最终入选集 |

## 缓存/降级演示模式

现场网络或模型不稳定时，按三级降级：

1. 完整实时运行（正常命令）；
2. `--offline-baseline`：跳过全部 LLM 调用，检索仍需网络；
3. 完全离线：直接展示 `outputs/runs/` 中已验证运行目录的产物。

## 已知局限

- 筛选护栏对 "X for Y" 型主题表述敏感（字面分词钳制，详见技术报告 6.1 节）；
  选题建议使用自然表述。
- 结果质量依赖检索池的主题密度；细分领域文献不足时入选数可能不达标。
- 学术 API 存在 IP 级限流；限流事件会写入运行状态，系统按单源降级继续。
- 证据以摘要级为主时，综述会显式标注证据限制而非补写结论。
- 无 SQLite 断点恢复：每次运行是独立目录，中断后用新目录重跑。

## 常见错误

| 现象 | 处理 |
| --- | --- |
| `Missing OPENAI_API_KEY` / `DEEPSEEK_API_KEY` | 检查 `.env` 的 `PHASE2_LLM_PROVIDER` 与对应 key |
| `Unable to reach the local Ollama server` | 启动 Ollama 并 `ollama pull qwen3:8b` |
| 初检候选 0 篇 | 学术 API 限流；冷却 15–20 分钟后重试，或配置 `OPENALEX_API_KEY` |
| 运行目录残留 `.phase2_run.lock` | 上次运行异常中断；换用新运行目录，不要复用 |
| 入选不足 15 篇 | 先查 `screening_v2_reassessments.json` 的理由；避免 "X for Y" 表述 |

## 文档与评估

- `docs/技术报告.md`：完整技术报告；`docs/答辩材料.md`：演示提纲与问答
- `evaluation/`：M4 五项设计决策对比实验（查询生成/筛选/抽取/主题组织/综述生成）
- `outputs/phase2/`：36 篇人工金标准标注与三策略筛选指标
