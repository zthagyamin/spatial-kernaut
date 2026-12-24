"""
Spatial-Kernaut v2 Baseline Kernels, 24-D Coupled Candidate Autoresearch Pool
Across All 7 KERNAUT Behavioral Niches, and Appendix A.6 Diagnostic Canaries.

Input vector: z = [g_spatial(12), p_craft_motion_3d(6), c_context(6)] in [0, 1]^24.
"""

from __future__ import annotations

from typing import List

import numpy as np

from kernaut.contracts import KernelSpec, trusted_base_kernel


def get_baseline_specs() -> List[KernelSpec]:
    """Fixed classical & ablation baselines on 24-D z = [g(P), p(P), c(T)]."""
    return [
        KernelSpec(
            name="baseline_linear",
            niche="feature_projection",
            growth="growing",
            contract="closure",
            param_bounds={"scale": (0.2, 2.5)},
            default_params={"scale": 1.0},
            closure_tree={"op": "leaf", "kernel": "linear", "dims": "all", "scale_param": "scale"},
            description="Homogeneous linear dot-product kernel on 24-D [g(12), p(6), c(6)].",
        ),
        KernelSpec(
            name="baseline_rbf",
            niche="input_geometry",
            growth="bounded",
            contract="closure",
            param_bounds={"ell": (0.3, 4.0)},
            default_params={"ell": 1.45},
            closure_tree={"op": "leaf", "kernel": "rbf", "dims": "all", "ell_param": "ell"},
            description="Isotropic Gaussian RBF kernel on 24-D [g(12), p(6), c(6)].",
        ),
        KernelSpec(
            name="baseline_matern52",
            niche="input_geometry",
            growth="bounded",
            contract="closure",
            param_bounds={"ell": (0.3, 4.0)},
            default_params={"ell": 1.55},
            closure_tree={"op": "leaf", "kernel": "matern52", "dims": "all", "ell_param": "ell"},
            description="Isotropic Matérn-5/2 kernel on 24-D [g(12), p(6), c(6)].",
        ),
        KernelSpec(
            name="baseline_ard_matern52",
            niche="input_geometry",
            growth="bounded",
            contract="input_transform",
            base_kernel="matern52",
            param_bounds={
                "w_group": (0.3, 2.5),
                "w_fold": (0.3, 2.5),
                "w_prose": (0.3, 2.5),
                "w_comp": (0.3, 2.5),
                "w_mobile": (0.3, 2.5),
                "w_craft": (0.3, 2.5),
                "w_dyn3d": (0.3, 2.5),
                "w_ctx": (0.3, 2.5),
                "pull_ell": (0.6, 3.2),
            },
            default_params={
                "w_group": 1.0,
                "w_fold": 1.0,
                "w_prose": 1.0,
                "w_comp": 1.0,
                "w_mobile": 1.0,
                "w_craft": 1.0,
                "w_dyn3d": 1.0,
                "w_ctx": 1.0,
                "pull_ell": 1.6,
            },
            source_code="""
def transform_point(x, params):
    d = len(x)
    if d < 24:
        return params["w_group"] * x
    g = x[:12]
    p = x[12:18]
    c = x[18:24]
    out = [
        params["w_group"] * g[0],
        params["w_group"] * g[1],
        params["w_fold"] * g[2],
        params["w_fold"] * g[3],
        params["w_prose"] * g[4],
        params["w_prose"] * g[5],
        params["w_prose"] * g[6],
        params["w_prose"] * g[7],
        params["w_prose"] * g[8],
        params["w_prose"] * g[9],
        params["w_comp"] * g[10],
        params["w_mobile"] * g[11],
        params["w_craft"] * p[0],
        params["w_craft"] * p[1],
        params["w_craft"] * p[2],
        params["w_craft"] * p[3],
        params["w_dyn3d"] * p[4],
        params["w_dyn3d"] * p[5],
    ]
    for val in c:
        out.append(params["w_ctx"] * val)
    return np.array(out, dtype=float)
""",
            description="Axis-group ARD Matérn-5/2 over raw spatial, craft/motion/3D, and context coordinates.",
        ),
        KernelSpec(
            name="baseline_task_blind_perceptual",
            niche="input_geometry",
            growth="bounded",
            contract="closure",
            param_bounds={"ell": (0.3, 3.8)},
            default_params={"ell": 1.35},
            closure_tree={"op": "leaf", "kernel": "matern52", "dims": "perceptual", "ell_param": "ell"},
            description="Task-blind Matérn-5/2 using 18-D perceptual [g(P), p(P)] without task context c(T).",
        ),
        KernelSpec(
            name="baseline_v1_spatial_only",
            niche="residual_composite",
            growth="bounded",
            contract="input_transform",
            base_kernel="matern52",
            param_bounds={
                "w_sp": (0.5, 2.2),
                "w_ctx": (0.4, 2.0),
                "pull_ell": (0.6, 2.8),
            },
            default_params={"w_sp": 1.2, "w_ctx": 1.0, "pull_ell": 1.35},
            source_code="""
def transform_point(x, params):
    d = len(x)
    if d < 24:
        return params["w_sp"] * x
    g = x[:12]
    c = x[18:24]
    return np.concatenate([params["w_sp"] * g, params["w_ctx"] * c])
""",
            description="Ablation baseline using only v1's 12-D spatial skeleton g(P) + c(T), ignoring p0..p5 craft/motion/3D.",
        ),
    ]


def get_candidate_pool() -> List[KernelSpec]:
    """
    11 certified 24-D kernel candidates spanning all 7 behavioral niches in KERNAUT
    (input_geometry, feature_projection, additive_interaction, spectral_periodic,
    multires_local, residual_composite, open_ended).
    """
    return [
        # 1. Niche: input_geometry (Weber-Fechner & Craft-Floor Ergonomic Pullback)
        KernelSpec(
            name="cand_01_weber_ergonomic_craft_pullback",
            niche="input_geometry",
            growth="bounded",
            contract="input_transform",
            base_kernel="matern52",
            param_bounds={
                "prose_center": (0.41, 0.51),
                "slop_gain": (0.8, 2.6),
                "floor_gain": (0.8, 2.6),
                "craft_gain": (0.5, 2.2),
                "ctx_scale": (0.3, 1.8),
                "pull_ell": (0.7, 2.6),
            },
            default_params={
                "prose_center": 0.46,
                "slop_gain": 1.6,
                "floor_gain": 1.8,
                "craft_gain": 1.2,
                "ctx_scale": 0.85,
                "pull_ell": 1.45,
            },
            source_code="""
def transform_point(x, params):
    d = len(x)
    if d < 24:
        return np.log1p(1.8 * np.abs(x))
    g = x[:12]
    p = x[12:18]
    c = x[18:24]
    gap_sat = math.log1p(3.0 * max(0.0, g[0] - 0.22))
    slop_pen = params["slop_gain"] * (g[1] ** 1.25)
    fold_def = params["floor_gain"] * max(0.0, 0.88 - g[2])
    prose_dev = 1.7 * abs(g[4] - params["prose_center"])
    mob_def = params["floor_gain"] * max(0.0, 0.90 - g[11])
    craft_vec = params["craft_gain"] * np.array([
        p[0], p[1], p[2], p[3], p[4], p[5]
    ], dtype=float)
    rest_g = 0.7 * np.array([g[3], g[5], g[6], g[7], g[8], g[9], g[10]], dtype=float)
    return np.concatenate([
        np.array([gap_sat, slop_pen, fold_def, prose_dev, mob_def], dtype=float),
        rest_g,
        craft_vec,
        params["ctx_scale"] * c,
    ])
""",
            description="Weber-saturation spatial sweet-spot folding combined with craft/motion/3D pullback.",
        ),

        # 2. Niche: input_geometry (4-Route Task-Modulated Deviation RQ Pullback)
        KernelSpec(
            name="cand_02_four_route_deviation_rq",
            niche="input_geometry",
            growth="bounded",
            contract="input_transform",
            base_kernel="rq",
            param_bounds={
                "slop_weight": (1.0, 2.6),
                "floor_weight": (1.2, 2.8),
                "craft_weight": (0.8, 2.4),
                "dyn_weight": (0.8, 2.6),
                "ctx_anchor": (0.2, 1.2),
                "pull_ell": (0.8, 2.8),
                "rq_alpha": (0.5, 3.0),
            },
            default_params={
                "slop_weight": 1.8,
                "floor_weight": 2.0,
                "craft_weight": 1.5,
                "dyn_weight": 1.7,
                "ctx_anchor": 0.55,
                "pull_ell": 1.5,
                "rq_alpha": 1.2,
            },
            source_code="""
def transform_point(x, params):
    d = len(x)
    if d < 24:
        return x - 0.5 * np.mean(x)
    g = x[:12]
    p = x[12:18]
    c = x[18:24]
    c_read, c_comp, c_show, c_act, c_mot, c_3d = c[0], c[1], c[2], c[3], c[4], c[5]

    visual_demand = min(1.0, 0.85 * c_show + 0.55 * c_mot + 0.65 * c_3d + 0.25 * c_read)
    target_media = 0.22 + 0.64 * visual_demand - 0.12 * c_comp * (1.0 - c_show)
    target_mot = 0.26 + 0.64 * c_mot
    target_3d = 0.06 + 0.84 * c_3d
    target_comp = 0.18 + 0.68 * c_comp

    u_gap = 1.7 * max(0.0, g[0] - 0.32)
    u_card = params["slop_weight"] * max(0.0, g[1] - (0.28 - 0.12 * c_show))
    u_fold = params["floor_weight"] * max(0.0, 0.86 - g[2])
    u_prose = (1.0 + 0.9 * c_read) * abs(g[4] - 0.46)
    u_comp = (0.8 + 1.1 * c_comp) * (g[10] - target_comp)
    u_mob = params["floor_weight"] * max(0.0, 0.90 - g[11])

    v_media = params["craft_weight"] * (0.4 + 0.9 * visual_demand) * (p[0] - target_media)
    v_tens = params["craft_weight"] * max(0.0, 0.82 - p[1])
    v_typo = params["craft_weight"] * max(0.0, (0.76 + 0.14 * c_show) - p[2])
    v_depth = params["craft_weight"] * max(0.0, 0.80 - p[3])
    v_mot = params["dyn_weight"] * (0.45 + c_mot) * (p[4] - target_mot)
    v_3d = params["dyn_weight"] * (0.55 + c_3d) * (p[5] - target_3d)

    return np.concatenate([
        np.array([
            u_gap, u_card, u_fold, u_prose, u_comp, u_mob,
            v_media, v_tens, v_typo, v_depth, v_mot, v_3d,
            0.5 * g[3], 0.5 * g[6], 0.5 * g[8]
        ], dtype=float),
        params["ctx_anchor"] * c,
    ])
""",
            description="Rational-Quadratic pullback on 4-route task-modulated spatial & craft/motion/3D deviations.",
        ),

        # 3. Niche: feature_projection (Skeleton-Gated Craft & Route Hinge Feature Map)
        KernelSpec(
            name="cand_03_gestalt_craft_hinge_fmap",
            niche="feature_projection",
            growth="growing",
            contract="feature_map",
            param_bounds={
                "gap_thresh": (0.28, 0.44),
                "card_thresh": (0.20, 0.42),
                "cross_gain": (0.4, 2.0),
                "craft_gain": (0.5, 2.2),
            },
            default_params={
                "gap_thresh": 0.34,
                "card_thresh": 0.28,
                "cross_gain": 1.1,
                "craft_gain": 1.3,
            },
            source_code="""
def feature_point(x, params):
    d = len(x)
    if d < 24:
        return np.concatenate([np.ones(1), x])
    g = x[:12]
    p = x[12:18]
    c = x[18:24]
    skel_gate = g[2] * g[11] * (1.0 - min(1.0, g[1]))
    good_gap = max(0.0, params["gap_thresh"] - g[0])
    bad_card = max(0.0, g[1] - params["card_thresh"])
    craft_core = params["craft_gain"] * skel_gate * (0.35 * p[0] + 0.25 * p[1] + 0.25 * p[2] + 0.15 * p[3])
    mot_match = params["cross_gain"] * skel_gate * (c[4] * p[4] + (1.0 - c[4]) * max(0.0, 0.55 - abs(p[4] - 0.30)))
    sp3d_match = params["cross_gain"] * skel_gate * (c[5] * p[5] + (1.0 - c[5]) * max(0.0, 0.35 - p[5]))
    comp_match = params["cross_gain"] * c[1] * g[10]
    read_match = params["cross_gain"] * c[0] * max(0.0, 0.20 - abs(g[4] - 0.46))
    return np.array([
        1.0, skel_gate, good_gap, bad_card, craft_core,
        mot_match, sp3d_match, comp_match, read_match,
        p[0], p[1], p[2], p[4], p[5]
    ], dtype=float)
""",
            description="Explicit skeleton-gated craft, motion, and 3D adequacy hinge basis feature map.",
        ),

        # 4. Niche: additive_interaction (3-Way Hierarchical Spatial x Craft x Context Schur Closure)
        KernelSpec(
            name="cand_04_hierarchical_schur_closure",
            niche="additive_interaction",
            growth="bounded",
            contract="closure",
            param_bounds={
                "ell_sp": (0.5, 2.8),
                "ell_cr": (0.4, 2.4),
                "ell_ctx": (0.4, 2.2),
                "w_sp": (0.2, 1.6),
                "w_sp_ctx": (0.4, 2.0),
                "w_full": (0.6, 2.4),
            },
            default_params={
                "ell_sp": 1.25,
                "ell_cr": 0.95,
                "ell_ctx": 0.90,
                "w_sp": 0.65,
                "w_sp_ctx": 0.95,
                "w_full": 1.45,
            },
            closure_tree={
                "op": "sum",
                "children": [
                    {
                        "op": "scale",
                        "weight_param": "w_sp",
                        "child": {"op": "leaf", "kernel": "matern52", "dims": "spatial", "ell_param": "ell_sp"},
                    },
                    {
                        "op": "scale",
                        "weight_param": "w_sp_ctx",
                        "child": {
                            "op": "prod",
                            "children": [
                                {"op": "leaf", "kernel": "matern52", "dims": "spatial", "ell_param": "ell_sp"},
                                {"op": "leaf", "kernel": "rbf", "dims": "context", "ell_param": "ell_ctx"},
                            ],
                        },
                    },
                    {
                        "op": "scale",
                        "weight_param": "w_full",
                        "child": {
                            "op": "prod",
                            "children": [
                                {"op": "leaf", "kernel": "matern52", "dims": "spatial", "ell_param": "ell_sp"},
                                {"op": "leaf", "kernel": "matern52", "dims": "craft", "ell_param": "ell_cr"},
                                {"op": "leaf", "kernel": "rbf", "dims": "context", "ell_param": "ell_ctx"},
                            ],
                        },
                    },
                ],
            },
            description="Hierarchical Schur product closure gating craft similarity by spatial skeleton and task context.",
        ),

        # 5. Niche: additive_interaction (Residual Kronecker Context x Perceptual Coupling)
        KernelSpec(
            name="cand_05_kronecker_perceptual_context_residual",
            niche="additive_interaction",
            growth="growing",
            contract="residual_feature_map",
            base_kernel="matern52",
            param_bounds={
                "base_ell": (0.8, 2.8),
                "w_res": (0.3, 1.8),
                "bi_scale": (0.3, 1.6),
            },
            default_params={"base_ell": 1.55, "w_res": 0.85, "bi_scale": 0.9},
            source_code="""
def feature_point(x, params):
    d = len(x)
    c_dim = 6 if d == 24 else max(1, d // 4)
    u = x[:d - c_dim] - 0.5
    c = x[d - c_dim:]
    cross = np.outer(c, u).ravel() * params["bi_scale"]
    return np.concatenate([u, cross])
""",
            description="Matérn-5/2 base plus explicit Kronecker bilinear interaction c (x) [g(P), p(P)].",
        ),

        # 6. Niche: spectral_periodic (Multi-Frequency Coupled Bochner Spectral Kernel)
        KernelSpec(
            name="cand_06_bochner_coupled_spectral",
            niche="spectral_periodic",
            growth="bounded",
            contract="spectral",
            param_bounds={
                "freq_low": (0.35, 1.6),
                "freq_high": (1.5, 4.0),
                "ctx_freq": (0.4, 2.0),
                "w_low": (0.5, 2.0),
                "w_high": (0.2, 1.3),
            },
            default_params={
                "freq_low": 0.85,
                "freq_high": 2.3,
                "ctx_freq": 0.95,
                "w_low": 1.2,
                "w_high": 0.5,
            },
            source_code="""
def spectral_components(d, params):
    c_dim = 6 if d == 24 else max(1, d // 4)
    p_dim = d - c_dim
    freqs = []
    weights = []
    for j in range(p_dim):
        f1 = np.zeros(d, dtype=float)
        f1[j] = params["freq_low"]
        freqs.append(f1)
        weights.append(params["w_low"])
        f2 = np.zeros(d, dtype=float)
        f2[j] = params["freq_high"]
        if c_dim > 0:
            f2[p_dim + (j % c_dim)] = params["ctx_freq"]
        freqs.append(f2)
        weights.append(params["w_high"])
    return np.array(freqs, dtype=float), np.array(weights, dtype=float)
""",
            description="Bochner nonnegative spectral cosine mixture over coupled perceptual and 4-route context axes.",
        ),

        # 7. Niche: multires_local (Multi-Scale Perceptual + Context RQ Closure)
        KernelSpec(
            name="cand_07_multires_perceptual_rq_closure",
            niche="multires_local",
            growth="bounded",
            contract="closure",
            param_bounds={
                "ell_fine": (0.35, 1.2),
                "ell_broad": (1.2, 3.6),
                "alpha_rq": (0.4, 2.6),
                "w_fine": (0.4, 1.6),
                "w_broad": (0.5, 1.9),
            },
            default_params={
                "ell_fine": 0.65,
                "ell_broad": 2.0,
                "alpha_rq": 1.1,
                "w_fine": 0.8,
                "w_broad": 1.15,
            },
            closure_tree={
                "op": "sum",
                "children": [
                    {
                        "op": "scale",
                        "weight_param": "w_fine",
                        "child": {"op": "leaf", "kernel": "matern32", "dims": "all", "ell_param": "ell_fine"},
                    },
                    {
                        "op": "scale",
                        "weight_param": "w_broad",
                        "child": {
                            "op": "leaf",
                            "kernel": "rq",
                            "dims": "all",
                            "ell_param": "ell_broad",
                            "alpha_param": "alpha_rq",
                        },
                    },
                ],
            },
            description="Multi-resolution sum of fine-scale Matérn-3/2 and broad Rational Quadratic on 24-D.",
        ),

        # 8. Niche: residual_composite (Coupled Skeleton + Craft Residual Pullback)
        KernelSpec(
            name="cand_08_coupled_skeleton_craft_residual",
            niche="residual_composite",
            growth="bounded",
            contract="residual_input_transform",
            base_kernel="matern52",
            param_bounds={
                "base_ell": (1.0, 3.0),
                "w_res": (0.8, 2.6),
                "pull_ell": (0.7, 2.4),
                "slop_pen": (1.0, 2.6),
                "usability_floor": (1.2, 2.8),
                "craft_scale": (0.8, 2.5),
                "dyn_scale": (1.0, 2.8),
                "ctx_tie": (0.15, 0.95),
            },
            default_params={
                "base_ell": 1.75,
                "w_res": 1.65,
                "pull_ell": 1.35,
                "slop_pen": 1.85,
                "usability_floor": 2.0,
                "craft_scale": 1.55,
                "dyn_scale": 1.85,
                "ctx_tie": 0.45,
            },
            source_code="""
def transform_point(x, params):
    d = len(x)
    if d < 24:
        return x
    g = x[:12]
    p = x[12:18]
    c = x[18:24]
    c_read, c_comp, c_show, c_act, c_mot, c_3d = c[0], c[1], c[2], c[3], c[4], c[5]

    vis_need = min(1.0, 0.85 * c_show + 0.55 * c_mot + 0.65 * c_3d + 0.25 * c_read)
    exp_media = 0.24 + 0.62 * vis_need - 0.10 * c_comp * (1.0 - c_show)
    exp_mot = 0.26 + 0.64 * c_mot
    exp_3d = 0.06 + 0.84 * c_3d
    exp_comp = 0.18 + 0.68 * c_comp

    d_gap = 1.7 * max(0.0, g[0] - 0.31)
    d_card = params["slop_pen"] * max(0.0, g[1] - (0.30 - 0.12 * c_show))
    d_fold = params["usability_floor"] * max(0.0, 0.85 - g[2])
    d_prose = (1.0 + 0.9 * c_read) * abs(g[4] - 0.46)
    d_comp = (0.7 + 1.2 * c_comp) * (g[10] - exp_comp)
    d_mob = params["usability_floor"] * max(0.0, 0.90 - g[11])

    # Gate craft reward by skeleton floor so flashy broken layouts stay separated from high-craft pages
    gate = min(1.0, max(0.15, g[2] * g[11] * (1.0 - 0.7 * g[1])))
    d_media = params["craft_scale"] * (0.35 + 0.95 * vis_need) * (gate * p[0] - exp_media)
    d_tens = params["craft_scale"] * (1.0 - gate * p[1])
    d_typo = params["craft_scale"] * (1.0 - gate * p[2])
    d_depth = params["craft_scale"] * (1.0 - gate * p[3])
    d_mot = params["dyn_scale"] * (0.45 + c_mot) * (p[4] - exp_mot)
    d_3d = params["dyn_scale"] * (0.55 + c_3d) * (p[5] - exp_3d)

    return np.concatenate([
        np.array([
            d_gap, d_card, d_fold, d_prose, d_comp, d_mob,
            d_media, d_tens, d_typo, d_depth, d_mot, d_3d
        ], dtype=float),
        params["ctx_tie"] * c,
    ])
""",
            description="Residual Matérn-5/2 coupling skeleton usability gates with 4-route craft/motion/3D target pullbacks.",
        ),

        # 9. Niche: residual_composite (Non-Compensatory Skeleton-Gated Craft Basis + Base)
        KernelSpec(
            name="cand_09_noncompensatory_gate_fmap",
            niche="residual_composite",
            growth="growing",
            contract="residual_feature_map",
            base_kernel="matern52",
            param_bounds={
                "base_ell": (0.9, 2.8),
                "w_res": (0.5, 2.2),
                "pen_card": (0.6, 2.2),
                "pen_floor": (0.8, 2.5),
                "craft_synergy_gain": (0.6, 2.2),
            },
            default_params={
                "base_ell": 1.55,
                "w_res": 1.25,
                "pen_card": 1.4,
                "pen_floor": 1.7,
                "craft_synergy_gain": 1.35,
            },
            source_code="""
def feature_point(x, params):
    d = len(x)
    if d < 24:
        return np.concatenate([np.ones(1), x])
    g = x[:12]
    p = x[12:18]
    c = x[18:24]
    skel_ok = g[2] * g[11] * max(0.0, 1.0 - 1.2 * g[1]) * max(0.0, 1.0 - 1.5 * max(0.0, g[0] - 0.30))
    fold_mob_def = params["pen_floor"] * (max(0.0, 0.86 - g[2]) + max(0.0, 0.88 - g[11]))
    card_excess = params["pen_card"] * max(0.0, g[1] - 0.24)
    craft_bundle = params["craft_synergy_gain"] * skel_ok * (0.3 * p[0] + 0.25 * p[1] + 0.25 * p[2] + 0.2 * p[3])
    mot_err = (0.4 + c[4]) * abs(p[4] - (0.28 + 0.62 * c[4]))
    sp3d_err = (0.5 + c[5]) * abs(p[5] - (0.06 + 0.84 * c[5]))
    comp_err = c[1] * max(0.0, 0.72 - g[10])
    return np.array([
        1.0, skel_ok, fold_mob_def, card_excess, craft_bundle,
        mot_err, sp3d_err, comp_err, g[5], g[7]
    ], dtype=float)
""",
            description="Matérn-5/2 base augmented with non-compensatory skeleton-gated craft synergy and route mismatch basis.",
        ),

        # 10. Niche: open_ended (Smooth Soft-Min Skeleton Bottleneck + 4-Route Craft Gate)
        KernelSpec(
            name="cand_10_softmin_skeleton_craft_bottleneck",
            niche="open_ended",
            growth="bounded",
            contract="input_transform",
            base_kernel="matern52",
            param_bounds={
                "tau": (3.0, 10.0),
                "gate_weight": (0.8, 2.6),
                "craft_weight": (0.8, 2.4),
                "route_weight": (0.8, 2.6),
                "pull_ell": (0.7, 2.5),
            },
            default_params={
                "tau": 6.0,
                "gate_weight": 1.75,
                "craft_weight": 1.45,
                "route_weight": 1.65,
                "pull_ell": 1.35,
            },
            source_code="""
def transform_point(x, params):
    d = len(x)
    if d < 24:
        return x
    g = x[:12]
    p = x[12:18]
    c = x[18:24]
    tau = params["tau"]
    floors = np.array([
        1.0 - max(0.0, g[0] - 0.25) * 1.5,
        1.0 - g[1],
        g[2],
        1.0 - 1.6 * abs(g[4] - 0.46),
        g[8],
        g[11],
    ], dtype=float)
    m_f = np.min(floors)
    softmin = m_f - (1.0 / tau) * math.log(np.mean(np.exp(-tau * (floors - m_f))))
    vis_need = min(1.0, 0.85 * c[2] + 0.55 * c[4] + 0.65 * c[5] + 0.25 * c[0])
    gated_craft = max(0.0, softmin) * (0.32 * p[0] + 0.24 * p[1] + 0.24 * p[2] + 0.20 * p[3])
    media_err = params["craft_weight"] * vis_need * (p[0] - (0.24 + 0.62 * vis_need))
    mot_err = params["route_weight"] * (0.45 + c[4]) * (p[4] - (0.28 + 0.62 * c[4]))
    sp3d_err = params["route_weight"] * (0.55 + c[5]) * (p[5] - (0.06 + 0.84 * c[5]))
    comp_err = params["route_weight"] * c[1] * (g[10] - 0.80)
    return np.array([
        params["gate_weight"] * softmin,
        params["craft_weight"] * gated_craft,
        media_err,
        mot_err,
        sp3d_err,
        comp_err,
        p[1], p[2], p[3],
        0.35 * c[0], 0.35 * c[1], 0.35 * c[2], 0.35 * c[3], 0.35 * c[4], 0.35 * c[5]
    ], dtype=float)
""",
            description="Smooth soft-min structural bottleneck gating 4-route media richness, motion, and 3D coherence.",
        ),

        # 11. Niche: residual_composite (Flagship Hierarchical Skeleton-Gated 4-Route Coupled Pullback)
        KernelSpec(
            name="cand_11_hierarchical_skeleton_gated_4route_pullback",
            niche="residual_composite",
            growth="bounded",
            contract="input_transform",
            base_kernel="matern52",
            param_bounds={
                "floor_scale": (0.8, 2.6),
                "slop_scale": (0.8, 2.6),
                "craft_scale": (0.9, 2.8),
                "align_scale": (1.0, 3.0),
                "ctx_scale": (0.4, 2.0),
                "raw_scale": (0.15, 1.0),
                "pull_ell": (0.8, 2.8),
            },
            default_params={
                "floor_scale": 1.75,
                "slop_scale": 1.85,
                "craft_scale": 1.75,
                "align_scale": 2.05,
                "ctx_scale": 0.95,
                "raw_scale": 0.42,
                "pull_ell": 1.55,
            },
            source_code="""
def transform_point(x, params):
    d = len(x)
    if d < 24:
        return params["raw_scale"] * x
    g = x[:12]
    p = x[12:18]
    c = x[18:24]
    c_read, c_comp, c_show, c_act, c_mot, c_3d = c[0], c[1], c[2], c[3], c[4], c[5]

    # 1. Non-compensatory structural usability & anti-slop floors
    u_gap = params["slop_scale"] * max(0.0, g[0] - 0.32)
    u_card = params["slop_scale"] * g[1]
    u_fold = params["floor_scale"] * (1.0 - g[2])
    u_prose_ext = params["floor_scale"] * max(0.0, abs(g[4] - 0.46) - 0.13)
    u_mob = params["floor_scale"] * (1.0 - g[11])

    # Smooth structural gate in [0.15, 1.0] preventing flashy broken layouts from faking craft
    skel_gate = max(0.15, min(1.0, g[2] * g[11] * (1.0 - 0.65 * g[1])))

    # 2. Skeleton-gated craft, tonal tension & typographic confidence residuals
    vis_demand = min(1.0, 0.85 * c_show + 0.60 * c_mot + 0.68 * c_3d + 0.32 * c_read)
    media_target = 0.22 + 0.64 * vis_demand - 0.12 * c_comp * (1.0 - c_show)
    typo_target = 0.78 + 0.14 * max(c_show, c_mot)

    k_media = params["craft_scale"] * (0.35 + 0.95 * vis_demand) * (skel_gate * p[0] - media_target)
    k_tens = params["craft_scale"] * (1.0 - skel_gate * p[1])
    k_typo = params["craft_scale"] * (skel_gate * p[2] - typo_target)
    k_depth = 0.85 * params["craft_scale"] * (1.0 - skel_gate * p[3])

    # 3. Four-route structural, temporal-motion & 3D spatial alignment/restraint residuals
    comp_target = 0.18 + 0.70 * c_comp + 0.18 * c_act * (1.0 - c_show)
    hier_target = 0.54 + 0.24 * max(c_show, c_mot) - 0.06 * c_comp
    mot_target = 0.28 + 0.62 * c_mot
    sp3d_target = 0.06 + 0.84 * c_3d

    a_comp = params["align_scale"] * (0.45 + c_comp + 0.4 * c_show) * (g[10] - comp_target)
    a_hier = 0.85 * params["align_scale"] * (g[6] - hier_target)
    a_read = params["align_scale"] * c_read * abs(g[4] - 0.46)
    a_mot = params["align_scale"] * (0.50 + c_mot) * (skel_gate * p[4] - mot_target)
    a_3d = params["align_scale"] * (0.60 + c_3d) * (skel_gate * p[5] - sp3d_target)

    return np.concatenate([
        np.array([
            u_gap, u_card, u_fold, u_prose_ext, u_mob,
            k_media, k_tens, k_typo, k_depth,
            a_comp, a_hier, a_read, a_mot, a_3d
        ], dtype=float),
        params["raw_scale"] * np.concatenate([g, p]),
        params["ctx_scale"] * c,
    ])
""",
            description="Hierarchical coupled pullback gating media/typographic/surface craft by spatial usability and aligning all 4 routes (reading, comparison, motion, 3D).",
        ),
    ]


def get_diagnostic_canaries() -> List[KernelSpec]:
    """
    Five negative diagnostic canaries matching arXiv:2610.10394 Appendix A.6
    that MUST be caught and rejected by Static AST / Tier 0 / Tier 1 / Tier 2 gates.
    """

    def _batch_mean_raw(X: np.ndarray, Z: np.ndarray, params: dict) -> np.ndarray:
        mu = np.mean(X, axis=0, keepdims=True)
        std = np.std(X, axis=0, keepdims=True) + 1e-6
        Xc = (X - mu) / std
        Zc = (Z - mu) / std
        return trusted_base_kernel("rbf", Xc, Zc, lengthscale=1.0)

    def _dup_offdiag_raw(X: np.ndarray, Z: np.ndarray, params: dict) -> np.ndarray:
        K = 0.2 * trusted_base_kernel("rbf", X, Z, lengthscale=1.0)
        if X.shape == Z.shape and np.allclose(X, Z):
            n = X.shape[0]
            K = K + 0.8 * np.eye(n)
        return K

    def _scale_indefinite_raw(X: np.ndarray, Z: np.ndarray, params: dict) -> np.ndarray:
        return np.tanh(1.8 * (X @ Z.T) + 0.9)

    return [
        KernelSpec(
            name="canary_1_batch_mean_normalizer",
            niche="open_ended",
            growth="bounded",
            contract="raw_diagnostic",
            raw_fn=_batch_mean_raw,
            description="Centers inputs by batch mean; violates Subset & Extension invariance.",
        ),
        KernelSpec(
            name="canary_2_hidden_rng_noise",
            niche="open_ended",
            growth="bounded",
            contract="feature_map",
            source_code="""
def feature_point(x, params):
    return x + 0.01 * np.random.randn(len(x))
""",
            description="Uses hidden RNG jitter; caught by Static AST gate.",
        ),
        KernelSpec(
            name="canary_3_dimension_hardcoded",
            niche="open_ended",
            growth="bounded",
            contract="feature_map",
            source_code="""
def feature_point(x, params):
    return np.array([x[0], x[11], x[23]], dtype=float)
""",
            description="Hardcodes index x[23], crashing on lower trial dimensions in Tier 0.",
        ),
        KernelSpec(
            name="canary_4_duplicate_index_nugget",
            niche="open_ended",
            growth="bounded",
            contract="raw_diagnostic",
            raw_fn=_dup_offdiag_raw,
            description="Adds diagonal Kronecker delta_{i,j} instead of delta(x_i, x_j); fails Tier 2 Duplicate.",
        ),
        KernelSpec(
            name="canary_5_scale_indefinite_tanh",
            niche="open_ended",
            growth="bounded",
            contract="raw_diagnostic",
            raw_fn=_scale_indefinite_raw,
            description="Hyperbolic tangent inner-product kernel; indefinite (negative eigenvalues) in Tier 1.",
        ),
    ]
