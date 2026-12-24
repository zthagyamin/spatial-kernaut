"""
End-to-End 5-Case All-4-Routes Non-Designer Vibe-Coding Closed-Loop Evaluator (`Spatial-Kernaut v2`, Acceptance Criterion 2).

For each of the 5 plain-language 1-sentence prompts spanning all 4 routes:
  1. Evaluates `v0_naive.html` via the zero-LLM frozen 24-D critic (`diagnose_pages`),
     saving `critique_v0.json`, `critique_v0.md`, and multi-viewport screenshots.
  2. On Cases 1–3, also evaluates the archived `archive_v1` `v1_revised.html` draft under
     `k*_v2` to quantify the 3-step `v0_naive -> v1_plain -> v2_revised` progression.
  3. Evaluates `v2_revised.html` (revised according to `critique_v0` + `adaptive-frontend-design`),
     saving `critique_v2.json`, `critique_v2.md`, and multi-viewport screenshots (1440, 390, 320).
  4. Verifies live multi-state DOM, scroll-act, reduced-motion, Web Audio audition, and
     Three.js WebGL2 3D orbit + exploded hotspot + overview reset behaviors in Headless Chrome,
     capturing interactive state screenshots for Case 4 (Act III) and Case 5 (Exploded PCB Hotspot).
  5. Computes the 5x5 Cross-Prompt Perceptual Distance Matrix across all 5 `v2` pages.
"""

from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from critic.diagnose_page import diagnose_pages, format_markdown_report
from vibe_coding_eval.build_vibe_cases import CASES_DIR, write_vibe_cases

EVAL_RESULTS_DIR = Path(__file__).resolve().parent / "results"
PROJECT_ROOT = Path(__file__).resolve().parent.parent
ARCHIVE_V1_CASES = PROJECT_ROOT / "archive_v1" / "vibe_coding_eval" / "cases"


INTERACTIVE_CHECK_MJS = """
import fs from "node:fs";
import path from "node:path";
import { chromium } from "playwright-core";

const chromePath = "C:\\\\Program Files\\\\Google\\\\Chrome\\\\Application\\\\chrome.exe";
const projectRoot = path.resolve(process.argv[2]);
const casesDir = path.resolve(process.argv[3]);
const outShotDir = path.resolve(process.argv[4]);

const MIME_TYPES = {
  ".webp": "image/webp",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".png": "image/png",
  ".svg": "image/svg+xml",
};

let cachedThreeUri = null;
const cachedAssets = new Map();

function prepareHtml(absFile) {
  let html = fs.readFileSync(absFile, "utf-8");
  const hook = '<script>(function(){const o=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,a){if(t==="webgl"||t==="webgl2"){a=Object.assign({},a||{},{preserveDrawingBuffer:true});}return o.call(this,t,a);};})();</script>';
  if (/<\\/head>/i.test(html)) {
    html = html.replace(/<\\/head>/i, (m) => `${hook}${m}`);
  } else {
    html = hook + html;
  }
  if (html.includes("/node_modules/three/build/three.module.js")) {
    if (!cachedThreeUri) {
      const coreB64 = fs.readFileSync(path.join(projectRoot, "node_modules/three/build/three.core.js")).toString("base64");
      let modSrc = fs.readFileSync(path.join(projectRoot, "node_modules/three/build/three.module.js"), "utf-8");
      modSrc = modSrc.replaceAll("'./three.core.js'", `'data:text/javascript;base64,${coreB64}'`);
      cachedThreeUri = "data:text/javascript;base64," + Buffer.from(modSrc, "utf-8").toString("base64");
    }
    html = html.replaceAll("/node_modules/three/build/three.module.js", cachedThreeUri);
  }
  html = html.replace(/\\/assets\\/generated\\/([A-Za-z0-9_.-]+)/g, (m, fname) => {
    if (!cachedAssets.has(fname)) {
      const p = path.join(projectRoot, "assets/generated", fname);
      if (!fs.existsSync(p)) return m;
      const mime = MIME_TYPES[path.extname(fname).toLowerCase()] || "application/octet-stream";
      cachedAssets.set(fname, `data:${mime};base64,${fs.readFileSync(p).toString("base64")}`);
    }
    return cachedAssets.get(fname);
  });
  return html;
}

const browser = await chromium.launch({
  executablePath: chromePath,
  headless: true,
  args: ["--enable-webgl", "--ignore-gpu-blocklist"],
});

const context = await browser.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 });
const page = await context.newPage();
const cdp = await context.newCDPSession(page);
const checks = {};

async function saveShot(outPath) {
  fs.mkdirSync(path.dirname(outPath), { recursive: true });
  const { data } = await cdp.send("Page.captureScreenshot", { format: "png", fromSurface: true });
  fs.writeFileSync(outPath, Buffer.from(data, "base64"));
}

async function loadLocal(absFile) {
  await page.setContent(prepareHtml(absFile), { waitUntil: "load", timeout: 10000 });
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.waitForTimeout(80);
}

// Case 1: Click cup-btn 03 -> verify active-row, visible state badge, and cart-status
await loadLocal(path.join(casesDir, "case1_coffee_craft", "v2_revised.html"));
await page.click('button[data-cup="03"]');
const c1 = await page.evaluate(() => ({
  row03Active: document.getElementById("row-03").classList.contains("active-row"),
  badgeVisible: !document.getElementById("badge-03").hidden,
  cartTxt: document.getElementById("cart-status").textContent.trim(),
  imgLoaded: document.querySelector("figure.hero-photo img").naturalWidth > 800,
}));
checks.case1_coffee_craft = {
  passed: c1.row03Active && c1.badgeVisible && c1.cartTxt.includes("KOBO-03") && c1.imgLoaded,
  detail: `imgLoaded=${c1.imgLoaded} | ${c1.cartTxt}`,
};

// Case 2: Filter min-vram=80 & model-size=140 -> verify 4 rows, explicit text badge & live roofline canvas
await loadLocal(path.join(casesDir, "case2_gpu_workbench", "v2_revised.html"));
await page.selectOption("#min-vram", "80");
await page.selectOption("#model-size", "140");
const c2 = await page.evaluate(() => ({
  rows: document.querySelectorAll("#gpu-tbody tr").length,
  statusTxt: document.getElementById("filter-live-status").textContent.trim(),
  badgesTxt: Array.from(document.querySelectorAll("#gpu-tbody span")).map(s => s.textContent).join(" | "),
}));
checks.case2_gpu_workbench = {
  passed: c2.rows === 4 && c2.statusTxt.includes("4 款实例") && c2.badgesTxt.includes("[单卡直装]") && c2.badgesTxt.includes("[需 2 卡并行]"),
  detail: `${c2.rows} rows | ${c2.statusTxt}`,
};

// Case 3: Archival photo loaded + CJK measure slider -> 840px triggers warning
await loadLocal(path.join(casesDir, "case3_typography_essay", "v2_revised.html"));
await page.$eval("#measure-slider", el => { el.value = "840"; el.dispatchEvent(new Event("input")); });
const c3 = await page.evaluate(() => ({
  readoutTxt: document.getElementById("measure-readout").textContent.trim(),
  imgLoaded: document.querySelector("figure.archival-plate img").naturalWidth > 800,
}));
checks.case3_typography_essay = {
  passed: c3.imgLoaded && c3.readoutTxt.includes("840 px") && c3.readoutTxt.includes("过宽"),
  detail: `imgLoaded=${c3.imgLoaded} | ${c3.readoutTxt}`,
};

// Case 4 (SCN-09 video-motion): Scroll/jump to Act 3 -> verify stage progression, raw/clean toggle, user-initiated audition & reduced-motion parity
const c4File = path.join(casesDir, "case4_recorder_launch", "v2_revised.html");
await loadLocal(c4File);
await page.click('button[data-act-target="act-3"]');
await page.waitForTimeout(80);
await page.click('button[data-denoise-mode="raw"]');
await page.click("#audition-btn");
const c4Shot = path.join(outShotDir, "case4_recorder_launch", "v2_act3_scrolled_1440x900.png");
await saveShot(c4Shot);
const c4 = await page.evaluate(() => ({
  activeAct: document.body.getAttribute("data-active-act"),
  stageTxt: document.getElementById("stage-readout").textContent.trim(),
  auditionTxt: document.getElementById("audition-caption").textContent.trim(),
  wideImgLoaded: document.querySelector("#act-1 img").naturalWidth > 800,
}));
await page.emulateMedia({ reducedMotion: "reduce" });
await loadLocal(c4File);
const c4ReducedOk = await page.evaluate(() => {
  return Array.from(document.querySelectorAll("[data-act]")).every(el => parseFloat(getComputedStyle(el).opacity) >= 0.99);
});
await page.emulateMedia({ reducedMotion: "no-preference" });
checks.case4_recorder_launch = {
  passed: c4.wideImgLoaded && c4.activeAct === "act-3" && c4.stageTxt.includes("ACT 03") && c4.auditionTxt.includes("样音试听已触发") && c4ReducedOk,
  detail: `${c4.stageTxt} | reducedMotion=${c4ReducedOk} | ${c4.auditionTxt}`,
};

// Case 5 (SCN-10 realtime-spatial): Verify WebGL2 pointer orbit silhouette delta + PCB exploded hotspot + Reset Overview
await loadLocal(path.join(casesDir, "case5_synth_space", "v2_revised.html"));
await page.waitForSelector('body[data-three-ready="true"]', { timeout: 5000 });
await page.waitForTimeout(60);
const box = await page.evaluate(() => {
  const r = document.getElementById("stage3d").getBoundingClientRect();
  return { x: r.left, y: r.top, width: r.width, height: r.height };
});
const beforeCam = await page.textContent("#ro-cam");
await page.mouse.move(box.x + box.width * 0.35, box.y + box.height * 0.5);
await page.mouse.down();
await page.mouse.move(box.x + box.width * 0.72, box.y + box.height * 0.32, { steps: 6 });
await page.mouse.up();
await page.waitForTimeout(40);
const afterDragCam = await page.textContent("#ro-cam");

await page.click('button[data-hotspot="pcb"]');
await page.waitForTimeout(80);
const c5HotspotShot = path.join(outShotDir, "case5_synth_space", "v2_pcb_exploded_1440x900.png");
await saveShot(c5HotspotShot);
const pcbTitle = (await page.textContent("#ro-title")).trim();
const pcbExplode = (await page.textContent("#explode-val")).trim();

await page.click("#reset-3d-btn");
await page.waitForTimeout(60);
const resetTitle = (await page.textContent("#ro-title")).trim();
const resetExplode = (await page.textContent("#explode-val")).trim();

checks.case5_synth_space = {
  passed: beforeCam !== afterDragCam && pcbTitle.includes("热点 03") && pcbExplode === "88% 展开" && resetTitle.includes("Overview") && resetExplode === "18% 展开",
  detail: `drag(${beforeCam.trim()} -> ${afterDragCam.trim()}) | hotspot=${pcbExplode} | reset=${resetExplode}`,
};

await Promise.race([browser.close(), new Promise(r => setTimeout(r, 1500))]);
process.stdout.write(JSON.stringify(checks));
process.exit(0);
"""


def verify_interactive_states(cases_dir: Path, shot_root: Path) -> Dict[str, Any]:
    tmp_mjs = EVAL_RESULTS_DIR / "_check_interactions_v2.mjs"
    tmp_mjs.parent.mkdir(parents=True, exist_ok=True)
    tmp_mjs.write_text(INTERACTIVE_CHECK_MJS, encoding="utf-8")
    try:
        proc = subprocess.run(
            ["node", str(tmp_mjs), str(PROJECT_ROOT.resolve()), str(cases_dir.resolve()), str(shot_root.resolve())],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        return json.loads(proc.stdout)
    finally:
        if tmp_mjs.exists():
            tmp_mjs.unlink()


def render_vibe_eval_chart(case_summaries: List[Dict[str, Any]], div_mat: np.ndarray, out_dir: Path) -> None:
    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False

    fig, axes = plt.subplots(1, 2, figsize=(15.4, 5.1), dpi=160)

    names = [f"{c['expected_archetype']} ({c['expected_route'].split('-')[0]})\n{c['title_zh'][:9]}" for c in case_summaries]
    v0_scores = [c["v0_effective_score"] for c in case_summaries]
    v1_scores = [c["v1_plain_effective_score"] if c["v1_plain_effective_score"] is not None else np.nan for c in case_summaries]
    v2_scores = [c["v2_effective_score"] for c in case_summaries]
    v2_half_std = [0.5 * c["v2_posterior_std"] for c in case_summaries]

    x = np.arange(len(names))
    w = 0.25
    b0 = axes[0].bar(x - w, v0_scores, width=w, color="#cbd5e1", edgecolor="#64748b", label="v0 初始直出草稿 (AI 套壳)")
    v1_plot = [0.0 if np.isnan(val) else val for val in v1_scores]
    b1 = axes[0].bar(x, v1_plot, width=w, color="#93c5fd", edgecolor="#2563eb", label="v1 纯骨架简版 (仅 Case 1–3 归档)")
    b2 = axes[0].bar(
        x + w,
        v2_scores,
        width=w,
        yerr=v2_half_std,
        capsize=3,
        error_kw={"elinewidth": 1.3, "ecolor": "#0f172a"},
        color="#b45309",
        label="v2 全维度升级成稿 (μ ± 0.5σ)",
    )

    axes[0].set_ylim(0, 1.24)
    axes[0].set_xticks(x, labels=names, fontsize=8.5)
    axes[0].set_ylabel("24-D Coupled Adequacy Score (↑)")
    axes[0].set_title("A. 五大单句需求 v0 -> v1 简版 -> v2 全路线成稿跃迁", fontweight="bold", fontsize=10.8)
    axes[0].axhline(0.78, color="#15803d", linestyle="--", linewidth=1, label="v2 高完成度门禁 (≥ 0.78)")
    axes[0].legend(loc="upper left", fontsize=7.8, ncol=2)
    axes[0].grid(axis="y", linestyle=":", alpha=0.4)

    for idx_b, bar in enumerate(b0):
        axes[0].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.018, f"{v0_scores[idx_b]:.2f}", ha="center", fontsize=7.4, color="#475569")
    for idx_b, bar in enumerate(b1):
        if not np.isnan(v1_scores[idx_b]):
            axes[0].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.018, f"{v1_scores[idx_b]:.2f}", ha="center", fontsize=7.4, color="#1d4ed8")
    for idx_b, (bar, hstd) in enumerate(zip(b2, v2_half_std)):
        axes[0].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + hstd + 0.02, f"{v2_scores[idx_b]:.2f}", ha="center", fontsize=7.8, fontweight="bold", color="#92400e")

    im = axes[1].imshow(div_mat, vmin=0.0, vmax=1.25, cmap="YlOrBr")
    short_labels = [
        "C1 手冲工坊\n(SCN-08)",
        "C2 GPU工作台\n(SCN-04)",
        "C3 排版专论\n(SCN-02)",
        "C4 录音机发布\n(SCN-09)",
        "C5 3D合成器\n(SCN-10)",
    ]
    axes[1].set_xticks(range(5), labels=short_labels, fontsize=8.0, rotation=22, ha="right")
    axes[1].set_yticks(range(5), labels=short_labels, fontsize=8.0)
    axes[1].set_title("B. 五案例 v2 成稿 18-D 感知结构距离矩阵 (↑ 跨路线自适应分化)", fontweight="bold", fontsize=10.8)
    for i in range(5):
        for j in range(5):
            axes[1].text(
                j,
                i,
                f"{div_mat[i, j]:.2f}",
                ha="center",
                va="center",
                fontsize=8.3,
                fontweight="bold",
                color="white" if div_mat[i, j] > 0.68 else "#1c1917",
            )
    fig.colorbar(im, ax=axes[1], shrink=0.84, label="18-D Perceptual Euclidean Distance")
    fig.tight_layout()
    fig.savefig(out_dir / "vibe_eval_summary.png", bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.perf_counter()
    EVAL_RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    cases = write_vibe_cases(CASES_DIR)

    shot_root = EVAL_RESULTS_DIR / "screenshots"
    case_summaries: List[Dict[str, Any]] = []
    v2_perceptual_vectors: List[np.ndarray] = []

    for c in cases:
        cid = c["case_id"]
        cdir = Path(c["case_dir"])
        shot_dir = shot_root / cid
        shot_dir.mkdir(parents=True, exist_ok=True)

        print(f"\n--- Diagnosing {cid} ({c['expected_archetype']} · {c['expected_route']}) ---")
        rep_v0 = diagnose_pages(
            prompt=c["prompt"],
            html_path=Path(c["v0_path"]),
            screenshot_dir=shot_dir,
        )
        (cdir / "critique_v0.json").write_text(json.dumps(rep_v0, ensure_ascii=False, indent=2), encoding="utf-8")
        (cdir / "critique_v0.md").write_text(format_markdown_report(rep_v0), encoding="utf-8")

        archived_v1 = ARCHIVE_V1_CASES / cid / "v1_revised.html"
        rep_v1_plain = None
        if archived_v1.exists():
            rep_v1_plain = diagnose_pages(
                prompt=c["prompt"],
                html_path=archived_v1,
            )
            (cdir / "critique_v1_plain.json").write_text(json.dumps(rep_v1_plain, ensure_ascii=False, indent=2), encoding="utf-8")

        sibs = [Path(c["v0_path"])] + ([archived_v1] if archived_v1.exists() else [])
        rep_v2 = diagnose_pages(
            prompt=c["prompt"],
            html_path=Path(c["v2_path"]),
            sibling_paths=sibs,
            screenshot_dir=shot_dir,
        )
        (cdir / "critique_v2.json").write_text(json.dumps(rep_v2, ensure_ascii=False, indent=2), encoding="utf-8")
        (cdir / "critique_v2.md").write_text(format_markdown_report(rep_v2), encoding="utf-8")

        v2_u = np.asarray(
            list(rep_v2["spatial_features"].values()) + list(rep_v2["craft_features"].values()),
            dtype=np.float64,
        )
        v2_perceptual_vectors.append(v2_u)

        summary_item = {
            "case_id": cid,
            "prompt": c["prompt"],
            "title_zh": c["title_zh"],
            "expected_archetype": c["expected_archetype"],
            "expected_route": c["expected_route"],
            "routed_archetype": rep_v0["intent_routing"]["matched_archetype"],
            "routed_route": rep_v0["intent_routing"]["route"],
            "routing_correct": rep_v0["intent_routing"]["matched_archetype"] == c["expected_archetype"],
            "v0_verdict": rep_v0["verdict"],
            "v1_plain_verdict": rep_v1_plain["verdict"] if rep_v1_plain else None,
            "v2_verdict": rep_v2["verdict"],
            "v0_hard_pass": rep_v0["hard_usability_checks"]["all_passed"],
            "v2_hard_pass": rep_v2["hard_usability_checks"]["all_passed"],
            "v0_effective_score": rep_v0["gp_spatial_adequacy"]["effective_adequacy_score"],
            "v1_plain_effective_score": rep_v1_plain["gp_spatial_adequacy"]["effective_adequacy_score"] if rep_v1_plain else None,
            "v2_posterior_mean": rep_v2["gp_spatial_adequacy"]["posterior_mean"],
            "v2_posterior_std": rep_v2["gp_spatial_adequacy"]["posterior_std"],
            "v2_effective_score": rep_v2["gp_spatial_adequacy"]["effective_adequacy_score"],
            "v0_box_card_rate": rep_v0["spatial_features"]["box_card_enclosure_rate"],
            "v2_box_card_rate": rep_v2["spatial_features"]["box_card_enclosure_rate"],
            "v0_craft_features": rep_v0["craft_features"],
            "v1_plain_craft_features": rep_v1_plain["craft_features"] if rep_v1_plain else None,
            "v2_craft_features": rep_v2["craft_features"],
            "v2_spatial_features": rep_v2["spatial_features"],
            "v0_top_revisions": [r["label_zh"] for r in rep_v0["actionable_revisions"][:4]],
        }
        case_summaries.append(summary_item)
        v1_str = f" -> v1_plain={summary_item['v1_plain_effective_score']:.3f} ({summary_item['v1_plain_verdict']})" if rep_v1_plain else ""
        print(
            f"  Routed: {summary_item['routed_archetype']} ({summary_item['routed_route']}) | "
            f"Score: v0={summary_item['v0_effective_score']:.3f} ({summary_item['v0_verdict']})"
            f"{v1_str} -> v2={summary_item['v2_effective_score']:.3f} ({summary_item['v2_verdict']})"
        )

    print("\n--- Verifying Live Multi-State Interactive, Scroll, Audio & Three.js 3D Behaviors ---")
    inter_checks = verify_interactive_states(CASES_DIR, shot_root)
    for cid, chk in inter_checks.items():
        print(f"  {cid}: passed={chk['passed']} | {chk['detail']}")

    n_cases = len(v2_perceptual_vectors)
    U_mat = np.vstack(v2_perceptual_vectors)
    div_mat = np.zeros((n_cases, n_cases), dtype=np.float64)
    off_diag: List[float] = []
    for i in range(n_cases):
        for j in range(n_cases):
            div_mat[i, j] = float(np.linalg.norm(U_mat[i] - U_mat[j]))
            if i < j:
                off_diag.append(div_mat[i, j])

    render_vibe_eval_chart(case_summaries, div_mat, EVAL_RESULTS_DIR)

    full_report = {
        "version": "2.0.0",
        "elapsed_sec": round(time.perf_counter() - t0, 2),
        "all_routings_exact": all(c["routing_correct"] for c in case_summaries),
        "all_v2_passed_hard_checks": all(c["v2_hard_pass"] for c in case_summaries),
        "all_v2_high_craft": all(c["v2_verdict"] == "PASS_HIGH_SPATIAL_AND_SURFACE_CRAFT" for c in case_summaries),
        "all_interactive_states_passed": all(v["passed"] for v in inter_checks.values()),
        "min_cross_case_perceptual_distance": round(float(min(off_diag)), 4),
        "cross_case_perceptual_distance_matrix": np.round(div_mat, 4).tolist(),
        "interactive_verification": inter_checks,
        "cases": case_summaries,
    }
    (EVAL_RESULTS_DIR / "vibe_eval_report.json").write_text(
        json.dumps(full_report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"\nCompleted 5-Case All-4-Routes Vibe-Coding evaluation in {full_report['elapsed_sec']}s.")
    print(
        f"Gates: routings={full_report['all_routings_exact']}, "
        f"hard_checks={full_report['all_v2_passed_hard_checks']}, "
        f"high_craft={full_report['all_v2_high_craft']}, "
        f"interactive={full_report['all_interactive_states_passed']}"
    )


if __name__ == "__main__":
    main()
