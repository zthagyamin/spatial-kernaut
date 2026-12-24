"""
End-to-End Empirical Benchmark Runner for Spatial-Kernaut v2 (Acceptance Criterion 1).

1. Generates 77 standalone HTML benchmark pages across all 4 routes & all 11 archetypes
   (SCN-01..SCN-11 x 7 controlled variants: A1, A2, C1, P1 v1-plain, F1 slop, F2 flashy-broken, F3 cross-route).
2. Renders all 77 pages across 3 viewports (1440x900, 390x844, 320x568) + multi-state motion &
   WebGL 3D probes in hardware-accelerated Headless Chrome to extract 18-D perceptual vectors [g(P), p(P)].
3. Runs Certified Kernel Autoresearch (KERNAUT) strictly on the 7 train_val archetypes
   (Meta-Train: SCN-02/03/04/06/11 -> Meta-Val: SCN-05/07), selecting and freezing k*_v2.
4. Opens the Sealed Meta-Test (4 unseen archetypes spanning ALL 4 routes:
   SCN-01 functional-reading, SCN-08 brand-editorial, SCN-09 video-motion, SCN-10 realtime-spatial)
   ONCE to compare Frozen k*_v2 against 7 baselines (including v1 Spatial-Only ablation!).
5. Exports critic/frozen_spatial_kernel.json and publication-quality diagnostic plots.
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Sequence, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from benchmark.build_corpus import CORPUS_DIR, build_all_corpus_pages
from extractor.runner import extract_pages
from extractor.schema import (
    ALL_FEATURE_NAMES,
    CRAFT_MOTION_FEATURE_NAMES,
    PERCEPTUAL_FEATURE_NAMES,
    SPATIAL_FEATURE_NAMES,
    TASK_CONTEXT_NAMES,
)
from kernaut.campaign import run_kernaut_campaign
from kernaut.candidates import get_baseline_specs, get_candidate_pool
from kernaut.contracts import KernelSpec, build_kernel_evaluator
from kernaut.gp_eval import (
    Episode,
    fit_predict_exact_gp,
    gaussian_crps,
    tune_parameters_halton,
)

RESULTS_DIR = Path(__file__).resolve().parent / "results"
CRITIC_DIR = Path(__file__).resolve().parent.parent / "critic"


def _make_feature_matrix(records: Sequence[Dict[str, Any]], mode: str = "coupled_24d") -> np.ndarray:
    rows: List[List[float]] = []
    for r in records:
        if mode == "coupled_24d":
            rows.append(list(r["perceptual_vector"]) + list(r["context_vector"]))
        elif mode == "visual_ctx":
            rows.append(list(r["visual_baseline_vector"]) + list(r["context_vector"]))
        else:
            raise ValueError(f"Unknown feature mode: {mode}")
    return np.asarray(rows, dtype=np.float64)


def build_split_episodes(
    records: Sequence[Dict[str, Any]], feature_mode: str = "coupled_24d"
) -> Tuple[List[Episode], List[Episode], List[Episode]]:
    """
    Construct strict archetype-disjoint GP episodes across all 11 archetypes:
      - Meta-Train (17 episodes): within {SCN-02, SCN-03, SCN-04, SCN-06, SCN-11}
      - Meta-Val   (10 episodes): zero-shot transfer to {SCN-05, SCN-07}
      - Sealed Test(16 episodes): predicting 4 unseen archetypes across ALL 4 routes:
          * SCN-01 (functional-reading)
          * SCN-08 (brand-editorial)
          * SCN-09 (video-motion)
          * SCN-10 (realtime-spatial)
    """
    by_scn: Dict[str, List[Dict[str, Any]]] = {}
    for r in records:
        by_scn.setdefault(r["archetype"], []).append(r)

    train_scns = ["SCN-02", "SCN-03", "SCN-04", "SCN-06", "SCN-11"]
    val_scns = ["SCN-05", "SCN-07"]
    test_scns = ["SCN-01", "SCN-08", "SCN-09", "SCN-10"]

    rng = np.random.default_rng(20261105)

    # 1. Meta-Train Episodes (5 Leave-One-Archetype-Out + 12 Stratified Subsamples)
    train_episodes: List[Episode] = []
    for held in train_scns:
        ctx_recs = [r for s in train_scns if s != held for r in by_scn[s]]
        tar_recs = by_scn[held]
        train_episodes.append(
            Episode(
                episode_id=f"train_loao_{held}",
                X_ctx=_make_feature_matrix(ctx_recs, feature_mode),
                y_ctx=np.asarray([r["adequacy_score"] for r in ctx_recs], dtype=np.float64),
                X_tar=_make_feature_matrix(tar_recs, feature_mode),
                y_tar=np.asarray([r["adequacy_score"] for r in tar_recs], dtype=np.float64),
                meta_tar=[{"id": r["id"], "archetype": r["archetype"], "variant": r["variant"]} for r in tar_recs],
            )
        )

    flat_train = [r for s in train_scns for r in by_scn[s]]
    for k in range(12):
        perm = rng.permutation(len(flat_train))
        ctx_idx, tar_idx = perm[:22], perm[22:]
        ctx_recs = [flat_train[i] for i in ctx_idx]
        tar_recs = [flat_train[i] for i in tar_idx]
        train_episodes.append(
            Episode(
                episode_id=f"train_sub_{k:02d}",
                X_ctx=_make_feature_matrix(ctx_recs, feature_mode),
                y_ctx=np.asarray([r["adequacy_score"] for r in ctx_recs], dtype=np.float64),
                X_tar=_make_feature_matrix(tar_recs, feature_mode),
                y_tar=np.asarray([r["adequacy_score"] for r in tar_recs], dtype=np.float64),
            )
        )

    # 2. Meta-Validation Episodes (SCN-05 functional-reading & SCN-07 brand-editorial)
    val_episodes: List[Episode] = []
    for vscn in val_scns:
        val_tar = by_scn[vscn]
        val_episodes.append(
            Episode(
                episode_id=f"val_full_{vscn}",
                X_ctx=_make_feature_matrix(flat_train, feature_mode),
                y_ctx=np.asarray([r["adequacy_score"] for r in flat_train], dtype=np.float64),
                X_tar=_make_feature_matrix(val_tar, feature_mode),
                y_tar=np.asarray([r["adequacy_score"] for r in val_tar], dtype=np.float64),
            )
        )
        for k in range(4):
            sub_idx = rng.choice(len(flat_train), size=24, replace=False)
            ctx_recs = [flat_train[i] for i in sub_idx]
            val_episodes.append(
                Episode(
                    episode_id=f"val_sub_{k:02d}_{vscn}",
                    X_ctx=_make_feature_matrix(ctx_recs, feature_mode),
                    y_ctx=np.asarray([r["adequacy_score"] for r in ctx_recs], dtype=np.float64),
                    X_tar=_make_feature_matrix(val_tar, feature_mode),
                    y_tar=np.asarray([r["adequacy_score"] for r in val_tar], dtype=np.float64),
                )
            )

    # 3. Sealed Meta-Test Episodes (4 Unseen Archetypes across All 4 Routes!)
    full_train_val = flat_train + [r for vscn in val_scns for r in by_scn[vscn]]
    test_episodes: List[Episode] = []
    for tscn in test_scns:
        tar_recs = by_scn[tscn]
        test_episodes.append(
            Episode(
                episode_id=f"test_full_{tscn}",
                X_ctx=_make_feature_matrix(full_train_val, feature_mode),
                y_ctx=np.asarray([r["adequacy_score"] for r in full_train_val], dtype=np.float64),
                X_tar=_make_feature_matrix(tar_recs, feature_mode),
                y_tar=np.asarray([r["adequacy_score"] for r in tar_recs], dtype=np.float64),
                meta_tar=[{"id": r["id"], "archetype": r["archetype"], "variant": r["variant"]} for r in tar_recs],
            )
        )
        for k in range(3):
            sub_idx = rng.choice(len(full_train_val), size=30, replace=False)
            ctx_recs = [full_train_val[i] for i in sub_idx]
            test_episodes.append(
                Episode(
                    episode_id=f"test_sub_{k}_{tscn}",
                    X_ctx=_make_feature_matrix(ctx_recs, feature_mode),
                    y_ctx=np.asarray([r["adequacy_score"] for r in ctx_recs], dtype=np.float64),
                    X_tar=_make_feature_matrix(tar_recs, feature_mode),
                    y_tar=np.asarray([r["adequacy_score"] for r in tar_recs], dtype=np.float64),
                    meta_tar=[{"id": r["id"], "archetype": r["archetype"], "variant": r["variant"]} for r in tar_recs],
                )
            )

    return train_episodes, val_episodes, test_episodes


def evaluate_comprehensive_sealed_metrics(
    name: str,
    k_fn: Callable[[np.ndarray, np.ndarray], np.ndarray],
    test_episodes: Sequence[Episode],
    records: Sequence[Dict[str, Any]],
    feature_mode: str = "coupled_24d",
) -> Dict[str, Any]:
    """
    Compute Acceptance 1 metrics on Sealed Held-Out Test Archetypes
    (SCN-01, SCN-08, SCN-09, SCN-10 — 1 unseen archetype per route):
      1. Predictive CRPS (mean & SE) and RMSE
      2. Pairwise Ranking Concordance across [A1, C1, A2, P1, F3, F1, F2]
      3. v2 High-Craft over v1 Plain-Skeleton Margin: mu(A1) - mu(P1) on showcase/motion/3D routes
      4. Non-Compensatory Flashy-Broken Rejection Margin: mu(P1) - mu(F2) and mu(A1) - mu(F2)
      5. Cross-Route Mismatch Margin: 0.5*(mu(A1)+mu(A2)) - mu(F3)
      6. Hue-Shifted Clone vs Box-Slop Kernel Gap: k_corr(A1, C1) - k_corr(A1, F1)
    """
    ep_crps: List[float] = []
    sq_errs: List[float] = []
    concordant_pairs = 0
    total_pairs = 0
    mismatch_margins: List[float] = []
    craft_over_plain_margins: List[float] = []
    plain_over_flashy_broken_margins: List[float] = []

    for ep in test_episodes:
        mu, std, _ = fit_predict_exact_gp(k_fn, ep.X_ctx, ep.y_ctx, ep.X_tar)
        c_vals = gaussian_crps(mu, std, ep.y_tar)
        ep_crps.append(float(np.mean(c_vals)))
        sq_errs.extend(((mu - ep.y_tar) ** 2).tolist())

        n_t = len(ep.y_tar)
        for i in range(n_t):
            for j in range(i + 1, n_t):
                if abs(ep.y_tar[i] - ep.y_tar[j]) >= 0.04:
                    total_pairs += 1
                    if (ep.y_tar[i] - ep.y_tar[j]) * (mu[i] - mu[j]) > 0:
                        concordant_pairs += 1

        if ep.episode_id.startswith("test_full_") and ep.meta_tar is not None:
            by_var = {m["variant"]: float(mu[idx]) for idx, m in enumerate(ep.meta_tar)}
            scn_code = ep.meta_tar[0]["archetype"]
            mismatch_margins.append(0.5 * (by_var["A1"] + by_var["A2"]) - by_var["F3"])
            plain_over_flashy_broken_margins.append(by_var["P1"] - by_var["F2"])
            if scn_code in ("SCN-08", "SCN-09", "SCN-10"):
                craft_over_plain_margins.append(by_var["A1"] - by_var["P1"])

    by_scn_var: Dict[Tuple[str, str], Dict[str, Any]] = {
        (r["archetype"], r["variant"]): r for r in records
    }

    def _norm_corr(rec_a: Dict[str, Any], rec_b: Dict[str, Any]) -> float:
        Xa = _make_feature_matrix([rec_a], feature_mode)
        Xb = _make_feature_matrix([rec_b], feature_mode)
        kab = float(k_fn(Xa, Xb)[0, 0])
        kaa = max(1e-12, float(k_fn(Xa, Xa)[0, 0]))
        kbb = max(1e-12, float(k_fn(Xb, Xb)[0, 0]))
        return kab / np.sqrt(kaa * kbb)

    all_scns = list(sorted({r["archetype"] for r in records}))
    test_clone_gaps: List[float] = []
    all_clone_wins = 0
    for scn in all_scns:
        sim_clone = _norm_corr(by_scn_var[(scn, "A1")], by_scn_var[(scn, "C1")])
        sim_slop = _norm_corr(by_scn_var[(scn, "A1")], by_scn_var[(scn, "F1")])
        if sim_clone > sim_slop + 1e-4:
            all_clone_wins += 1
        if scn in ("SCN-01", "SCN-08", "SCN-09", "SCN-10"):
            test_clone_gaps.append(sim_clone - sim_slop)

    return {
        "model": name,
        "sealed_test_crps": round(float(np.mean(ep_crps)), 5),
        "sealed_test_crps_se": round(float(np.std(ep_crps, ddof=1) / np.sqrt(len(ep_crps))), 5),
        "sealed_test_rmse": round(float(np.sqrt(np.mean(sq_errs))), 5),
        "pairwise_ranking_acc": round(100.0 * concordant_pairs / max(1, total_pairs), 2),
        "v2_over_v1_plain_margin": round(float(np.mean(craft_over_plain_margins)), 4),
        "plain_over_flashy_broken_margin": round(float(np.mean(plain_over_flashy_broken_margins)), 4),
        "task_mismatch_margin": round(float(np.mean(mismatch_margins)), 4),
        "clone_vs_slop_win_rate": round(100.0 * all_clone_wins / float(len(all_scns)), 1),
        "test_clone_vs_slop_gap": round(float(np.mean(test_clone_gaps)), 4),
    }


def render_benchmark_charts(
    comparison_rows: List[Dict[str, Any]],
    records: Sequence[Dict[str, Any]],
    champ_fn: Callable[[np.ndarray, np.ndarray], np.ndarray],
    v1_ablation_fn: Callable[[np.ndarray, np.ndarray], np.ndarray],
    vis_fn: Callable[[np.ndarray, np.ndarray], np.ndarray],
    out_dir: Path,
) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False

    labels = [r["display_name"] for r in comparison_rows]
    crps = [r["sealed_test_crps"] for r in comparison_rows]
    crps_se = [r["sealed_test_crps_se"] for r in comparison_rows]
    rank_acc = [r["pairwise_ranking_acc"] for r in comparison_rows]
    craft_margin = [r["v2_over_v1_plain_margin"] for r in comparison_rows]

    colors = ["#94a3b8" if not r.get("is_champion") else "#b45309" for r in comparison_rows]

    fig, axes = plt.subplots(1, 3, figsize=(16.2, 5.2), dpi=160)
    y_pos = np.arange(len(labels))

    axes[0].barh(y_pos, crps, xerr=crps_se, color=colors, height=0.62, capsize=3)
    axes[0].invert_yaxis()
    axes[0].set_yticks(y_pos, labels=labels, fontsize=9.2)
    axes[0].set_xlabel("Sealed Test CRPS (↓ 越低越准)")
    axes[0].set_title("A. 四路线未见场景 GP 预测误差 (CRPS ↓)", fontweight="bold", fontsize=10.8)
    axes[0].grid(axis="x", linestyle="--", alpha=0.35)

    axes[1].barh(y_pos, rank_acc, color=colors, height=0.62)
    axes[1].invert_yaxis()
    axes[1].set_yticks(y_pos, labels=[""] * len(labels))
    axes[1].set_xlim(45, 103)
    axes[1].set_xlabel("Pairwise Concordance (%) (↑ 越高越好)")
    axes[1].set_title("B. 七变体质量排序一致率 (↑)", fontweight="bold", fontsize=10.8)
    axes[1].grid(axis="x", linestyle="--", alpha=0.35)

    axes[2].barh(y_pos, craft_margin, color=colors, height=0.62)
    axes[2].axvline(0.0, color="#ef4444", linewidth=1.1, linestyle=":")
    axes[2].invert_yaxis()
    axes[2].set_yticks(y_pos, labels=[""] * len(labels))
    axes[2].set_xlabel("μ(v2 高质感完整页 A1) - μ(v1 简版骨架 P1) (↑)")
    axes[2].set_title("C. 高质感媒材/动效/3D vs 简版骨架区分度 (↑)", fontweight="bold", fontsize=10.8)
    axes[2].grid(axis="x", linestyle="--", alpha=0.35)

    fig.suptitle(
        "Spatial-Kernaut v2 全四路线封存未见场景（SCN-01 / SCN-08 / SCN-09 / SCN-10）基准对比",
        fontweight="bold",
        fontsize=13,
        y=1.01,
    )
    fig.tight_layout()
    fig.savefig(out_dir / "benchmark_comparison.png", bbox_inches="tight")
    plt.close(fig)

    # Figure 2: 7x7 Normalized Gram Matrix on Unseen SCN-10 (Realtime 3D Space) [A1, C1, A2, P1, F3, F1, F2]
    order = ["A1", "C1", "A2", "P1", "F3", "F1", "F2"]
    scn10 = [next(r for r in records if r["archetype"] == "SCN-10" and r["variant"] == v) for v in order]
    X_24 = _make_feature_matrix(scn10, "coupled_24d")
    X_vi = _make_feature_matrix(scn10, "visual_ctx")

    def _corr_mat(K: np.ndarray) -> np.ndarray:
        d = np.sqrt(np.maximum(1e-12, np.diag(K)))
        return K / np.outer(d, d)

    G_vis = _corr_mat(vis_fn(X_vi, X_vi))
    G_v1 = _corr_mat(v1_ablation_fn(X_24, X_24))
    G_chp = _corr_mat(champ_fn(X_24, X_24))

    fig2, ax2 = plt.subplots(1, 3, figsize=(15.0, 4.8), dpi=160)
    mats = [
        ("低层截图颜色/边缘核\n(易被亮暗换皮与炫目表面误导)", G_vis),
        ("v1 纯空间骨架消融核 (12-D)\n(混淆 v2 真实3D页 A1 与简版骨架 P1)", G_v1),
        ("Frozen k*_v2 耦合 24-D 层次核\n(锁定 A1/C1/A2，分层 P1，剥离 F3/F1/F2)", G_chp),
    ]
    tick_names = [
        "A1 暗色真3D",
        "C1 暖纸真3D",
        "A2 异构真3D",
        "P1 简版静态骨架",
        "F3 错配长文页",
        "F1 紫渐变卡片",
        "F2 炫目破损页",
    ]
    for idx, (title, mat) in enumerate(mats):
        im = ax2[idx].imshow(mat, vmin=0.10, vmax=1.0, cmap="YlGnBu")
        ax2[idx].set_xticks(range(7), labels=tick_names, rotation=38, ha="right", fontsize=8.2)
        ax2[idx].set_yticks(range(7), labels=tick_names if idx == 0 else [""] * 7, fontsize=8.2)
        ax2[idx].set_title(title, fontsize=10.2, fontweight="bold")
        for i in range(7):
            for j in range(7):
                ax2[idx].text(
                    j,
                    i,
                    f"{mat[i, j]:.2f}",
                    ha="center",
                    va="center",
                    fontsize=7.3,
                    color="white" if mat[i, j] > 0.66 else "#0f172a",
                )
    fig2.colorbar(im, ax=ax2.ravel().tolist(), shrink=0.82, label="Normalized Kernel Similarity")
    fig2.savefig(out_dir / "kernel_gram_structure.png", bbox_inches="tight")
    plt.close(fig2)


def main() -> None:
    t_start = time.perf_counter()
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    CRITIC_DIR.mkdir(parents=True, exist_ok=True)

    print("[1/5] Generating 77 standalone benchmark HTML pages across SCN-01..SCN-11...")
    manifest = build_all_corpus_pages(CORPUS_DIR)

    print("[2/5] Extracting 18-D perceptual vectors (DOM + Pixel Entropy + Motion + WebGL 3D)...")
    t_ext = time.perf_counter()
    shot_dir = RESULTS_DIR / "screenshots"
    extracted = extract_pages(
        manifest, compute_visual_baseline=True, screenshot_cache_dir=shot_dir
    )
    ext_sec = time.perf_counter() - t_ext
    print(f"      Extracted {len(extracted)} pages x (3 viewports + temporal/3D probes) in {ext_sec:.2f}s.")

    merged_records: List[Dict[str, Any]] = []
    for meta, ext in zip(manifest, extracted):
        rec = dict(meta)
        rec.update(ext)
        merged_records.append(rec)

    (RESULTS_DIR / "extracted_corpus.json").write_text(
        json.dumps(merged_records, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print("[3/5] Running 24-D KERNAUT search & Halton tuning on Meta-Train, selecting k*_v2 on Meta-Val...")
    train_eps, val_eps, test_eps = build_split_episodes(merged_records, feature_mode="coupled_24d")
    baseline_specs = get_baseline_specs()
    candidate_pool = get_candidate_pool()

    campaign = run_kernaut_campaign(
        baseline_specs=baseline_specs,
        candidate_specs=candidate_pool,
        train_episodes=train_eps,
        val_episodes=val_eps,
        halton_trials=32,
    )
    print(
        f"      Selected Frozen Champion: {campaign.champion_spec.name} "
        f"(Meta-Val CRPS = {campaign.champion_val_crps:.5f}, search time = {campaign.elapsed_sec:.2f}s)"
    )

    vis_train_eps, _, vis_test_eps = build_split_episodes(merged_records, feature_mode="visual_ctx")
    vis_spec = KernelSpec(
        name="baseline_screenshot_visual",
        niche="input_geometry",
        growth="bounded",
        contract="closure",
        param_bounds={"ell": (0.15, 3.0)},
        default_params={"ell": 0.85},
        closure_tree={"op": "leaf", "kernel": "matern52", "dims": "all", "ell_param": "ell"},
        description="Matérn-5/2 over 32-D screenshot RGB histograms + quadrant luminance/edge density + 6-D context.",
    )
    vis_eval = build_kernel_evaluator(vis_spec)
    vis_params, _, _ = tune_parameters_halton(
        vis_eval, vis_spec.param_bounds, vis_spec.default_params, vis_train_eps, n_trials=32
    )

    print("[4/5] Opening Sealed Held-Out Meta-Test (SCN-01, SCN-08, SCN-09, SCN-10) ONCE...")
    comparison_rows: List[Dict[str, Any]] = []
    display_map = {
        "baseline_screenshot_visual": "Screenshot Color/Edge Kernel",
        "baseline_task_blind_perceptual": "Task-Blind Perceptual (18-D)",
        "baseline_v1_spatial_only": "v1 Spatial-Only Ablation (12-D+Ctx)",
        "baseline_linear": "Linear Kernel (24-D)",
        "baseline_rbf": "Isotropic RBF (24-D)",
        "baseline_matern52": "Isotropic Matérn-5/2 (24-D)",
        "baseline_ard_matern52": "ARD Matérn-5/2 (Group-Scaled 24-D)",
    }

    vis_bound = lambda A, B: vis_eval(A, B, vis_params)
    vis_row = evaluate_comprehensive_sealed_metrics(
        "baseline_screenshot_visual", vis_bound, vis_test_eps, merged_records, feature_mode="visual_ctx"
    )
    vis_row["display_name"] = display_map["baseline_screenshot_visual"]
    vis_row["is_champion"] = False
    comparison_rows.append(vis_row)

    v1_ablation_ref = None
    for b_spec, b_rec in zip(baseline_specs, campaign.baseline_records):
        b_eval = build_kernel_evaluator(b_spec)
        b_params = b_rec["tuned_params"]
        b_fn = (lambda ev, p: lambda A, B: ev(A, B, p))(b_eval, b_params)
        if b_spec.name == "baseline_v1_spatial_only":
            v1_ablation_ref = b_fn
        row = evaluate_comprehensive_sealed_metrics(
            b_spec.name, b_fn, test_eps, merged_records, feature_mode="coupled_24d"
        )
        row["display_name"] = display_map[b_spec.name]
        row["val_crps"] = b_rec["val_crps"]
        row["is_champion"] = False
        comparison_rows.append(row)

    champ_eval = build_kernel_evaluator(campaign.champion_spec)
    champ_fn = lambda A, B: champ_eval(A, B, campaign.champion_params)
    champ_row = evaluate_comprehensive_sealed_metrics(
        campaign.champion_spec.name, champ_fn, test_eps, merged_records, feature_mode="coupled_24d"
    )
    champ_row["display_name"] = f"Frozen k*_v2 ({campaign.champion_spec.name})"
    champ_row["val_crps"] = round(campaign.champion_val_crps, 5)
    champ_row["is_champion"] = True
    comparison_rows.append(champ_row)

    print("\n=== SEALED META-TEST BENCHMARK SUMMARY (Unseen SCN-01, SCN-08, SCN-09, SCN-10) ===")
    for r in comparison_rows:
        print(
            f"  {r['display_name']:<40} | CRPS={r['sealed_test_crps']:.4f}±{r['sealed_test_crps_se']:.4f} "
            f"| RankAcc={r['pairwise_ranking_acc']:5.1f}% "
            f"| v2-v1Plain={r['v2_over_v1_plain_margin']:+.3f} "
            f"| Plain-Broken={r['plain_over_flashy_broken_margin']:+.3f} "
            f"| Mismatch={r['task_mismatch_margin']:+.3f}"
        )

    print("[5/5] Exporting critic/frozen_spatial_kernel.json & diagnostic figures...")
    train_val_support = [
        {
            "id": r["id"],
            "archetype": r["archetype"],
            "route": r["route"],
            "variant": r["variant"],
            "spatial_vector": r["spatial_vector"],
            "craft_vector": r["craft_vector"],
            "perceptual_vector": r["perceptual_vector"],
            "context_vector": r["context_vector"],
            "z": list(r["perceptual_vector"]) + list(r["context_vector"]),
            "adequacy_score": r["adequacy_score"],
        }
        for r in merged_records
        if r["split_group"] == "train_val"
    ]

    frozen_artifact = {
        "version": "2.0.0",
        "paper_basis": "arXiv:2610.10394v1 (Suwandi, Yin, & Murphy, 2026)",
        "spatial_feature_names": SPATIAL_FEATURE_NAMES,
        "craft_motion_feature_names": CRAFT_MOTION_FEATURE_NAMES,
        "perceptual_feature_names": PERCEPTUAL_FEATURE_NAMES,
        "task_context_names": TASK_CONTEXT_NAMES,
        "all_feature_names": ALL_FEATURE_NAMES,
        "champion_kernel": {
            "name": campaign.champion_spec.name,
            "niche": campaign.champion_spec.niche,
            "growth": campaign.champion_spec.growth,
            "contract": campaign.champion_spec.contract,
            "base_kernel": campaign.champion_spec.base_kernel,
            "source_code": campaign.champion_spec.source_code,
            "closure_tree": campaign.champion_spec.closure_tree,
            "tuned_params": campaign.champion_params,
            "description": campaign.champion_spec.description,
        },
        "support_set_train_val_only": train_val_support,
    }
    (CRITIC_DIR / "frozen_spatial_kernel.json").write_text(
        json.dumps(frozen_artifact, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    summary_payload = {
        "version": "2.0.0",
        "total_pages": len(merged_records),
        "total_elapsed_sec": round(time.perf_counter() - t_start, 2),
        "dom_extraction_sec": round(ext_sec, 2),
        "kernaut_campaign_sec": round(campaign.elapsed_sec, 2),
        "champion_name": campaign.champion_spec.name,
        "champion_val_crps": round(campaign.champion_val_crps, 6),
        "sealed_test_comparison": comparison_rows,
        "archive_elites": campaign.archive_summary,
        "all_candidates": campaign.candidate_records,
    }
    (RESULTS_DIR / "benchmark_summary.json").write_text(
        json.dumps(summary_payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    assert v1_ablation_ref is not None
    render_benchmark_charts(
        comparison_rows=comparison_rows,
        records=merged_records,
        champ_fn=champ_fn,
        v1_ablation_fn=v1_ablation_ref,
        vis_fn=vis_bound,
        out_dir=RESULTS_DIR,
    )
    print(f"Done in {time.perf_counter() - t_start:.2f}s. Artifacts saved to {RESULTS_DIR}.")


if __name__ == "__main__":
    main()
