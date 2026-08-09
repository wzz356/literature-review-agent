# 人员 B：通用主题端到端工作流

## 已完成范围

本说明仅覆盖人员 B 的业务实现：从一个新的研究主题开始，完成检索后的自动筛选、PDF/摘要证据提取、主题组织、综述生成、引用审计，以及最多一轮补检闭环。它不替代课程报告、人工 Gold 标注、最终双主题实验整理、界面封装或提交打包；这些保留给人员 C。

## 一键运行

在项目根目录执行：

```powershell
python phase2_cli.py --topic "retrieval-augmented generation for medical question answering" --run
```

每一次新主题运行都会自动建立独立目录：

```text
outputs/runs/YYYYMMDD_HHMMSS_<主题缩写>/
```

默认流程为：

```text
新主题
  → 6–8 组可审计检索式
  → OpenAlex + Semantic Scholar 候选池（上限 36 篇）
  → 元数据去重、OA PDF/摘要证据
  → 自动相关性筛选
  → Evidence Cards
  → 3–6 个研究机制主题与论文归类
  → 带内部引用和参考文献的综述
  → 覆盖缺口分析
  → 一轮缺口驱动补检、重筛、重写
```

新主题默认会尝试 OA PDF，也会执行一轮补检。仅用于快速技术冒烟验证时，可将补检轮数设为 0：

```powershell
python phase2_cli.py --topic "你的研究主题" --run --max-refinement-rounds 0
```

## 自动化与模型选择

若本机已配置 Ollama，系统会自动用本地模型完成检索式规划与新主题语义筛选；无需 OpenAI Key。配置示例：

```dotenv
PHASE2_LLM_PROVIDER=ollama
PHASE2_OLLAMA_MODEL=qwen3:4b
PHASE2_OLLAMA_BASE_URL=http://127.0.0.1:11434
```

本地模型不可用时，检索式和筛选分别降级为确定性策略，降级事件写入运行状态，不会静默切换到云端。可显式运行完全离线的基线：

```powershell
python phase2_cli.py --topic "你的研究主题" --run --offline-baseline
```

`--llm-evidence` 和 `--llm-themes` 是可选的受约束实验模式。`--llm-review` 同样是可选项：模型长篇草稿必须通过章节和引文审计，否则系统自动舍弃它，改用稳定的来源句筛选、主题综合和引用受限写作器。

## 学术综述质量控制

默认综述不是逐篇摘要拼接。每个主题至少包含主题范围、可追溯发现、方法比较和证据边界；参考文献由元数据确定性生成。写作前会过滤 PDF 页眉、表格、网址和乱码式片段；无法获得可读结果句时会明确保留证据边界，而不会预测或编造结论。

运行后必须检查：

- `citation_audit.json`：所有正文引用必须是有效的 `Pxxx`，且不把参考文献标签误计为正文引用；
- `review_quality_audit.json`：检查引言、每个主题、结论与参考文献章节；
- `screening_v2_reassessments.json`：保存相关性分数、理由、筛选模式与主题面覆盖约束；
- `coverage_gaps.json`、`supplemental_queries_round_1.json`、`supplemental_retrieval_round_1.json`：闭环证据；
- `phase2_run_state.json`：LangGraph 节点事件和完整状态快照。

## 已验证的新主题样例

主题：`retrieval-augmented generation for medical question answering`

- 8 组 LLM 结构化检索式；
- 初检得到 36 篇去重候选；
- 缺口驱动补检新增 19 篇候选，重筛后保留 15 篇；
- 3 个研究机制主题；
- 36 个有效正文引用，15 篇保留论文全部在正文中被引用；
- 引用与结构审计均通过。

可查看该次完成闭环的[综述](../outputs/runs/validation_rag_medical_deliverable/review_v1.md)，或其[引用审计](../outputs/runs/validation_rag_medical_deliverable/citation_audit.json)和[运行状态](../outputs/runs/validation_rag_medical_deliverable/phase2_run_state.json)。

## 交给人员 C 的接口与边界

人员 C 可直接以每个 `outputs/runs/.../` 目录作为一个可复现实验单元，负责：

1. 人工 Gold Standard、Precision / Recall / F1 与策略对比；
2. 两个最终主题的运行结果选择、质量复核与附录整理；
3. 8–12 页技术报告、架构图排版、分工说明；
4. 演示界面、安装包、最终压缩与提交。

人员 B 不会修改上述评分和最终交付材料的内容。
