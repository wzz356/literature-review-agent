# M4 设计决策对比实验（evaluation/）

五项核心设计决策的 A/B/C 对比实验，对应《逐日实施计划》第 20 天（M4，8 月 13 日）。
每个实验目录包含规范五件套：`experiment_config.json`、`raw_outputs/`、
`metrics.csv`、`error_cases.md`、`conclusion.md`。

| 实验 | 目录 | 输入 | 结论 |
| --- | --- | --- | --- |
| 1 查询生成 | `exp1_queries/` | 实时 OpenAlex 小规模检索 | 分面拆解为默认；反馈轮以有界补检保留 |
| 2 筛选策略 | `exp2_screening/` | 36 篇人工金标准（既有产物） | 多维评分+冻结阈值+边界队列 |
| 3 信息抽取 | `exp3_extraction/` | 主题一 10 篇冻结证据文本 | Schema+逐字支持片段 |
| 4 主题组织 | `exp4_themes/` | 主题一 21 张压缩证据卡 | 先定义后逐篇归类；平衡修正仅作诊断 |
| 5 综述生成 | `exp5_review/` | 主题一冻结主题/综合/证据卡 | 分节写作+引用审计+确定性回退 |

方法与披露：实验 1/3/4/5 使用 DeepSeek 后端（`evaluation/_common.py` 复用生产
适配器）；连贯性/综合性等主观维度为 LLM-as-judge 自动评分，在各 `conclusion.md`
中明确披露，不与人工标签混淆；实验 2 的金标准为人员 C 人工标注。
实验脚本可复跑：`python evaluation/<exp>/run_*.py`（需 `.env` 配置 DeepSeek；
实验 1 另需 OpenAlex 网络可达）。
