"""Build the submission package for Personnel C.

Includes: code, docs, the two formal run dirs, the cited process (failure)
run dirs, and gold-standard evaluation artifacts. Excludes: .env / keys,
virtualenv, caches, downloaded PDFs (re-downloadable OA full texts),
B's validation runs, and ad-hoc launch scripts/logs.
"""
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PKG = ROOT / "dist" / "literature-review-agent-personnel-c"

FORMAL_RUNS = [
    "20260808_151231_digital-twin-applications-in-supply-chain-resili",
    "20260809_094242_artificial-intelligence-in-logistics-and-supply-",
]
PROCESS_RUNS = [
    "20260808_123902_digital-twins-for-supply-chain-resilience",
    "20260808_130010_digital-twins-and-digital-technologies-for-suppl",
    "20260808_135110_digital-twins-and-digital-technologies-for-suppl",
    "20260808_154142_generative-ai-applications-in-logistics-and-supp",
    "20260808_155130_generative-ai-in-logistics-and-supply-chain-mana",
    "20260808_155845_generative-ai-in-logistics-and-supply-chain-mana",
    "20260808_161111_artificial-intelligence-in-logistics-and-supply-",
]
DEMO_RUNS = [
    "20260809_152420_blockchain-applications-in-cold-chain-logistics",
]
PHASE2_KEEP = [
    "screening_gold.csv",
    "screening_strategy_metrics.json",
    "screening_gold_worksheet.md",
    "screening_v2_reassessments.json",
    "phase2_run_state.json",
    "phase2_workflow.mmd",
]

def copy_tree(src: Path, dst: Path, skip_dirs=("__pycache__", "pdf", ".venv")):
    for item in src.rglob("*"):
        rel = item.relative_to(src)
        if any(part in skip_dirs for part in rel.parts):
            continue
        target = dst / rel
        if item.is_dir():
            target.mkdir(parents=True, exist_ok=True)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, target)

def main():
    if PKG.exists():
        shutil.rmtree(PKG)
    PKG.mkdir(parents=True)

    for name in ["README.md", "requirements.txt", "requirements-lock.txt", "phase2_cli.py", "export_review_docx.py", ".gitignore", ".env.example"]:
        shutil.copy2(ROOT / name, PKG / name)
    for name in ["src", "prompts", "tests", "docs", "evaluation"]:
        copy_tree(ROOT / name, PKG / name)

    for run in FORMAL_RUNS + PROCESS_RUNS + DEMO_RUNS:
        src = ROOT / "outputs" / "runs" / run
        if src.exists():
            copy_tree(src, PKG / "outputs" / "runs" / run)

    phase2_dst = PKG / "outputs" / "phase2"
    phase2_dst.mkdir(parents=True, exist_ok=True)
    for name in PHASE2_KEEP:
        src = ROOT / "outputs" / "phase2" / name
        if src.exists():
            shutil.copy2(src, phase2_dst / name)
    # Frozen Phase 1 handoff fixture: required by the test suite.
    copy_tree(ROOT / "outputs" / "phase2" / "phase1_input_snapshot",
              phase2_dst / "phase1_input_snapshot")

    manifest = PKG / "PACKAGE_MANIFEST.md"
    manifest.write_text(
        "# 打包说明（人员 C 交付物）\n\n"
        "## 内容\n"
        "- `src/` `prompts/` `tests/` `phase2_cli.py` `export_review_docx.py` `requirements.txt` `requirements-lock.txt`：系统源码与测试\n"
        "- `evaluation/`：M4 五项设计决策对比实验（配置/原始输出/指标/错误案例/结论五件套）\n"
        "- `docs/`：技术报告、答辩材料、实验记录、工作日志、设计决策等全部文档\n"
        "- `outputs/runs/20260808_151231_...`：主题一正式运行（数字孪生×供应链韧性，21 入选）\n"
        "- `outputs/runs/20260809_094242_...`：主题二正式运行（AI×物流与供应链，15 入选）\n"
        "- `outputs/runs/20260808_123902` 等 7 个过程运行目录：报告 6.1/6.2 节故障归因与消融对照证据\n"
        "- `outputs/runs/20260809_152420_blockchain-...`：`--offline-baseline` 无模型降级演示运行\n"
        "- `outputs/phase2/`：36 篇人工金标准标注与三策略评估指标、"
        "Phase 1 冻结快照（测试套件依赖的固定输入）\n\n"
        "## 演示命令\n"
        "```powershell\n"
        "pip install -r requirements.txt\n"
        "pytest  # 29 项应全部通过\n"
        "# 完整运行（需配置 LLM，见下）\n"
        "python phase2_cli.py --topic \"<主题>\" --run --max-refinement-rounds 2\n"
        "# 综述导出 Word\n"
        "python export_review_docx.py outputs/runs/<运行目录>/review_v1.md\n"
        "# 无模型降级演示（确定性基线，检索仍需网络）\n"
        "python phase2_cli.py --topic \"<主题>\" --run --offline-baseline\n"
        "# 直接查看产物：outputs/runs/<目录>/review_v1.md、citation_audit.json 等\n"
        "```\n\n"
        "## LLM 配置（任选其一，写入 .env）\n"
        "- 本地：`PHASE2_LLM_PROVIDER=ollama` + Ollama qwen3:8b\n"
        "- 云端：`PHASE2_LLM_PROVIDER=deepseek` + `DEEPSEEK_API_KEY=<自行申请>`\n\n"
        "## 已排除（有意为之）\n"
        "- `.env` 与任何 API 密钥（安全要求，需使用者自行配置）\n"
        "- 各运行目录下 `pdf/`（开放获取全文，体积大且可按 DOI 重新下载）\n"
        "- `outputs/runs/validation_rag_medical_*`（人员 B 验证运行，不属于本交付范围）\n"
        "- `.venv/`、`__pycache__`、临时启动脚本与日志\n",
        encoding="utf-8",
    )

    zip_path = ROOT / "dist" / "literature-review-agent-personnel-c.zip"
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for item in PKG.rglob("*"):
            if item.is_file():
                zf.write(item, item.relative_to(PKG.parent))
    size_mb = zip_path.stat().st_size / 1024 / 1024
    print(f"Package: {zip_path} ({size_mb:.1f} MB)")

if __name__ == "__main__":
    main()
