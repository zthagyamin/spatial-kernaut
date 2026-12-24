"""
Deterministic Plain-Language Intent-to-Task-Context Router (Spatial-Kernaut v2).

Maps a non-designer's 1-sentence natural-language webpage request T to:
  - 6-D task-demand context vector c(T) in [0, 1]^6:
      [ctx_continuous_reading, ctx_parallel_comparison, ctx_narrative_showcase,
       ctx_immediate_action, ctx_temporal_motion_story, ctx_realtime_spatial_3d]
  - Closest adaptive-frontend-design scene archetype (SCN-01 .. SCN-11) and route
    across all 4 routes (`functional-reading`, `brand-editorial`, `video-motion`, `realtime-spatial`).
"""

from __future__ import annotations

from typing import Any, Dict, List, Tuple

import numpy as np

from extractor.schema import ARCHETYPE_PROFILES

READING_KEYWORDS: Tuple[Tuple[str, float], ...] = (
    ("长文", 0.50),
    ("科普", 0.52),
    ("讲解", 0.45),
    ("手册", 0.45),
    ("文档", 0.46),
    ("指南", 0.36),
    ("教程", 0.36),
    ("文章", 0.44),
    ("排版史", 0.42),
    ("行长", 0.32),
    ("混排", 0.32),
    ("图文", 0.32),
    ("阅读", 0.44),
    ("专论", 0.44),
    ("博客", 0.36),
    ("论文", 0.42),
    ("guide", 0.38),
    ("essay", 0.48),
    ("documentation", 0.46),
    ("monograph", 0.46),
)

COMPARISON_KEYWORDS: Tuple[Tuple[str, float], ...] = (
    ("对比", 0.56),
    ("比较", 0.50),
    ("选型", 0.54),
    ("价格", 0.34),
    ("显存", 0.30),
    ("参数", 0.32),
    ("规格", 0.32),
    ("尺寸材质", 0.30),
    ("尺寸", 0.22),
    ("三款", 0.38),
    ("多款", 0.36),
    ("不同", 0.24),
    ("横向", 0.36),
    ("表格", 0.36),
    ("筛选", 0.36),
    ("选购", 0.28),
    ("compare", 0.52),
    ("benchmark", 0.46),
    ("pricing", 0.36),
    ("matrix", 0.36),
)

SHOWCASE_KEYWORDS: Tuple[Tuple[str, float], ...] = (
    ("工坊", 0.48),
    ("工艺", 0.46),
    ("器具", 0.38),
    ("器物", 0.46),
    ("品牌", 0.48),
    ("展示", 0.36),
    ("作品集", 0.56),
    ("画册", 0.54),
    ("杂志", 0.48),
    ("策展", 0.52),
    ("摄影", 0.42),
    ("手冲", 0.32),
    ("黄铜", 0.28),
    ("胡桃木", 0.28),
    ("钛金属", 0.32),
    ("铝壳", 0.22),
    ("滤杯", 0.24),
    ("新款", 0.28),
    ("专题", 0.34),
    ("官网", 0.38),
    ("展览", 0.42),
    ("展厅", 0.42),
    ("studio", 0.42),
    ("portfolio", 0.54),
    ("editorial", 0.48),
    ("craft", 0.46),
)

ACTION_KEYWORDS: Tuple[Tuple[str, float], ...] = (
    ("申请", 0.56),
    ("申报", 0.52),
    ("办理", 0.48),
    ("核对", 0.46),
    ("材料清单", 0.42),
    ("表单", 0.50),
    ("工具", 0.40),
    ("小工具", 0.46),
    ("计划", 0.52),
    ("待办", 0.54),
    ("打卡", 0.48),
    ("今日", 0.42),
    ("交互", 0.42),
    ("尝试", 0.38),
    ("实验", 0.34),
    ("计算", 0.36),
    ("选购", 0.28),
    ("试听", 0.22),
    ("点击", 0.28),
    ("一键", 0.26),
    ("拖动", 0.26),
    ("预约", 0.46),
    ("calculator", 0.44),
    ("planner", 0.50),
    ("apply", 0.48),
)

MOTION_STORY_KEYWORDS: Tuple[Tuple[str, float], ...] = (
    ("分幕", 0.62),
    ("随着滚动", 0.58),
    ("滚动叙事", 0.62),
    ("滚动展示", 0.52),
    ("滚动", 0.38),
    ("发布专题", 0.54),
    ("发布会", 0.52),
    ("发布", 0.34),
    ("动态降噪", 0.32),
    ("波形", 0.36),
    ("样音", 0.34),
    ("试听", 0.32),
    ("声学", 0.26),
    ("录音机", 0.24),
    ("镜头", 0.48),
    ("短片", 0.48),
    ("视频", 0.46),
    ("剧场", 0.46),
    ("章节推进", 0.48),
    ("动效", 0.40),
    ("漫游", 0.38),
    ("空间路径", 0.44),
    ("数字展览", 0.38),
    ("数字展厅", 0.38),
    ("scrollytelling", 0.68),
    ("launch", 0.44),
    ("cinema", 0.52),
    ("waveform", 0.38),
)

SPATIAL_3D_KEYWORDS: Tuple[Tuple[str, float], ...] = (
    ("360度", 0.68),
    ("360", 0.54),
    ("3d", 0.68),
    ("三维", 0.66),
    ("立体", 0.48),
    ("拖动查看", 0.56),
    ("拖拽旋转", 0.58),
    ("旋转查看", 0.54),
    ("内部结构", 0.46),
    ("爆炸图", 0.56),
    ("拆解", 0.44),
    ("热点", 0.48),
    ("回到总览", 0.48),
    ("模块化合成器", 0.32),
    ("电路板", 0.24),
    ("旋钮", 0.22),
    ("数字展厅", 0.58),
    ("数字展览", 0.56),
    ("虚拟展厅", 0.62),
    ("空间路径", 0.52),
    ("沉浸式空间", 0.56),
    ("webgl", 0.68),
    ("three.js", 0.68),
    ("orbit", 0.54),
    ("hotspot", 0.48),
)


def _score_axis(
    text_lower: str,
    kw_table: Tuple[Tuple[str, float], ...],
    base: float = 0.08,
    min_val: float = 0.04,
    max_val: float = 0.96,
) -> float:
    total = base
    for kw, weight in kw_table:
        if kw in text_lower:
            total += weight
    return float(np.clip(1.0 - np.exp(-1.35 * total), min_val, max_val))


def infer_task_context(
    prompt: str, override_archetype: str | None = None
) -> Dict[str, Any]:
    """Infer 6-D task context vector c(T) and closest archetype from user's prompt."""
    if override_archetype and override_archetype in ARCHETYPE_PROFILES:
        prof = ARCHETYPE_PROFILES[override_archetype]
        return {
            "prompt": prompt,
            "context_vector": [round(float(v), 4) for v in prof.context_vector],
            "matched_archetype": prof.code,
            "archetype_name_zh": prof.name_zh,
            "route": prof.route,
            "routing_mode": "explicit_override",
        }

    low = prompt.strip().lower()
    c0 = _score_axis(low, READING_KEYWORDS, base=0.12, min_val=0.08)
    c1 = _score_axis(low, COMPARISON_KEYWORDS, base=0.10, min_val=0.08)
    c2 = _score_axis(low, SHOWCASE_KEYWORDS, base=0.08, min_val=0.08)
    c3 = _score_axis(low, ACTION_KEYWORDS, base=0.12, min_val=0.08)
    c4 = _score_axis(low, MOTION_STORY_KEYWORDS, base=0.05, min_val=0.06)
    c5 = _score_axis(low, SPATIAL_3D_KEYWORDS, base=0.02, min_val=0.02)
    vec = np.array([c0, c1, c2, c3, c4, c5], dtype=np.float64)

    # Match nearest registered scene archetype in 6-D task-demand space
    best_code = "SCN-02"
    best_dist = float("inf")
    ranked: List[Tuple[str, float]] = []
    for code, prof in ARCHETYPE_PROFILES.items():
        p_vec = np.asarray(prof.context_vector, dtype=np.float64)
        dist = float(np.linalg.norm(vec - p_vec))
        ranked.append((code, round(dist, 4)))
        if dist < best_dist:
            best_dist = dist
            best_code = code
    ranked.sort(key=lambda t: t[1])
    best_prof = ARCHETYPE_PROFILES[best_code]

    return {
        "prompt": prompt,
        "context_vector": [round(float(x), 4) for x in vec.tolist()],
        "matched_archetype": best_prof.code,
        "archetype_name_zh": best_prof.name_zh,
        "route": best_prof.route,
        "nearest_archetypes": ranked[:3],
        "routing_mode": "inferred_from_prompt",
    }
