"""
Zero-LLM Runtime Coupled Spatial + Craft + Stage Critic & Counterfactual Attribution CLI (`diagnose_page.py`).

Given a user's 1-sentence natural-language requirement T and a rendered HTML draft P:
  1. Extracts 18-D coupled perceptual features u(P) = [g(P) (12-D spatial skeleton), p(P) (6-D craft/motion/3D)]
     across 1440x900, 390x844, and 320x568 + temporal scroll/reduced-motion & WebGL 3D probes in Headless Chrome.
  2. Infers 6-D task context c(T) via intent_router across all 4 routes and forms z = [g(P), p(P), c(T)] in [0, 1]^24.
  3. Evaluates the frozen KERNAUT v2 kernel k*_v2 GP posterior (mu +- sigma) against the
     pre-certified train_val reference library (zero LLM calls, < 5ms math after browser probe).
  4. Runs 1-D counterfactual coordinate sweeps along all 18 perceptual coordinates (g_0..g_11, p_0..p_5)
     to rank the highest-gain structural, material, typographic, motion, and 3D revisions, pairing each
     with exact DOM offender selectors and concrete prescriptions ("哪里、相对什么目标、改什么关系、保留什么").
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence

import numpy as np

from critic.intent_router import infer_task_context
from extractor.runner import extract_pages
from extractor.schema import (
    ARCHETYPE_PROFILES,
    CRAFT_MOTION_FEATURE_NAMES,
    PERCEPTUAL_FEATURE_NAMES,
    SPATIAL_FEATURE_NAMES,
)
from kernaut.contracts import KernelSpec, build_kernel_evaluator
from kernaut.gp_eval import fit_predict_exact_gp

DEFAULT_FROZEN_PATH = Path(__file__).resolve().parent / "frozen_spatial_kernel.json"

FEATURE_LABELS_ZH: Dict[str, str] = {
    "intra_inter_gap_ratio": "组内/组间留白对比度 (g0)",
    "box_card_enclosure_rate": "同构静态卡片墙套壳率 (g1)",
    "first_fold_unit_integrity": "首屏核心单元完整到达度 (g2)",
    "figure_ground_openness": "图底留白开放度 (g3)",
    "prose_measure_ratio": "连续正文行宽比例 (g4)",
    "multi_width_differentiation": "多内容角色宽度分层 (g5)",
    "typographic_hierarchy_span": "字号与字重层级跨度 (g6)",
    "section_rhythm_diversity": "章节结构与密度节奏变化 (g7)",
    "axis_alignment_coherence": "纵向对齐轴一致性 (g8)",
    "media_caption_coupling": "视觉锚点与图注/控件耦合度 (g9)",
    "parallel_comparison_density": "多规格并置对比密度 (g10)",
    "mobile_reflow_integrity": "窄屏响应式重排完整度 (g11)",
    "media_surface_richness": "视觉媒材与像素微纹理丰富度 (p0)",
    "tonal_chromatic_tension": "明暗对比与色彩焦点张力 (p1)",
    "display_typographic_confidence": "排印层级尺度与眉标/字体声音区分度 (p2)",
    "surface_depth_craft": "表面层次与触感工艺度 (p3)",
    "motion_choreography_integrity": "分幕动效编排与减弱动态等价度 (p4)",
    "spatial_3d_coherence": "实时 3D 空间交互与热点回位完整度 (p5)",
}


def load_frozen_critic(frozen_path: Path = DEFAULT_FROZEN_PATH) -> Dict[str, Any]:
    data = json.loads(frozen_path.read_text(encoding="utf-8"))
    ck = data["champion_kernel"]
    spec = KernelSpec(
        name=ck["name"],
        niche=ck["niche"],
        growth=ck["growth"],
        contract=ck["contract"],
        base_kernel=ck.get("base_kernel", "matern52"),
        source_code=ck.get("source_code", ""),
        closure_tree=ck.get("closure_tree"),
        default_params=ck["tuned_params"],
        description=ck.get("description", ""),
    )
    k_eval = build_kernel_evaluator(spec)
    tuned_params = ck["tuned_params"]
    k_fn: Callable[[np.ndarray, np.ndarray], np.ndarray] = lambda A, B: k_eval(A, B, tuned_params)

    support = data["support_set_train_val_only"]
    X_sup = np.asarray([s["z"] for s in support], dtype=np.float64)
    y_sup = np.asarray([s["adequacy_score"] for s in support], dtype=np.float64)
    return {
        "meta": data,
        "spec": spec,
        "params": tuned_params,
        "k_fn": k_fn,
        "support_records": support,
        "X_sup": X_sup,
        "y_sup": y_sup,
    }


def _describe_structural_prescription(
    feat_name: str,
    cur_val: float,
    best_val: float,
    archetype_code: str,
    offenders: Dict[str, Any],
    diagnostics: Dict[str, Any],
) -> Dict[str, str]:
    """Translate counterfactual coordinate delta + DOM/pixel/stage trace into actionable revision guidance."""
    prof = ARCHETYPE_PROFILES[archetype_code]
    goal_zh = f"服务于「{prof.name_zh}（{archetype_code} · {prof.route}）」的核心用户任务"

    # --- 12-D Spatial Skeleton Prescriptions (g0 .. g11) ---
    if feat_name == "box_card_enclosure_rate":
        cards = [c["selector"] for c in offenders.get("box_cards", [])[:4]]
        where = ", ".join(cards) if cards else "main 内同构多列静态文案卡片网格"
        return {
            "where": where,
            "against_goal": f"{goal_zh}，打破缺乏主次的同构 AI 静态文案卡片墙，同时保留正当交互面板与圆角控件",
            "change_relation": (
                f"当前同构静态卡片墙套壳率为 {cur_val:.2f}（目标约为 {best_val:.2f}）。请合并或重构多列重复的纯静态文案小卡片"
                "（如改为编辑式主次图文、对照表或分节叙述）；注意：交互控制面板、内凹分段切换条、温润圆角信息托盘、胶囊按钮（`999px`）与可点击品鉴/选型卡完全豁免惩罚，切勿把正当控件生硬改成直角方框。"
            ),
        }

    if feat_name == "intra_inter_gap_ratio":
        col = [c["selector"] for c in offenders.get("spacing_collapse", [])[:3]]
        where = ", ".join(col) if col else "章节容器与内部标题-段落栈"
        med_in = diagnostics.get("median_intra_gap_px", 16)
        med_out = diagnostics.get("median_inter_gap_px", 18)
        return {
            "where": where,
            "against_goal": f"{goal_zh}，建立一眼可辨的格式塔（Gestalt）语义分组",
            "change_relation": (
                f"当前组内间距（约 {med_in}px）与组间间距（约 {med_out}px）过近（比值 {cur_val:.2f} -> 目标 {best_val:.2f}）。"
                "请将小标题与紧随段落/图注的组内间距收紧至 8–12px，同时将大章节之间的 margin-block-end 拉开至 48–76px（至少达到组内间距 3 倍以上）。"
            ),
        }

    if feat_name == "first_fold_unit_integrity":
        sev = [f"{c['selector']}(bottom={c['bottom']}px)" for c in offenders.get("first_fold_severed", [])[:3]]
        where = ", ".join(sev) if sev else "header 与首屏主舞台（y <= 900px）"
        return {
            "where": where,
            "against_goal": f"{goal_zh}，确保用户在 1440x900 首屏无需盲滚即可看到完整主任务单元",
            "change_relation": (
                f"首屏完整度仅 {cur_val:.2f}（目标 {best_val:.2f}）。请压缩顶部导航冗余高度（<= 72px），"
                "将首屏主视觉或 3D 舞台限制在 `min(460px, 55dvh)` 或采用左右非对称并置构图，保证主标题、核心导语/筛选或热点读数完整落在 y <= 880px 内。"
            ),
        }

    if feat_name == "figure_ground_openness":
        direction = "提升留白呼吸感" if best_val > cur_val else "收紧冗余空旷留白、提高首屏有效信息密度"
        return {
            "where": "main 页面级版心与主要区块留白带",
            "against_goal": f"{goal_zh}，匹配该路线所需的图底疏密张力",
            "change_relation": (
                f"当前图底开放度为 {cur_val:.2f}，该任务理想区间在 {best_val:.2f} 附近（需{direction}）。"
                + (
                    "请减少全宽色块堆砌，给主视觉侧边和正文右侧保留干净负空间。"
                    if best_val > cur_val
                    else "参数对比与行动工作台不宜做成空旷海报，请压缩头部上下留白并将对比矩阵/操作台上移。"
                )
            ),
        }

    if feat_name == "prose_measure_ratio":
        ow = [f"{c['selector']}({c['width_px']}px)" for c in offenders.get("overwide_prose", [])[:3]]
        med_pw = diagnostics.get("median_prose_width_px", round(cur_val * 1440))
        where = ", ".join(ow) if ow else "main p / 正文阅读栏"
        return {
            "where": where,
            "against_goal": f"{goal_zh}，防止过宽通栏换行串行或过窄卡片列碎片化",
            "change_relation": (
                f"当前正文行宽约 {med_pw}px（占视口 {cur_val:.2f}，理想约 {best_val:.2f} 即 620–720px）。"
                "请为连续阅读段落设置 `max-inline-size: 65ch`，与宽幅图像舞台、3D 视口或对比表格解耦。"
            ),
        }

    if feat_name == "multi_width_differentiation":
        return {
            "where": "main 内正文容器 vs 宽幅视觉舞台/表格/侧边元数据栏",
            "against_goal": f"{goal_zh}，打破单一固定列宽的套壳感（FND-04）",
            "change_relation": (
                f"当前多角色宽度分化度仅 {cur_val:.2f}（目标 {best_val:.2f}）。请让连续正文保持 ~65ch 舒适阅读带，"
                "同时允许实拍大图、分幕声学画布、3D 检查舞台或对比表格扩展至 1040–1240px，并以紧凑侧栏（220–320px）承载目录或规格读数。"
            ),
        }

    if feat_name == "typographic_hierarchy_span":
        h1_px = diagnostics.get("h1_font_px", 20)
        return {
            "where": "h1, h2 与正文 p/td 字号与字重梯度",
            "against_goal": f"{goal_zh}，建立清晰的扫视锚点与信息主次（FND-09）",
            "change_relation": (
                f"当前标题与正文字号跨度偏弱（h1={h1_px}px，指标 {cur_val:.2f} -> 目标 {best_val:.2f}）。"
                "请使用 `clamp()` 建立明确的三级字号与字重阶梯（叙事/分幕页主标题 2.4–3.6rem，工作台 1.65–2.1rem，章节 h2 1.35–1.75rem，正文 1rem）。"
            ),
        }

    if feat_name == "section_rhythm_diversity":
        return {
            "where": "main 下属连续 section 区块序列",
            "against_goal": f"{goal_zh}，消除同构三列行重复堆砌的模板感（FND-06）",
            "change_relation": (
                f"当前章节节奏变化度为 {cur_val:.2f}（目标 {best_val:.2f}）。请避免连续重复相同列数与等高网格，"
                "交替编排『主视觉/核心舞台 -> 单栏深度论据或分幕特写 -> 多列规格矩阵/收口行动』。"
            ),
        }

    if feat_name == "axis_alignment_coherence":
        return {
            "where": "header、section 标题、正文起点与表格左缘纵向轴",
            "against_goal": f"{goal_zh}，建立瑞士网格级的共享纵向对齐轨（FND-03/05）",
            "change_relation": (
                f"当前纵向对齐轴凝聚度仅 {cur_val:.2f}（目标 {best_val:.2f}）。请统一版心水平内边距（如 `clamp(18px, 5vw, 88px)`），"
                "避免标题居中与零散缩进混用，让主标题、章节标题与表格/图注共享清晰的起始对齐轨。"
            ),
        }

    if feat_name == "media_caption_coupling":
        return {
            "where": "figure 图像/画布/3D 舞台与紧邻 figcaption 或状态读数面板",
            "against_goal": f"{goal_zh}，让视觉证据与文字说明在同屏内紧耦合工作",
            "change_relation": (
                f"当前视觉与图注耦合度为 {cur_val:.2f}（目标 {best_val:.2f}）。请用 `<figure>` + `<figcaption>` 或同屏并置的 `[data-inspector-readout]` "
                "将实拍图、波形画布或 3D 舞台与比例尺/参数说明收紧至 8–14px 间距内。"
            ),
        }

    if feat_name == "parallel_comparison_density":
        if best_val >= cur_val:
            return {
                "where": "核心参数对比区 / 选型矩阵容器",
                "against_goal": f"{goal_zh}，让用户在同一视线平面横向比对关键指标而非翻找分散卡片",
                "change_relation": (
                    f"当前并置对比密度仅 {cur_val:.2f}（目标约 {best_val:.2f}）。"
                    "请将分散在独立卡片里的型号规格整合为语义化 `<table>`（含 `<caption>`、`<th scope=\"col\">` 与 `tabular-nums` 对齐数值列），并在 `< 580px` 容器宽度下妥善重排。"
                ),
            }
        return {
            "where": "页面大型规格表格区域",
            "against_goal": f"{goal_zh}，避免过重的数据矩阵喧宾夺主压过连续阅读或画册叙事流",
            "change_relation": f"当前表格并置密度 {cur_val:.2f} 高于该叙事/阅读路线常见区间（参考 {best_val:.2f}），请控制次要表格体量，优先保障主阅读带与主视觉节奏。",
        }

    if feat_name == "mobile_reflow_integrity":
        mob_off = [
            f"{c['selector']}(right={c['right_px']}px/{c['viewport_px']}px)"
            for c in offenders.get("mobile_overflow", [])[:4]
        ]
        where = ", ".join(mob_off) if mob_off else "窄屏 390x844 与 320x568 响应式布局规则"
        return {
            "where": where,
            "against_goal": f"{goal_zh}，保障手机端零横向溢出与真实可读可点（FND-12/13）",
            "change_relation": (
                f"窄屏重排完整度仅 {cur_val:.2f}（目标 {best_val:.2f}）。请移除固定像素列宽（如 `repeat(3, 430px)` 或固定宽段落），"
                "改用 `minmax(0, 1fr)`、小屏单列堆叠与 `.table-wrapper { overflow-x: auto; container-type: inline-size; }`，切勿使用 `overflow: hidden` 掩盖溢出。"
            ),
        }

    # --- 6-D Craft, Typography, Motion & 3D Prescriptions (p0 .. p5) ---
    if feat_name == "media_surface_richness":
        ent = diagnostics.get("media_pixel_entropy", 0.0)
        if best_val > cur_val:
            return {
                "where": "首屏主视觉 <picture>/<img>、程序化声学 <canvas> 或 PBR 3D 舞台",
                "against_goal": f"{goal_zh}，用真实光影材质证据取代简陋几何占位块（R06-ADV-AS-05）",
                "change_relation": (
                    f"当前视觉媒材丰富度仅 {cur_val:.2f}（像素熵 {ent:.2f} bits，目标 {best_val:.2f}）。"
                    "请将纯色块或单薄线框 `<svg>` 升级为具定向光影与材质肌理的 `<picture>` 实拍级图像（`.webp` + `.jpg` 回退，首屏图加 `fetchpriority=\"high\"` 与明确宽高比，勿混用 `loading=\"lazy\"`）、"
                    "高密度程序化波形画布或真实 Three.js PBR 金属/木作几何。"
                ),
            }
        return {
            "where": "页面次要装饰大图区域",
            "against_goal": f"{goal_zh}，避免喧宾夺主的背景花哨度干扰高频操作与阅读",
            "change_relation": f"当前媒材花哨度 {cur_val:.2f} 超出该功能页建议上限（目标 {best_val:.2f}），请收敛装饰大图，让核心表格或正文优先到达。",
        }

    if feat_name == "tonal_chromatic_tension":
        purp = diagnostics.get("purple_slop_penalty", 0.0)
        slop_note = "检测到典型 AI 蓝紫渐变套壳倾向；" if purp > 0.1 else ""
        return {
            "where": ":root 色彩令牌、表面明暗层级与主行动焦点色",
            "against_goal": f"{goal_zh}，建立有立场的高对比明暗层次与克制焦点色张力",
            "change_relation": (
                f"{slop_note}当前色调与焦点张力仅 {cur_val:.2f}（目标 {best_val:.2f}）。"
                "请移除廉价蓝紫渐变（`#6366f1 -> #8b5cf6`），采用明确的暖石材/棉纸配深胡桃墨色或高对比黑曜石板岩三阶底色，"
                "遵循 60-30-10 法则仅在关键状态/数据条/主按钮使用高辨识度焦点色（正文对比度 >= 4.5:1，控件边界 >= 3:1，且状态绝不仅靠颜色区分）。"
            ),
        }

    if feat_name == "display_typographic_confidence":
        return {
            "where": "h1 主标题尺度/行高、眉标（胶囊标签或中文导引眉题）与字体角色分工",
            "against_goal": f"{goal_zh}，赋予页面贴合题材冷暖的排印层次与清晰角色分工",
            "change_relation": (
                f"当前排印层级得分为 {cur_val:.2f}（目标 {best_val:.2f}）。请用 `clamp()` 拉开主标题与正文的字号阶梯（中文标题保持自然舒展字距，无需强压紧凑负字距），"
                "在章节或主标题上方配置贴合语境的中文眉标、温润胶囊标签（pill badge）或次级导引，并按题材搭配衬线/人文无衬线字体（仅在表格或实时读数区按需启用 `tabular-nums`，勿在温润生活页滥用全大写英文等宽标签）。"
            ),
        }

    if feat_name == "surface_depth_craft":
        return {
            "where": "主次表面色阶、交互托盘圆角/细线层次与微立体触感",
            "against_goal": f"{goal_zh}，建立贴合题材气质（温润圆角或利落克制）的表面层次，告别单薄白底与廉价厚重阴影墙",
            "change_relation": (
                f"当前表面层次与触感工艺得分为 {cur_val:.2f}（目标 {best_val:.2f}）。请建立 2–4 阶柔和表面明度过渡："
                "生活/茶饮/消费与亲和工具场景优先采用温润圆角容器（`10px–20px`）、内凹分段槽、胶囊按钮（`999px`）与轻柔环境微阴影；"
                "工程/档案场景可采用利落细分割线与分阶托盘——两种工艺语言等权认可，切勿把界面强行削成严肃生硬的直角方框。"
            ),
        }

    if feat_name == "motion_choreography_integrity":
        unmuted = diagnostics.get("unmuted_autoplay_violation", False)
        rm_pass = diagnostics.get("reduced_motion_ok", True)
        if best_val > cur_val:
            extra = []
            if unmuted:
                extra.append("严禁未静音自动播放音频（R06-ADV-VM-05）")
            if not rm_pass:
                extra.append("补齐 `@media (prefers-reduced-motion: reduce)` 静态完整信息等价，勿全局粗暴设 `0.01ms`")
            prefix = "；".join(extra) + "。" if extra else ""
            return {
                "where": "分幕叙事区 `[data-act]` / `[data-motion-stage]`、播放/章节控件与媒体时间轴",
                "against_goal": f"{goal_zh}，让镜头/波形随滚动推进论证并保证无障碍可控性",
                "change_relation": (
                    f"{prefix}当前分幕动效完整度仅 {cur_val:.2f}（目标 {best_val:.2f}）。请设计清晰的三幕式滚动舞台（使用 `@supports ((animation-timeline: scroll()) and (animation-range: 0% 100%))` "
                    "且置于 `animation` 简写之后，辅以轻量滚动进度同步），仅动画合成器属性 `opacity`/`transform`，提供显式播放/暂停与分幕跳转按钮，音频须默认静音由用户点击试听。"
                ),
            }
        return {
            "where": "页面滚动与动效层",
            "against_goal": f"{goal_zh}，保持阅读与高频对比工具的安静高效",
            "change_relation": f"当前动效强度 {cur_val:.2f} 超出该功能路线建议区间（目标 {best_val:.2f}），请取消重度滚动劫持与舞台过场，让内容即时可读。",
        }

    if feat_name == "spatial_3d_coherence":
        if best_val > cur_val:
            return {
                "where": "Three.js WebGL `<canvas>` 舞台、视角/部件热点按钮、同屏读数面板与总览回位按钮",
                "against_goal": f"{goal_zh}，让用户通过真实三维视角旋转、部件聚焦与同屏读数看清空间结构关系",
                "change_relation": (
                    f"当前实时 3D 空间完整度仅 {cur_val:.2f}（目标 {best_val:.2f}）。请接入真实 Three.js PBR 三维舞台（桌面高度限制在 `min(470px, 55dvh)`、手机端 `<= 45dvh` 以免锁死页面滚动），"
                    "支持指针拖拽旋转，提供至少 2 个未裁切的原生 `<button>` 热点或视角预设（可采用胶囊按钮或温润浮动 HUD）联动同屏尺寸/材质说明，并配备一键『总览/复位』按钮。"
                ),
            }
        return {
            "where": "页面三维画布层",
            "against_goal": f"{goal_zh}，避免在平面阅读/对比任务中引入不必要的三维加载与操作负担",
            "change_relation": f"当前 3D 舞台强度 {cur_val:.2f} 超出该路线建议上限（目标 {best_val:.2f}），请改用清晰的平面图表与语义表格表达。",
        }

    return {
        "where": f"main 内与 {feat_name} 相关的结构与质感层",
        "against_goal": goal_zh,
        "change_relation": f"将 {FEATURE_LABELS_ZH.get(feat_name, feat_name)} 从 {cur_val:.2f} 调整向 {best_val:.2f} 区间。",
    }


def diagnose_pages(
    prompt: str,
    html_path: Path,
    sibling_paths: Optional[Sequence[Path]] = None,
    override_archetype: Optional[str] = None,
    frozen_path: Path = DEFAULT_FROZEN_PATH,
    screenshot_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    critic = load_frozen_critic(frozen_path)
    intent = infer_task_context(prompt, override_archetype=override_archetype)
    ctx_vec = intent["context_vector"]
    archetype_code = intent["matched_archetype"]

    batch_items: List[Dict[str, Any]] = [
        {
            "id": "primary_draft",
            "html_path": str(html_path.resolve()),
            **(
                {
                    "screenshot_desktop": str((screenshot_dir / f"{html_path.stem}_1440x900.png").resolve()),
                    "screenshot_390": str((screenshot_dir / f"{html_path.stem}_390x844.png").resolve()),
                    "screenshot_320": str((screenshot_dir / f"{html_path.stem}_320x568.png").resolve()),
                    "full_page_screenshots": True,
                }
                if screenshot_dir
                else {}
            ),
        }
    ]
    sib_list = list(sibling_paths or [])
    for idx, sp in enumerate(sib_list):
        batch_items.append({"id": f"sibling_{idx}_{sp.stem}", "html_path": str(sp.resolve())})

    extracted = extract_pages(batch_items, compute_visual_baseline=False)
    prim = extracted[0]
    u_vec = np.asarray(prim["perceptual_vector"], dtype=np.float64)  # 18-D: [g(12), p(6)]
    c_vec = np.asarray(ctx_vec, dtype=np.float64)                     # 6-D
    z_vec = np.concatenate([u_vec, c_vec])[None, :]                   # (1, 24)

    k_fn = critic["k_fn"]
    X_sup = critic["X_sup"]
    y_sup = critic["y_sup"]

    mu_arr, std_arr, _ = fit_predict_exact_gp(k_fn, X_sup, y_sup, z_vec)
    mu_raw = float(mu_arr[0])
    sigma_raw = float(std_arr[0])

    def _k_corr(z_a: np.ndarray, z_b: np.ndarray) -> float:
        kab = float(k_fn(z_a, z_b)[0, 0])
        kaa = max(1e-12, float(k_fn(z_a, z_a)[0, 0]))
        kbb = max(1e-12, float(k_fn(z_b, z_b)[0, 0]))
        return kab / np.sqrt(kaa * kbb)

    auth_sims: List[float] = []
    plain_sims: List[float] = []
    slop_sims: List[float] = []
    for s_rec in critic["support_records"]:
        z_sup_row = np.asarray(s_rec["z"], dtype=np.float64)[None, :]
        sim = _k_corr(z_vec, z_sup_row)
        if s_rec["variant"] in ("A1", "A2"):
            auth_sims.append(sim)
        elif s_rec["variant"] == "P1":
            plain_sims.append(sim)
        elif s_rec["variant"] == "F1":
            slop_sims.append(sim)

    max_auth_sim = float(max(auth_sims)) if auth_sims else 0.0
    max_plain_sim = float(max(plain_sims)) if plain_sims else 0.0
    max_slop_sim = float(max(slop_sims)) if slop_sims else 0.0

    hard = prim["hard_checks"]
    hard_pass = bool(hard["all_passed"])
    effective_adequacy = round(mu_raw * (1.0 if hard_pass else 0.55), 4)

    MONOTONIC_HIGHER_BETTER = {
        "first_fold_unit_integrity",
        "multi_width_differentiation",
        "axis_alignment_coherence",
        "media_caption_coupling",
        "mobile_reflow_integrity",
        "tonal_chromatic_tension",
        "display_typographic_confidence",
        "surface_depth_craft",
    }
    MONOTONIC_LOWER_BETTER = {
        "intra_inter_gap_ratio",
        "box_card_enclosure_rate",
    }

    grid_vals = np.linspace(0.04, 0.96, 24)
    sweep_candidates: List[np.ndarray] = []
    for j in range(len(PERCEPTUAL_FEATURE_NAMES)):
        for gv in grid_vals:
            mod_u = u_vec.copy()
            mod_u[j] = gv
            sweep_candidates.append(np.concatenate([mod_u, c_vec]))
    Z_sweep = np.vstack(sweep_candidates)
    mu_sweep, _, _ = fit_predict_exact_gp(k_fn, X_sup, y_sup, Z_sweep)

    revisions: List[Dict[str, Any]] = []
    preserve_strengths: List[str] = []
    prof_windows = ARCHETYPE_PROFILES[archetype_code].reference_windows

    if not hard_pass:
        failed_keys = [k for k, v in hard.items() if k != "all_passed" and not v]
        mob_off = [f"{c['selector']}(right={c['right_px']}px)" for c in prim["offenders"].get("mobile_overflow", [])[:4]]
        revisions.append(
            {
                "priority": "P0_HARD_USABILITY_BLOCKER",
                "dimension_group": "hard_floor",
                "coordinate": "hard_usability_floor",
                "label_zh": "硬性可用性、对比度与多视口/无障碍安全基线",
                "expected_adequacy_gain": round(mu_raw * 0.45, 4),
                "current_value": 0.0,
                "counterfactual_target": 1.0,
                "where": ", ".join(mob_off) if mob_off else ", ".join(failed_keys),
                "against_goal": f"保障「{intent['archetype_name_zh']}」在桌面与手机端的真实可用性与无障碍底线",
                "change_relation": (
                    f"未通过硬性检查：{', '.join(failed_keys)}。必须先消除横向滚动溢出、低对比度文字、小于 24px 的触控目标、"
                    "未静音自动播放或减弱动态模式故障，禁止用整页缩放或 `overflow: hidden` 掩盖问题。"
                ),
            }
        )

    for j, feat_name in enumerate(PERCEPTUAL_FEATURE_NAMES):
        lo_w, ideal_w, hi_w = prof_windows[feat_name]
        cur_v = float(u_vec[j])
        dim_group = "spatial_skeleton" if feat_name in SPATIAL_FEATURE_NAMES else "craft_motion_3d"

        if lo_w <= cur_v <= hi_w:
            preserve_strengths.append(
                f"保留 {FEATURE_LABELS_ZH[feat_name]}（当前 {cur_v:.2f}，处于健康区间 [{lo_w:.2f}, {hi_w:.2f}]）"
            )
            continue

        seg_mu = mu_sweep[j * 24 : (j + 1) * 24]
        valid_mask = (grid_vals >= lo_w) & (grid_vals <= hi_w)
        if feat_name in MONOTONIC_HIGHER_BETTER:
            valid_mask = valid_mask & (grid_vals >= cur_v)
        elif feat_name in MONOTONIC_LOWER_BETTER:
            valid_mask = valid_mask & (grid_vals <= cur_v)

        if np.any(valid_mask):
            valid_indices = np.where(valid_mask)[0]
            best_idx = int(valid_indices[int(np.argmax(seg_mu[valid_indices]))])
            target_v = float(grid_vals[best_idx])
            gain = max(0.008, float(seg_mu[best_idx] - mu_raw))
        else:
            target_v = float(ideal_w)
            gain = 0.015

        rx = _describe_structural_prescription(
            feat_name, cur_v, target_v, archetype_code, prim["offenders"], prim["diagnostics"]
        )
        revisions.append(
            {
                "priority": "P1_HIGH_LEVERAGE" if gain >= 0.032 or abs(cur_v - ideal_w) >= 0.22 else "P2_REFINEMENT",
                "dimension_group": dim_group,
                "coordinate": feat_name,
                "label_zh": FEATURE_LABELS_ZH[feat_name],
                "expected_adequacy_gain": round(gain, 4),
                "current_value": round(cur_v, 4),
                "counterfactual_target": round(target_v, 4),
                **rx,
            }
        )

    revisions.sort(
        key=lambda r: (0 if r["priority"].startswith("P0") else 1, -r["expected_adequacy_gain"])
    )

    sibling_reports: List[Dict[str, Any]] = []
    for sib_ext in extracted[1:]:
        z_sib = np.concatenate([np.asarray(sib_ext["perceptual_vector"], dtype=np.float64), c_vec])[None, :]
        sim_k = _k_corr(z_vec, z_sib)
        k_dist = float(np.sqrt(max(0.0, 2.0 - 2.0 * sim_k)))
        sibling_reports.append(
            {
                "sibling_id": sib_ext["id"],
                "kernel_similarity": round(sim_k, 4),
                "structural_distance": round(k_dist, 4),
                "status": "SURFACE_RECOLOR_CLONE_WARNING" if k_dist < 0.08 else "GENUINELY_DISTINCT_DESIGN",
            }
        )

    spatial_p1 = sum(
        1 for r in revisions if r["priority"].startswith(("P0", "P1")) and r["dimension_group"] != "craft_motion_3d"
    )
    craft_p1 = sum(
        1 for r in revisions if r["priority"].startswith("P1") and r["dimension_group"] == "craft_motion_3d"
    )
    total_p1 = spatial_p1 + craft_p1
    ucb_adequacy = mu_raw + 0.5 * sigma_raw

    if not hard_pass:
        verdict = "NEEDS_HARD_FIX_AND_STRUCTURAL_REVISION"
    elif (
        (effective_adequacy >= 0.78 or (ucb_adequacy >= 0.76 and total_p1 == 0))
        and max_auth_sim > max_slop_sim + 0.20
        and craft_p1 == 0
    ):
        verdict = "PASS_HIGH_SPATIAL_AND_SURFACE_CRAFT"
    elif max_slop_sim >= max_auth_sim:
        verdict = "FAIL_AI_BOX_SLOP_OR_TEMPLATE_COLLAPSE"
    elif spatial_p1 == 0 and craft_p1 > 0:
        verdict = "NEEDS_CRAFT_OR_STAGE_UPGRADE"
    else:
        verdict = "NEEDS_SPATIAL_AND_CRAFT_REVISION"

    return {
        "verdict": verdict,
        "frozen_kernel_used": critic["spec"].name,
        "intent_routing": intent,
        "hard_usability_checks": hard,
        "gp_spatial_adequacy": {
            "posterior_mean": round(mu_raw, 4),
            "posterior_std": round(sigma_raw, 4),
            "effective_adequacy_score": effective_adequacy,
            "exemplar_kernel_similarity": round(max_auth_sim, 4),
            "v1_plain_skeleton_similarity": round(max_plain_sim, 4),
            "ai_box_slop_similarity": round(max_slop_sim, 4),
            "craft_over_slop_margin": round(max_auth_sim - max_slop_sim, 4),
            "craft_over_v1_plain_margin": round(max_auth_sim - max_plain_sim, 4),
        },
        "spatial_features": prim["spatial_features"],
        "craft_features": prim["craft_features"],
        "dom_diagnostics": prim["diagnostics"],
        "actionable_revisions": revisions[:6],
        "preserve_constraints": preserve_strengths[:8],
        "sibling_structural_diversity": sibling_reports,
    }


def format_markdown_report(rep: Dict[str, Any]) -> str:
    gp = rep["gp_spatial_adequacy"]
    ir = rep["intent_routing"]
    lines = [
        "# Spatial-Kernaut v2.1 零 LLM 耦合结构与自适应质感诊断报告",
        f"- **综合结论**: `{rep['verdict']}`",
        f"- **冻结耦合核**: `{rep['frozen_kernel_used']}`",
        f"- **四路线意图路由**: `{ir['matched_archetype']}` {ir['archetype_name_zh']} (`{ir['route']}`) | `c(T) = {ir['context_vector']}`",
        f"- **GP 适配度后验**: `{gp['posterior_mean']:.3f} ± {gp['posterior_std']:.3f}`（有效得分 `{gp['effective_adequacy_score']:.3f}`）",
        (
            f"- **核相似度三角对照**: 高完成度范例 `{gp['exemplar_kernel_similarity']:.3f}` | "
            f"v1 简版骨架 `{gp['v1_plain_skeleton_similarity']:.3f}` | "
            f"AI 套壳卡片 `{gp['ai_box_slop_similarity']:.3f}`"
        ),
        f"- **硬性可用性与无障碍门禁**: `all_passed = {rep['hard_usability_checks']['all_passed']}`",
        "- **造型与冷暖自由度**: 温润圆角容器、胶囊按钮、内凹分段条与浮动 HUD 均完全豁免套壳惩罚；请随题材冷暖自然决定温润柔和或利落克制，切勿为刷分把界面削成生硬直角方框。",
        "",
        "## 优先修订建议（按 24-D GP 反事实增益排序）",
    ]
    if not rep["actionable_revisions"]:
        lines.append("- 当前页面空间骨架、媒材肌理、排印张力与动效/空间交互均已良好匹配目标路线，无需大改。")
    else:
        for idx, rev in enumerate(rep["actionable_revisions"], 1):
            lines.extend(
                [
                    f"### {idx}. [{rev['priority']} · {rev['dimension_group']}] {rev['label_zh']}（预期适配度增益 `+{rev['expected_adequacy_gain']:.3f}`）",
                    f"- **哪里**: `{rev['where']}`",
                    f"- **相对什么目标**: {rev['against_goal']}",
                    f"- **改什么关系**: {rev['change_relation']}",
                ]
            )
    if rep["preserve_constraints"]:
        lines.append("\n## 修订保留约束（切勿破坏）")
        for p in rep["preserve_constraints"]:
            lines.append(f"- {p}")
    return "\n".join(lines) + "\n"


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Zero-LLM Coupled Spatial & Craft Critic (Frozen KERNAUT v2 Kernel)")
    parser.add_argument("--prompt", required=True, help="User plain-language 1-sentence request")
    parser.add_argument("--html", required=True, help="Path to rendered HTML draft")
    parser.add_argument("--archetype", default=None, help="Optional explicit SCN-XX override")
    parser.add_argument("--siblings", nargs="*", default=[], help="Optional sibling HTML paths for novelty check")
    parser.add_argument("--out-json", default=None, help="Optional output JSON path")
    parser.add_argument("--out-md", default=None, help="Optional output Markdown report path")
    parser.add_argument("--screenshot-dir", default=None, help="Optional directory to save 1440/390/320 screenshots")
    args = parser.parse_args()

    rep = diagnose_pages(
        prompt=args.prompt,
        html_path=Path(args.html),
        sibling_paths=[Path(s) for s in args.siblings],
        override_archetype=args.archetype,
        screenshot_dir=Path(args.screenshot_dir) if args.screenshot_dir else None,
    )
    if args.out_json:
        out_j = Path(args.out_json)
        out_j.parent.mkdir(parents=True, exist_ok=True)
        out_j.write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.out_md:
        out_m = Path(args.out_md)
        out_m.parent.mkdir(parents=True, exist_ok=True)
        out_m.write_text(format_markdown_report(rep), encoding="utf-8")

    print(format_markdown_report(rep))


if __name__ == "__main__":
    main()
