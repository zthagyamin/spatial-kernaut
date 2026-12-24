"""
Spatial-Kernaut v2 Coupled 24-D Feature & All-4-Routes Task-Context Schema.

Defines the 24-dimensional normalized input space z = [g(P), p(P), c(T)] in [0, 1]^24:
- g(P) in [0, 1]^12 (indices 0..11): Color-hue and topic-invariant high-level spatial
  composition, whitespace, Gestalt grouping, proportion, and multi-viewport reflow
  measured deterministically from live browser DOM rendering (1440x900, 390x844, 320x568).
- p(P) in [0, 1]^6 (indices 12..17): High-craft visual materiality, tonal/chromatic tension,
  display typographic confidence, form-free surface depth, temporal/scroll motion choreography
  with reduced-motion parity, and real-time 3D spatial coherence (drag + hotspot + reset).
- c(T) in [0, 1]^6 (indices 18..23): Task-demand profile derived from a user's plain-language
  request across all 4 adaptive-frontend-design routes (functional-reading, brand-editorial,
  video-motion, realtime-spatial), isomorphic to the context/intervention coordinates in
  GlucoseBench (arXiv:2610.10394 Sec. 4.3.4).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

SPATIAL_FEATURE_NAMES: List[str] = [
    "intra_inter_gap_ratio",          # g0: median(intra_gap)/(median(intra_gap)+median(inter_gap)); lower (~0.14-0.36) = clear Gestalt grouping
    "box_card_enclosure_rate",        # g1: share of static prose enclosed in homogenized multi-card peer grids (exempting interactive panels, pills, choice cards & tables)
    "first_fold_unit_integrity",      # g2: primary task unit arrival & unsevered completeness within effective 1440x900 first viewport
    "figure_ground_openness",         # g3: effective open breathing space ratio across active key-page bands
    "prose_measure_ratio",            # g4: primary reading-column line width / 1440px (~0.40-0.55 corresponds to ~580-790px comfortable measure)
    "multi_width_differentiation",    # g5: width differentiation across content roles (prose vs wide table/media/stage), FND-04
    "typographic_hierarchy_span",     # g6: normalized log scale & weight contrast between primary/section headings and body text, FND-09
    "section_rhythm_diversity",       # g7: bounded variation in section heights & densities across page flow (0 = monotonous clone rows), FND-06
    "axis_alignment_coherence",       # g8: concentration of block start/center X-coordinates onto shared structural alignment rails, FND-03/05
    "media_caption_coupling",         # g9: spatial proximity & viewport co-visibility between visual media/stages/tables and captions/controls
    "parallel_comparison_density",    # g10: structured multi-column/tabular aligned-attribute density in primary working region, SCN-04
    "mobile_reflow_integrity",        # g11: composite responsive adaptation across 390x844 & 320x568 (zero overflow, readable text, clean reflow)
]

CRAFT_MOTION_FEATURE_NAMES: List[str] = [
    "media_surface_richness",         # p0: rendered pixel luminance entropy + local micro-texture density + tonal span on primary visual anchors
    "tonal_chromatic_tension",        # p1: multi-tier ink/surface contrast + disciplined 60-30-10 focal chroma tension (penalizing AI purple slop)
    "display_typographic_confidence", # p2: CJK- & warmth-aware display h1 scale, natural/intentional tracking, flexible eyebrow/badge cues & voice pairing
    "surface_depth_craft",            # p3: style-agnostic surface articulation honoring BOTH warm tactile rounded surfaces/pills AND crisp directional hairlines
    "motion_choreography_integrity",  # p4: multi-act scroll/stage progression + playback control + prefers-reduced-motion parity (route-calibrated)
    "spatial_3d_coherence",           # p5: interactive WebGL/3D stage silhouette response + semantic DOM hotspot readout + overview reset + mobile framing
]

PERCEPTUAL_FEATURE_NAMES: List[str] = SPATIAL_FEATURE_NAMES + CRAFT_MOTION_FEATURE_NAMES

TASK_CONTEXT_NAMES: List[str] = [
    "ctx_continuous_reading",         # c0: long-form explanation, documentation, CJK archival essay (SCN-01, SCN-02, SCN-03)
    "ctx_parallel_comparison",        # c1: multi-item attribute comparison, filtering, batch workbench (SCN-04, SCN-08 specs)
    "ctx_narrative_showcase",         # c2: brand/craft identity, visual curation, studio photography materiality (SCN-06, SCN-07, SCN-08)
    "ctx_immediate_action",           # c3: direct input, planning, interactive tryout, stepwise application (SCN-01, SCN-03, SCN-05)
    "ctx_temporal_motion_story",      # c4: camera/stage scrollytelling, chaptered reveal, audio-visual launch narrative (SCN-09, SCN-11)
    "ctx_realtime_spatial_3d",        # c5: 360/exploded 3D structural inspection, spatial camera navigation & hotspot readout (SCN-10, SCN-11)
]

ALL_FEATURE_NAMES: List[str] = PERCEPTUAL_FEATURE_NAMES + TASK_CONTEXT_NAMES

SPATIAL_DIM: int = len(SPATIAL_FEATURE_NAMES)         # 12
CRAFT_DIM: int = len(CRAFT_MOTION_FEATURE_NAMES)      # 6
PERCEPTUAL_DIM: int = len(PERCEPTUAL_FEATURE_NAMES)   # 18
CONTEXT_DIM: int = len(TASK_CONTEXT_NAMES)            # 6
TOTAL_DIM: int = len(ALL_FEATURE_NAMES)               # 24


@dataclass(frozen=True)
class ArchetypeProfile:
    code: str
    name_zh: str
    route: str
    split_group: str  # "train_val" or "sealed_test"
    context_vector: Tuple[float, float, float, float, float, float]
    # Approximate healthy intervals (low, ideal, high) per g0..g11 & p0..p5 used ONLY for
    # human-readable diagnostic explanations after GP counterfactual attribution (never hard-coded into kernels).
    reference_windows: Dict[str, Tuple[float, float, float]]


ARCHETYPE_PROFILES: Dict[str, ArchetypeProfile] = {
    # =========================================================================
    # META-TRAIN & META-VAL ARCHETYPES (7 archetypes: SCN-02..07, SCN-11)
    # =========================================================================
    "SCN-02": ArchetypeProfile(
        code="SCN-02",
        name_zh="可追溯中英混排深度长文与版式专论",
        route="functional-reading",
        split_group="train_val",
        context_vector=(0.95, 0.25, 0.34, 0.20, 0.08, 0.04),
        reference_windows={
            "intra_inter_gap_ratio": (0.04, 0.24, 0.38),
            "box_card_enclosure_rate": (0.00, 0.08, 0.26),
            "first_fold_unit_integrity": (0.72, 0.90, 1.00),
            "figure_ground_openness": (0.36, 0.48, 0.64),
            "prose_measure_ratio": (0.38, 0.47, 0.56),
            "multi_width_differentiation": (0.20, 0.42, 0.98),
            "typographic_hierarchy_span": (0.48, 0.68, 0.96),
            "section_rhythm_diversity": (0.20, 0.46, 0.96),
            "axis_alignment_coherence": (0.74, 0.88, 1.00),
            "media_caption_coupling": (0.76, 0.92, 1.00),
            "parallel_comparison_density": (0.00, 0.26, 0.72),
            "mobile_reflow_integrity": (0.82, 0.96, 1.00),
            "media_surface_richness": (0.48, 0.78, 0.98),
            "tonal_chromatic_tension": (0.66, 0.86, 1.00),
            "display_typographic_confidence": (0.72, 0.90, 1.00),
            "surface_depth_craft": (0.64, 0.84, 1.00),
            "motion_choreography_integrity": (0.12, 0.30, 0.58),
            "spatial_3d_coherence": (0.00, 0.08, 0.28),
        },
    ),
    "SCN-03": ArchetypeProfile(
        code="SCN-03",
        name_zh="可尝试可比较的交互解释与教学界面",
        route="functional-reading",
        split_group="train_val",
        context_vector=(0.78, 0.45, 0.18, 0.84, 0.22, 0.06),
        reference_windows={
            "intra_inter_gap_ratio": (0.04, 0.25, 0.40),
            "box_card_enclosure_rate": (0.00, 0.18, 0.40),
            "first_fold_unit_integrity": (0.78, 0.92, 1.00),
            "figure_ground_openness": (0.26, 0.38, 0.56),
            "prose_measure_ratio": (0.36, 0.48, 0.58),
            "multi_width_differentiation": (0.20, 0.42, 0.98),
            "typographic_hierarchy_span": (0.40, 0.62, 0.94),
            "section_rhythm_diversity": (0.20, 0.42, 0.96),
            "axis_alignment_coherence": (0.76, 0.90, 1.00),
            "media_caption_coupling": (0.78, 0.92, 1.00),
            "parallel_comparison_density": (0.24, 0.56, 1.00),
            "mobile_reflow_integrity": (0.82, 0.95, 1.00),
            "media_surface_richness": (0.36, 0.68, 0.98),
            "tonal_chromatic_tension": (0.64, 0.84, 1.00),
            "display_typographic_confidence": (0.64, 0.84, 1.00),
            "surface_depth_craft": (0.62, 0.84, 1.00),
            "motion_choreography_integrity": (0.16, 0.38, 0.68),
            "spatial_3d_coherence": (0.00, 0.08, 0.30),
        },
    ),
    "SCN-04": ArchetypeProfile(
        code="SCN-04",
        name_zh="精密紧凑的高对比参数对比与工作台",
        route="functional-reading",
        split_group="train_val",
        context_vector=(0.20, 0.96, 0.14, 0.78, 0.06, 0.02),
        reference_windows={
            "intra_inter_gap_ratio": (0.04, 0.26, 0.40),
            "box_card_enclosure_rate": (0.00, 0.18, 0.42),
            "first_fold_unit_integrity": (0.78, 0.94, 1.00),
            "figure_ground_openness": (0.18, 0.32, 0.50),
            "prose_measure_ratio": (0.34, 0.48, 0.66),
            "multi_width_differentiation": (0.22, 0.46, 0.98),
            "typographic_hierarchy_span": (0.34, 0.56, 0.92),
            "section_rhythm_diversity": (0.18, 0.42, 0.96),
            "axis_alignment_coherence": (0.78, 0.92, 1.00),
            "media_caption_coupling": (0.78, 0.92, 1.00),
            "parallel_comparison_density": (0.60, 0.86, 1.00),
            "mobile_reflow_integrity": (0.80, 0.94, 1.00),
            "media_surface_richness": (0.10, 0.48, 0.92),
            "tonal_chromatic_tension": (0.70, 0.88, 1.00),
            "display_typographic_confidence": (0.68, 0.86, 1.00),
            "surface_depth_craft": (0.68, 0.86, 1.00),
            "motion_choreography_integrity": (0.12, 0.28, 0.56),
            "spatial_3d_coherence": (0.00, 0.06, 0.25),
        },
    ),
    "SCN-05": ArchetypeProfile(
        code="SCN-05",
        name_zh="移动端优先与今日行动紧凑工具",
        route="functional-reading",
        split_group="train_val",
        context_vector=(0.20, 0.30, 0.14, 0.95, 0.08, 0.02),
        reference_windows={
            "intra_inter_gap_ratio": (0.04, 0.25, 0.38),
            "box_card_enclosure_rate": (0.00, 0.18, 0.42),
            "first_fold_unit_integrity": (0.82, 0.95, 1.00),
            "figure_ground_openness": (0.26, 0.40, 0.56),
            "prose_measure_ratio": (0.36, 0.48, 0.58),
            "multi_width_differentiation": (0.16, 0.38, 0.98),
            "typographic_hierarchy_span": (0.34, 0.56, 0.92),
            "section_rhythm_diversity": (0.18, 0.40, 0.96),
            "axis_alignment_coherence": (0.78, 0.90, 1.00),
            "media_caption_coupling": (0.75, 0.90, 1.00),
            "parallel_comparison_density": (0.20, 0.50, 1.00),
            "mobile_reflow_integrity": (0.84, 0.96, 1.00),
            "media_surface_richness": (0.12, 0.46, 0.92),
            "tonal_chromatic_tension": (0.64, 0.84, 1.00),
            "display_typographic_confidence": (0.62, 0.82, 1.00),
            "surface_depth_craft": (0.64, 0.84, 1.00),
            "motion_choreography_integrity": (0.12, 0.28, 0.56),
            "spatial_3d_coherence": (0.00, 0.06, 0.25),
        },
    ),
    "SCN-06": ArchetypeProfile(
        code="SCN-06",
        name_zh="产品证据推进的品牌叙事着陆页",
        route="brand-editorial",
        split_group="train_val",
        context_vector=(0.32, 0.30, 0.94, 0.46, 0.38, 0.08),
        reference_windows={
            "intra_inter_gap_ratio": (0.04, 0.24, 0.38),
            "box_card_enclosure_rate": (0.00, 0.14, 0.34),
            "first_fold_unit_integrity": (0.74, 0.90, 1.00),
            "figure_ground_openness": (0.38, 0.56, 0.72),
            "prose_measure_ratio": (0.34, 0.45, 0.56),
            "multi_width_differentiation": (0.24, 0.48, 0.98),
            "typographic_hierarchy_span": (0.52, 0.76, 0.98),
            "section_rhythm_diversity": (0.24, 0.50, 0.96),
            "axis_alignment_coherence": (0.72, 0.86, 1.00),
            "media_caption_coupling": (0.78, 0.92, 1.00),
            "parallel_comparison_density": (0.12, 0.42, 1.00),
            "mobile_reflow_integrity": (0.82, 0.95, 1.00),
            "media_surface_richness": (0.60, 0.84, 1.00),
            "tonal_chromatic_tension": (0.72, 0.90, 1.00),
            "display_typographic_confidence": (0.74, 0.92, 1.00),
            "surface_depth_craft": (0.70, 0.88, 1.00),
            "motion_choreography_integrity": (0.24, 0.58, 0.90),
            "spatial_3d_coherence": (0.00, 0.12, 0.42),
        },
    ),
    "SCN-07": ArchetypeProfile(
        code="SCN-07",
        name_zh="有策展立场的编辑杂志专题与画册",
        route="brand-editorial",
        split_group="train_val",
        context_vector=(0.48, 0.18, 0.96, 0.16, 0.32, 0.06),
        reference_windows={
            "intra_inter_gap_ratio": (0.04, 0.22, 0.36),
            "box_card_enclosure_rate": (0.00, 0.10, 0.28),
            "first_fold_unit_integrity": (0.72, 0.88, 1.00),
            "figure_ground_openness": (0.42, 0.60, 0.76),
            "prose_measure_ratio": (0.34, 0.45, 0.56),
            "multi_width_differentiation": (0.26, 0.48, 0.98),
            "typographic_hierarchy_span": (0.52, 0.76, 0.98),
            "section_rhythm_diversity": (0.26, 0.52, 0.96),
            "axis_alignment_coherence": (0.72, 0.88, 1.00),
            "media_caption_coupling": (0.80, 0.94, 1.00),
            "parallel_comparison_density": (0.00, 0.28, 0.76),
            "mobile_reflow_integrity": (0.82, 0.95, 1.00),
            "media_surface_richness": (0.64, 0.86, 1.00),
            "tonal_chromatic_tension": (0.72, 0.90, 1.00),
            "display_typographic_confidence": (0.76, 0.94, 1.00),
            "surface_depth_craft": (0.70, 0.88, 1.00),
            "motion_choreography_integrity": (0.22, 0.52, 0.86),
            "spatial_3d_coherence": (0.00, 0.10, 0.36),
        },
    ),
    "SCN-11": ArchetypeProfile(
        code="SCN-11",
        name_zh="空间路径推进的沉浸式数字展览",
        route="realtime-spatial",
        split_group="train_val",
        context_vector=(0.28, 0.16, 0.74, 0.42, 0.78, 0.88),
        reference_windows={
            "intra_inter_gap_ratio": (0.04, 0.24, 0.38),
            "box_card_enclosure_rate": (0.00, 0.12, 0.32),
            "first_fold_unit_integrity": (0.74, 0.90, 1.00),
            "figure_ground_openness": (0.32, 0.50, 0.70),
            "prose_measure_ratio": (0.32, 0.44, 0.56),
            "multi_width_differentiation": (0.26, 0.48, 0.98),
            "typographic_hierarchy_span": (0.48, 0.70, 0.96),
            "section_rhythm_diversity": (0.24, 0.48, 0.96),
            "axis_alignment_coherence": (0.72, 0.86, 1.00),
            "media_caption_coupling": (0.78, 0.92, 1.00),
            "parallel_comparison_density": (0.05, 0.32, 0.84),
            "mobile_reflow_integrity": (0.80, 0.94, 1.00),
            "media_surface_richness": (0.64, 0.86, 1.00),
            "tonal_chromatic_tension": (0.72, 0.90, 1.00),
            "display_typographic_confidence": (0.72, 0.88, 1.00),
            "surface_depth_craft": (0.70, 0.88, 1.00),
            "motion_choreography_integrity": (0.70, 0.88, 1.00),
            "spatial_3d_coherence": (0.72, 0.90, 1.00),
        },
    ),

    # =========================================================================
    # SEALED HELD-OUT TEST ARCHETYPES (4 unseen archetypes across ALL 4 routes!)
    # Withheld 100% from kernel search, hyperparameter fitting, and GP support set.
    # =========================================================================
    "SCN-01": ArchetypeProfile(
        code="SCN-01",
        name_zh="清楚可信的文档指南与核对申请流程",
        route="functional-reading",
        split_group="sealed_test",
        context_vector=(0.52, 0.26, 0.10, 0.92, 0.06, 0.02),
        reference_windows={
            "intra_inter_gap_ratio": (0.04, 0.25, 0.38),
            "box_card_enclosure_rate": (0.00, 0.16, 0.38),
            "first_fold_unit_integrity": (0.80, 0.94, 1.00),
            "figure_ground_openness": (0.26, 0.42, 0.58),
            "prose_measure_ratio": (0.36, 0.48, 0.58),
            "multi_width_differentiation": (0.16, 0.38, 0.98),
            "typographic_hierarchy_span": (0.36, 0.56, 0.92),
            "section_rhythm_diversity": (0.18, 0.40, 0.96),
            "axis_alignment_coherence": (0.78, 0.92, 1.00),
            "media_caption_coupling": (0.76, 0.90, 1.00),
            "parallel_comparison_density": (0.16, 0.44, 1.00),
            "mobile_reflow_integrity": (0.84, 0.96, 1.00),
            "media_surface_richness": (0.12, 0.44, 0.92),
            "tonal_chromatic_tension": (0.64, 0.84, 1.00),
            "display_typographic_confidence": (0.64, 0.84, 1.00),
            "surface_depth_craft": (0.64, 0.84, 1.00),
            "motion_choreography_integrity": (0.12, 0.28, 0.56),
            "spatial_3d_coherence": (0.00, 0.06, 0.25),
        },
    ),
    "SCN-08": ArchetypeProfile(
        code="SCN-08",
        name_zh="以物件事实建立判断的高转化质感产品详情",
        route="brand-editorial",
        split_group="sealed_test",
        context_vector=(0.36, 0.62, 0.90, 0.48, 0.24, 0.08),
        reference_windows={
            "intra_inter_gap_ratio": (0.04, 0.24, 0.38),
            "box_card_enclosure_rate": (0.00, 0.14, 0.34),
            "first_fold_unit_integrity": (0.74, 0.90, 1.00),
            "figure_ground_openness": (0.36, 0.54, 0.72),
            "prose_measure_ratio": (0.34, 0.46, 0.56),
            "multi_width_differentiation": (0.26, 0.48, 0.98),
            "typographic_hierarchy_span": (0.50, 0.72, 0.98),
            "section_rhythm_diversity": (0.26, 0.52, 0.96),
            "axis_alignment_coherence": (0.74, 0.88, 1.00),
            "media_caption_coupling": (0.80, 0.94, 1.00),
            "parallel_comparison_density": (0.34, 0.64, 1.00),
            "mobile_reflow_integrity": (0.82, 0.95, 1.00),
            "media_surface_richness": (0.64, 0.86, 1.00),
            "tonal_chromatic_tension": (0.72, 0.90, 1.00),
            "display_typographic_confidence": (0.74, 0.92, 1.00),
            "surface_depth_craft": (0.70, 0.88, 1.00),
            "motion_choreography_integrity": (0.22, 0.48, 0.84),
            "spatial_3d_coherence": (0.00, 0.10, 0.36),
        },
    ),
    "SCN-09": ArchetypeProfile(
        code="SCN-09",
        name_zh="镜头与文字共同工作的分幕发布专题",
        route="video-motion",
        split_group="sealed_test",
        context_vector=(0.30, 0.34, 0.82, 0.38, 0.96, 0.14),
        reference_windows={
            "intra_inter_gap_ratio": (0.04, 0.24, 0.38),
            "box_card_enclosure_rate": (0.00, 0.12, 0.32),
            "first_fold_unit_integrity": (0.74, 0.90, 1.00),
            "figure_ground_openness": (0.34, 0.52, 0.70),
            "prose_measure_ratio": (0.32, 0.44, 0.56),
            "multi_width_differentiation": (0.26, 0.48, 0.98),
            "typographic_hierarchy_span": (0.54, 0.78, 0.98),
            "section_rhythm_diversity": (0.26, 0.52, 0.96),
            "axis_alignment_coherence": (0.72, 0.88, 1.00),
            "media_caption_coupling": (0.80, 0.94, 1.00),
            "parallel_comparison_density": (0.16, 0.44, 1.00),
            "mobile_reflow_integrity": (0.80, 0.94, 1.00),
            "media_surface_richness": (0.64, 0.88, 1.00),
            "tonal_chromatic_tension": (0.74, 0.92, 1.00),
            "display_typographic_confidence": (0.76, 0.94, 1.00),
            "surface_depth_craft": (0.70, 0.90, 1.00),
            "motion_choreography_integrity": (0.76, 0.92, 1.00),
            "spatial_3d_coherence": (0.00, 0.14, 0.42),
        },
    ),
    "SCN-10": ArchetypeProfile(
        code="SCN-10",
        name_zh="能检查结构的实时3D产品空间",
        route="realtime-spatial",
        split_group="sealed_test",
        context_vector=(0.24, 0.52, 0.68, 0.74, 0.36, 0.96),
        reference_windows={
            "intra_inter_gap_ratio": (0.04, 0.24, 0.38),
            "box_card_enclosure_rate": (0.00, 0.14, 0.34),
            "first_fold_unit_integrity": (0.76, 0.92, 1.00),
            "figure_ground_openness": (0.28, 0.46, 0.66),
            "prose_measure_ratio": (0.32, 0.45, 0.58),
            "multi_width_differentiation": (0.26, 0.48, 0.98),
            "typographic_hierarchy_span": (0.46, 0.68, 0.96),
            "section_rhythm_diversity": (0.22, 0.46, 0.96),
            "axis_alignment_coherence": (0.74, 0.88, 1.00),
            "media_caption_coupling": (0.80, 0.94, 1.00),
            "parallel_comparison_density": (0.26, 0.56, 1.00),
            "mobile_reflow_integrity": (0.80, 0.94, 1.00),
            "media_surface_richness": (0.64, 0.86, 1.00),
            "tonal_chromatic_tension": (0.72, 0.90, 1.00),
            "display_typographic_confidence": (0.72, 0.88, 1.00),
            "surface_depth_craft": (0.70, 0.88, 1.00),
            "motion_choreography_integrity": (0.24, 0.54, 0.90),
            "spatial_3d_coherence": (0.78, 0.94, 1.00),
        },
    ),
}
