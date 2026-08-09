# 人员 C 工作日志 — 2026-08-08

> 今日目标：按交接文档第 6 节推进人员 C 收尾工作（环境 → 正式运行 → 复核 →
> Gold 评估 → 报告 → 打包）。本文档按时间线记录实际操作、故障与决策；
> 运行级技术细节另见 [实验记录](PERSONNEL_C_EXPERIMENT_LOG.md)，
> 综述复核发现见 [质量复核表](PERSONNEL_C_REVIEW_NOTES.md)。

## 一、今日完成事项

### 1. 环境就绪（阶段 1，已完成）

- `pip install -r requirements.txt` 成功；`pytest` **21 项全部通过**（Python 3.14）。
- 发现本机未安装 Ollama → winget 安装 Ollama 0.32.6 并启动服务。
- 拉取 `qwen3:4b`（2.33GB），冒烟测试通过；后升级 `qwen3:8b`（见故障 F2）。
- 确认 `.env` 配置：`PHASE2_LLM_PROVIDER=ollama`，无 OpenAI key，证据不出本机。
- 生成 Gold Standard 空白表：`outputs/phase2/screening_gold.csv`（36 篇，
  含 paper_id/标题/年份/来源/Phase1 决定等，human_label 等列留空待人工标注）。

### 2. 正式主题确定（阶段 2 前置）

经与成员本人确认，两个正式主题为：

1. **数字孪生×供应链韧性** —— 最终表述 `digital twin applications in supply chain resilience`
2. **AI×物流与供应链** —— 最终表述 `artificial intelligence in logistics and supply chain management`

（均经历表述迭代，过程见故障记录；选题决策均经本人确认。）

### 3. 主题一正式运行：✅ 达标

运行目录：`outputs/runs/20260808_151231_digital-twin-applications-in-supply-chain-resili/`

| 验收项 | 门槛 | 实际 |
| --- | --- | --- |
| 初检去重候选 | ≥30 | 31 ✅ |
| 最终入选 | ≥15 | **21** ✅ |
| 活跃主题 | 3–6 | 5 ✅ |
| citation_audit.pass | true | true ✅ |
| review_quality_audit.pass | true | true ✅ |
| 补检闭环 | ≥1 轮 | round_1 文件齐全 ✅ |
| 残留锁文件 | 无 | 无 ✅ |

质量复核同步完成（见复核表），主要发现：1 篇医疗数字孪生假阳性入选（P014）、
个别证据句截断噪声、2 个薄弱主题被系统如实标注而非强行综写。

### 4. 主题二运行：✅ 达标（2026-08-09 上午完成）

- GenAI 表述三次运行入选 8→12→12，判定该细分领域直接对口文献不足，
  经本人确认拓宽为 AI 表述。
- AI 表述首轮入选 9 篇，且 4 条补检查询全部报错；重试时 OpenAlex 与
  Semantic Scholar **同时 429**（当日已连续 8 次完整运行），限流持续约 17 小时。
- **2026-08-09 09:40 探测：OpenAlex 恢复（200）、S2 仍 429**，按交接文档以
  OpenAlex 单源立即重跑（DeepSeek v4-pro 后端 + 两轮补检）：

运行目录：`outputs/runs/20260809_094242_artificial-intelligence-in-logistics-and-supply-/`

| 验收项 | 门槛 | 实际 |
| --- | --- | --- |
| 初检去重候选 | ≥30 | 36 ✅（OpenAlex 原始 66 篇；S2 限流仅 1 篇，已记录） |
| 最终入选 | ≥15 | **15** ✅ |
| 活跃主题 | 3–6 | 3 ✅（分布 8/4/3） |
| citation_audit.pass | true | true ✅ |
| review_quality_audit.pass | true | true ✅ |
| 补检闭环 | ≥1 轮 | round_1 新增 18 篇、零错误 ✅ |
| 残留锁文件 | 无 | 无 ✅ |

质量复核同日完成（见复核表），要点：证据以摘要级为主、系统对薄弱主题如实标注、
与主题一形成后端/主题数/篇幅/故障模式四维对比素材。

### 5. LLM 后端扩展：DeepSeek 接入（晚间，经本人指示）

- 新增 `deepseek` 提供方：`llm.py` 增加 `_deepseek_response_text`
  （OpenAI 兼容 chat completions + `json_object` 结构化输出），
  模型 `deepseek-v4-pro`，key 写入 `.env`（不提交）。
- 修复适配问题：DeepSeek 推理模型的隐藏思维链计入 max_tokens，
  原 token 预算会返回空内容，已为该后端放宽上限。
- 验证：21 项回归测试通过；实测生成 7 组规范布尔检索式。
- 披露义务：主题一用本地 qwen3:8b，主题二若用 DeepSeek 则证据上云，
  报告须写明两主题后端差异；DeepSeek key 与学术 API 限流无关。

## 二、故障与根因记录（报告素材）

### F1：首次运行进程静默退出
- 现象：12:20 启动的进程约 1 分钟后退出，控制台无输出，残留锁文件。
- 处理：改用带 `-X faulthandler` 与退出码落盘的 PowerShell 包装脚本启动，后续运行均正常。
- 教训：后台运行必须捕获退出码与 stderr，残留锁目录不可直接复用。

### F2：主题一连续三轮入选不足（5 → 4 → 7 篇）
- 最初误判为 qwen3:4b 评分能力缺陷，升级 8b 后仅 4→7 篇。
- **真根因**：`llm.py` 的 `_focused_facet_coverage` 确定性护栏对 "X for Y" 型主题
  要求 X 的每个分词字面出现于标题+摘要，否则直接相关分被钳制为 1。
  例：候选 10.1002/bse.70038 术语覆盖 86%、LLM 评价"直接研究本主题"，
  因摘要无 "technologies" 一词被排除。护栏别名表只为 B 的验证主题调优过。
- 处理（C 权限内）：改用无 " for " 的自然表述第四次运行 → **21 篇达标**。
  未改动 B 的核心代码与固定阈值。
- 报告价值：语义评分 × 确定性护栏的交互失效，是现成的局限性与消融分析素材。

### F3：主题二 GenAI 表述入选不足（8 → 12 → 12 篇）
- 与 F2 失效模式相反：此处护栏**正确拦截**了检索池中的偏题论文
  （医疗 AI、气候大数据、AI 营销、PINN 等，覆盖率 0–33%）。
- 根因：GenAI×物流供应链的**检索召回主题密度不足**，人工预判 7 篇边界论文
  亦多为真偏题，诚实复筛不足以达标。
- 处理：经确认拓宽主题为 AI×物流供应链。

### F4：双学术 API 同时 429
- 17:05 重试时 OpenAlex 与 Semantic Scholar 均返回 429，初检 0 篇。
- 处理：空运行目录删除；冷却 20 分钟后自动重试；建议配置 OpenAlex key。
- 与 B 验证运行中 S2 限流事件呼应，按要求如实记录。

### 6. Gold Standard 人工标注与评估（2026-08-09 完成）

- 36 篇由本人在对话中逐批人工判定（我提供摘要与参考意见，最终标签以本人回复为准）：
  17 include / 13 exclude / 6 borderline，理由与 confidence 已写入
  `outputs/phase2/screening_gold.csv`。
- `--evaluate-gold` 生成 `outputs/phase2/screening_strategy_metrics.json`：
  - 二值 Phase 1：P=1.000, R=0.059, F1=0.111
  - 五分制打分：P=1.000, R=0.412, F1=0.583（最优）
  - 十分制多维：P=1.000, R=0.118, F1=0.211
- 结论：三策略零假阳性、召回率低——"高精度、低召回"画像与运行期故障分析
  （护栏误杀、补检补召回）互相印证；borderline 按非 Include 处理已在 JSON 中声明。

## 三、当前状态总览（截至 2026-08-09 10:00）

| 阶段 | 状态 |
| --- | --- |
| 1 环境就绪 | ✅ 完成 |
| 2 两主题正式运行 | ✅ **完成**（主题一 21 入选；主题二 15 入选；双审计全过） |
| 3 质量复核 | ✅ **完成**（两主题复核记录 + 对比表，见 PERSONNEL_C_REVIEW_NOTES.md） |
| 4 Gold 标注与评估 | ✅ **完成**（36 篇人工标注 + 三策略指标 JSON） |
| 5 报告与答辩材料 | ✅ **完成**（`docs/技术报告.md` + `docs/答辩材料.md`，08-09） |
| 6 演示与打包 | ✅ **完成**（08-09，见下） |

### 7. 演示准备与打包（2026-08-09，阶段 6）

- `--offline-baseline` 降级链路实测通过：主题 "blockchain applications in cold chain
  logistics" 全流程跑通（60 篇保留、双审计 pass；3 条 retrieve 错误为 S2 限流残留，
  不影响流程完整性）。注意：该模式跳过全部 LLM 调用，但文献检索仍需网络，
  完全断网演示以随包运行目录产物为准（答辩材料 Q6 已按此口径修正）。
- 回归测试 21 项全部通过。
- 打包：`dist/literature-review-agent-personnel-c.zip`（12 MB，263 个文件）——
  含源码、docs、两个正式运行目录、7 个故障对照运行目录、1 个降级演示目录、
  Gold 标注与指标；排除 `.env`/密钥、各目录 `pdf/`、B 的 validation 运行、
  虚拟环境与临时脚本。机器校验：包内无 `.env`、无 PDF、无 `__pycache__`、
  无 DeepSeek key 明文。
- 干净环境验证：zip 解包 → 新建 venv → `pip install -r requirements.txt` →
  pytest **21 项全部通过**（首轮 6 项失败，原因是测试套件依赖
  `outputs/phase2/phase1_input_snapshot/` 冻结快照，补入后重打通过）。
- 包内附 `PACKAGE_MANIFEST.md`：内容清单、演示命令、LLM 配置说明与排除项声明。

### 8. 对照《逐日实施计划》的差距核验（2026-08-09 晚）

对照 `C:\Users\11051\Desktop\文献综述Agent学习与开发逐日计划.md` 全量清单核验结果：

**已满足**：§1.1 必须实现 20 条全部满足（双主题 31/21 与 36/15、补检闭环、
Gold 三策略评估、CLI 入口、无密钥打包、干净环境复现）；M1/M2/M3/M5 里程碑达成，
M5 较计划（8/16）提前 7 天。

**差距项**（按优先级）：

| # | 计划条目 | 截止 | 状态 |
| --- | --- | --- | --- |
| G1 | M4 五项设计决策对比实验（第 20 天） | 8/13 | **仅完成实验 2（筛选）**；实验 1 查询生成 / 3 抽取 / 4 主题组织 / 5 综述生成的 A/B 对比未做 |
| G2 | 技术报告缺"五项设计决策"章节（第 24 天报告结构） | 8/17 | 依赖 G1 数据 |
| G3 | README 完整度（局限/常见错误/测试命令/缓存演示）+ requirements-lock.txt + git 初始化与提交 | 8/18 | README 仅 28 行；项目目录非 git 仓库 |
| G4 | 鲁棒性场景测试（第 25 天 20 项） | 8/18 | 21 项单测通过，但 20 个异常场景未系统跑；挑关键场景补 |
| G5 | arXiv 领域路由 / Streamlit / SQLite 缓存恢复 | — | 计划增强项，§1.1 未强制；记录为不做的决策与理由 |
| G6 | 最终提交核验（第 27 天清单 + git tag） | 8/20 | 待 G1–G4 完成后重打包 |

**收尾计划**（按截止与依赖排序，见交接文档第 9 节）：
S1 实验 3/4/5（复用冻结证据卡，离线对比）→ S2 实验 1（需 OpenAlex 检索，
小规模限量）→ S3 技术报告补"设计决策实验"章 → S4 工程收尾
（git/README/lock/鲁棒性）→ S5 重新打包 + 最终核验。

**配置现状**：LLM 后端 = DeepSeek `deepseek-v4-pro`（云端）；本地 Ollama
qwen3:8b 保留为可回退后端（改 `.env` 的 `PHASE2_LLM_PROVIDER=ollama` 即可）；
`--offline-baseline` 仍为无模型兜底。
**API 状态**：OpenAlex 已恢复；Semantic Scholar 仍限流（不影响交付，已如实记录）。

## 四、后续待办（2026-08-09 更新）

1. ~~主题二达标后：质量复核~~ ✅ 已完成（08-09）。
2. 本人完成 Gold 表 36 篇人工标注 → 运行 `--evaluate-gold` 生成
   `screening_strategy_metrics.json`（报告须说明 borderline 按非 Include 处理）。
3. ~~撰写技术报告~~ ✅ 已完成（08-09）：`docs/技术报告.md`（中文完整技术报告，
   课程报告结构+学术文风：摘要/绪论/架构与设计决策/实验/结果/Gold 评估/
   故障归因/结论/参考文献/附录；已披露两主题后端差异）；
   `docs/答辩材料.md`（5 分钟陈述提纲 + 6 条预判问答）。
4. ~~干净环境演示验证 + `--offline-baseline` 降级预案 + 无密钥打包~~ ✅ 已完成（08-09，
   见"当前状态总览"第 7 条）。
5. 可选：申请免费 OpenAlex / Semantic Scholar API key，提升演示环节网络稳定性。

## 五、交付清单对照（交接文档第 8 节，2026-08-09 更新）

- [x] 两个不同主题均有完整独立运行目录
- [x] 每个主题初检候选 ≥30、最终入选 ≥15
- [x] 每个主题都有主题矩阵、综述、参考文献、补检文件和两个通过的审计文件
- [x] Gold CSV 已由人工完整填写，指标 JSON 已生成并解释
- [x] 报告引用了实际产物和设计决策
- [x] 演示命令、依赖说明、离线降级方案和无密钥打包均已检查
