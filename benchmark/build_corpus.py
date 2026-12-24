"""
Builds the 77-page Standalone Rendered HTML Benchmark Corpus (Spatial-Kernaut v2)
spanning all 4 Routes and all 11 Archetypes (SCN-01 through SCN-11):
  - 7 train_val archetypes: SCN-02, SCN-03, SCN-04, SCN-05, SCN-06, SCN-07, SCN-11 (49 HTML pages)
  - 4 sealed_test archetypes (1 per route!):
      * SCN-01 (functional-reading)
      * SCN-08 (brand-editorial)
      * SCN-09 (video-motion)
      * SCN-10 (realtime-spatial)
    (28 unseen HTML pages withheld 100% from kernel search, tuning, and GP support set)

Each archetype has 7 controlled real-HTML variants:
  - A1: High-craft v2 exemplar (strong spatial skeleton + rich studio/procedural/WebGL media +
        confident display typography & tonal tension + route-authentic motion / 3D loops)
  - A2: Distinct high-craft v2 exemplar (alternate asymmetric layout & tonal polarity)
  - C1: Hue/theme-shifted high-craft structural clone of A1 (testing color-hue invariance)
  - P1: v1-style Plain Schematic Skeleton control (healthy spatial g(P), but flat 2-color SVG,
        timid 20px normal-tracking typography, single-layer surface, and static/no-3D stage)
  - F1: AI Box-Card & Purple-Gradient Slop (uniform rounded cards + equal gaps + flat scale)
  - F2: Flashy-Surface Broken-Skeleton (rich/flashy visuals & big type, but 860px fold severance
        + 1350px unwrapped prose + 1180px mobile overflow — testing non-compensatory gating!)
  - F3: Cross-Route Authentic Mismatch (high-craft v2 page built for an opposing route, e.g.,
        serving a heavy 3D viewer on a CJK essay or scrollytelling on a dense data table)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from extractor.schema import ARCHETYPE_PROFILES

CORPUS_DIR = Path(__file__).resolve().parent / "corpus"

SCENE_COPY: Dict[str, Dict[str, Any]] = {
    "SCN-01": {
        "brand": "市政科研基金申报系统",
        "kicker": "VERIFIED WORKFLOW · STEP 02 / 03",
        "kicker_zh": "申报核验流程 · 第 2 / 3 步",
        "title_a": "青年实验室设备更新补贴申请与要件核验",
        "lead_a": "申请与核对流程的核心是零歧义信任感：首屏直接呈现当前步骤、必填规范、实时预算校验与本地草稿回执。",
        "title_c": "跨境学术访问材料预审与合规核验通道",
        "lead_c": "高信任度申报工作流：将字段标签、格式说明与右侧实时要件核对单并置对齐，窄屏自动流式重排。",
        "sec1": "申请人与依托单位核验信息",
        "p1": "全部带明确语义标签的输入项在失焦后即时返回校验结果，支持随时保存本地回执编号而不丢失已填进度。",
        "sec2": "附件清单与最终提交核对",
        "p2": "提交前请核对采购预算明细与伦理备案编号一致，系统将在三个工作日内返回电子初审凭证。",
    },
    "SCN-02": {
        "brand": "字距研究室 TYPEGRID ARCHIVE",
        "kicker": "MONOGRAPH NO. 14 · SWISS & CJK TYPOGRAPHY",
        "kicker_zh": "字距专论第 14 辑 · 中西混排网格",
        "title_a": "中英混排网格系统的行长、留白与可追溯边注机制",
        "lead_a": "深度阅读界面的首要职责是维持稳定的眼球扫视节律：正文约束在每行 34–42 个汉字，宽幅文献图版独立突破行框并与图注紧密耦合。",
        "title_c": "银盐暗房显影档案：反差控制、药液温度与灰雾度校准",
        "lead_c": "技术长文专论的核心在于连续阅读与实测图版交叉核对：保持克制单栏行宽，让密度曲线图突破正文容器自然呼吸。",
        "sec1": "一、为什么 1280px 通栏正文会摧毁扫视回行定位",
        "p1": "当段落行宽超过八十五个西文字符或五十个汉字时，读者换行回扫极易串行。将正文约束在 650px 左右，同时允许归档图版扩展至 1040px，才能兼顾沉浸阅读与全局对照。",
        "sec2": "二、组内紧致与章节断层的格式塔间距比值",
        "p2": "小标题与其紧随的首段属于同一语义单元，间距控制在 10px；独立论点章节之间则留出 64px 以上的明确呼吸带，无需套入多余的圆角卡片盒。",
    },
    "SCN-03": {
        "brand": "WAVELAB 交互物理讲义",
        "kicker": "INTERACTIVE LAB · FOURIER HARMONICS",
        "kicker_zh": "交互声波讲义 · 傅里叶谐波实验",
        "title_a": "傅里叶级数方波合成实验：调节奇次谐波观察吉布斯过冲",
        "lead_a": "交互解释界面需要让参数滑块与实时波形反馈同屏并置：左侧调节谐波阶数与阻尼核，右侧即时观察过冲收敛轨迹。",
        "title_c": "贝叶斯先验收缩沙盒：调节观测样本量实时对照后验分布",
        "lead_c": "可尝试、可比较的教学工作台：保持核心公式、交互控件与实时曲线图在同一首屏视口内闭环联动。",
        "sec1": "实验观察要点：为什么间断点过冲峰值收敛于 8.95%",
        "p1": "随着奇次谐波项数从三阶增至十九阶，平顶段迅速逼近理想阶跃，但跳变沿两侧始终保留固有的威尔布拉汉-吉布斯常数峰值。",
        "sec2": "谱衰减阶数与平滑度对照记录",
        "p2": "结合下方各阶谐波幅值表比较方波与三角波的衰减速率差异，直观验证函数连续阶数与频谱包络斜率的对应关系。",
    },
    "SCN-04": {
        "brand": "CLOUDBENCH 算力选型工作台",
        "kicker": "TELEMETRY MATRIX · LIVE FP16 BENCHMARK",
        "kicker_zh": "算力实测矩阵 · FP16 批次基准",
        "title_a": "多云端推理与微调 GPU 实例显存带宽、吞吐与千词元成本工作台",
        "lead_a": "面向架构师的高对比度并置决策界面：首屏直接进入过滤条件与等宽数字粘性表头矩阵，零营销大图干扰。",
        "title_c": "工业边缘视觉模组选型台：算力密度、热设计功耗与接口对照",
        "lead_c": "精密参数比对工作台：保持首屏多列对齐属性表与实时预算筛选栏同屏可见，窄屏通过容器查询平稳转为键值条目。",
        "sec1": "筛选基准与实测批次说明",
        "p1": "全部吞吐与延迟指标均在 FP16 批次大小 32 条件下三次复测取中位数，数值列统一启用等宽对齐数字（tabular-nums）。",
        "sec2": "多卡互联与单机性价比建议",
        "p2": "当模型权重超过 70B 且并发请求高于 32 路时，优先核对 NVLink 互联带宽；中小规模微调则以每百万词元综合成本为主。",
    },
    "SCN-05": {
        "brand": "DAY RHYTHM 今日节律",
        "kicker": "CALM ACTION QUEUE · THURSDAY FOCUS",
        "kicker_zh": "今日专注节律 · 周四行动单",
        "title_a": "周四专注行动单：上午先清空三项阻塞评审，下午留白深度研发",
        "lead_a": "行动工具打开一秒内即可确认今日首要推进项、预计分钟数与一步勾选入口，用克制的色阶层次替代弹窗噪音。",
        "title_c": "发版前夜值守清单：优先完成回滚演练与冷备快照核验",
        "lead_c": "紧凑行动面板将当前时段必须完成的三项关键动作置于首屏主轴，辅助统计与归档池退居次级表面。",
        "sec1": "当前时段核心推进（09:30 – 12:00）",
        "p1": "每项行动明确展示产出物、上游依赖与预计耗时，点击完成后原地更新进度读数，绝不弹出打断心流的浮层。",
        "sec2": "下午缓冲与延后观察池",
        "p2": "尚未确定截止节点的探索议题收纳于低对比次级区块，防止与今日硬性交付承诺混排造成视觉焦虑。",
    },
    "SCN-06": {
        "brand": "KINETIC ACOUSTICS 声学实验室",
        "kicker": "NEARFIELD MONITOR · COAXIAL WAVEGUIDE",
        "kicker_zh": "近场声学监听 · 同轴波导实测",
        "title_a": "把录音棚级同轴相位控制，凝缩进桌面两升锻造铝腔",
        "lead_a": "不靠空洞修辞堆砌卖点：首屏以高反差声学波导实测场与 ±1.4dB 轴向频响证据建立专业判断。",
        "title_c": "CHRONO OPTICS 建筑移轴镜头：零畸变非球面镀膜光学系统",
        "lead_c": "以边缘解析力实测图谱与黄铜齿圈机械公差为核心叙事，让器物形态与工程证据在同一视线动线自然递进。",
        "sec1": "一体压铸阻尼肋与离轴相位一致性",
        "p1": "腔体内部布置非对称驻波消解肋，在 45Hz 至 22kHz 全频段保持严苛的群延迟线性度，桌面近场监听无需繁琐声学改造。",
        "sec2": "三种桌面声场边界拨杆适配",
        "p2": "针对靠墙摆放、悬臂支架与自由中场提供硬件级低频搁架补偿，三秒完成房间声学匹配。",
    },
    "SCN-07": {
        "brand": "STUDIO LIN 林间策展档案",
        "kicker": "CURATED EXHIBITION MONOGRAPH · 2021–2026",
        "kicker_zh": "五年策展文献集 · 2021–2026",
        "title_a": "纸本印张、美术馆导视与城市公共字体的五年材料档案",
        "lead_a": "策展画册拒绝退化为等大九宫格缩略图：以大幅棚拍文献图版、留白呼吸与纸张克重批注建立鲜明观看立场。",
        "title_c": "北方船坞与潮汐混凝土：海岸工业遗存五年田野影像志",
        "lead_c": "摒弃千篇一律的圆角卡片瀑布流，用跨栏主图与克制的测绘边注交替推进，保留建筑肌理原本的尺度张力。",
        "sec1": "年度委托档案：市立美术馆石材与铜字导视系统",
        "p1": "顺应清水混凝土立面采光角度设计无反光微喷砂黄铜字牌，在降低四成寻路迷途率的同时保留空间静谧感。",
        "sec2": "独立出版印张与活字网格手稿",
        "p2": "每组档案完整记录棉纸克重、油墨密度与四栏基线网格设定，让形式美感回归可核查的印刷工艺事实。",
    },
    "SCN-08": {
        "brand": "KANSO LAB 器物工坊",
        "kicker": "HAND-SPUN BRASS & AMERICAN WALNUT · KYOTO / SHANGHAI",
        "kicker_zh": "手工旋压黄铜与北美黑胡桃木 · 器物详考",
        "title_a": "三次退火黄铜旋压与黑胡桃木底座：三款六十度手冲滤杯详考",
        "lead_a": "质感器物页既要有展现车削拉丝肌理与暖光金属光泽的静物舞台，又要把口径、导流肋高度与风味取向对比得清清楚楚。",
        "title_c": "锻打青纸钢厨刀工坊：三款主厨牛刀刃口几何与胡桃木柄档案",
        "lead_c": "以真实金属肌理棚拍与精确几何截面建立器物信任：兼顾温暖手工作坊氛围与严谨的三款规格选型矩阵。",
        "sec1": "二十四道螺旋导流肋的 1.35mm 排气公差",
        "p1": "每只滤杯均由整张无铅黄铜板手工旋压成型，胡桃木隔热托经植物木蜡油三遍封护，确保湿手握持稳固温润。",
        "sec2": "三款杯型规格参数与萃取风味选型表",
        "p2": "01 号短锥适合浅烘花果调快速手冲，02 号经典锥平衡甜感与醇厚度，03 号平底宽杯专为深烘圆润口感调校。",
    },
    "SCN-09": {
        "brand": "AETHER AUDIO · M1 FIELD RECORDER",
        "kicker": "CINEMA LAUNCH · 32-BIT FLOAT DUAL-CAPSULE STAGE",
        "kicker_zh": "声学影像发布 · 32 位浮点双振膜舞台",
        "title_a": "五轴钛金属机身与镀金双振膜：随滚动分幕拆解声学现场",
        "lead_a": "镜头与文字协同推进的发布专题：第一幕凝视钛金属声学外观，第二幕微距切入镀金电容振膜，第三幕实时比对双轨动态波形。",
        "title_c": "LUMINA S1 全画幅电影寻像器：分幕演进的光学棱镜与波形监看舞台",
        "lead_c": "随滚动与分幕按钮平滑切换的视觉叙事舞台：每一幕维持单一视觉焦点、高对比字幕保护与完整的减动效静态等价阅读。",
        "sec1": "第二幕 · 6 微米镀金聚酯振膜与超低底噪前级",
        "p1": "双 XY 立体声麦克风舱采用独立悬浮减震几何，等效自噪声低至 -129 dBu，无需手动增益即可完整捕捉耳语与雷鸣。",
        "sec2": "第三幕 · 声场动态包络与关键技术规格",
        "p2": "支持一键暂停舞台动效或按章节直达三幕节点；开启系统减弱动态效果时自动切换为清晰三幕静态图版对照。",
    },
    "SCN-10": {
        "brand": "MODULA-01 桌面模块化合成器空间",
        "kicker": "REALTIME WEBGL 3D INSPECTOR · CNC ALUMINUM & BRASS",
        "kicker_zh": "三维结构检视台 · 铝合金腔体与黄铜旋钮",
        "title_a": "360° 实时旋转检视铝合金腔体、黄铜电位器与镀金滤波电路板",
        "lead_a": "能真正检查工程结构的实时产品空间：直接拖拽舞台旋转观察剪影与光影变化，点击三处部件热点同步查看尺寸材质，并可一键回到总览。",
        "title_c": "VORTEX-X 精密行星减速器：实时 3D 啮合结构检视与轴承热点读数",
        "lead_c": "面向结构核查的交互式 WebGL 舞台：桌面与移动端均保留充足页面滚动与清晰参数读数面板，不将用户困在全屏画布中。",
        "sec1": "部件级空间锚点与结构拆解说明",
        "p1": "通过实时 PBR 光照渲染整块阳极氧化铝切削外壳、滚花黄铜阻尼旋钮与内部双层镀金运算放大板，支持热点聚焦与总览复位。",
        "sec2": "核心机械公差与接口配置清单",
        "p2": "配备全尺寸平衡立体声输出、USB-C 双向音频接口与 CV/Gate 模拟时钟同步孔，整机重量 1,180 克。",
    },
    "SCN-11": {
        "brand": "CHRONICLE SPACE 数字建筑沉浸展",
        "kicker": "SPATIAL EXHIBITION · THREE PAVILION WAYPOINTS",
        "kicker_zh": "三维空间导览 · 三座展厅路径停靠点",
        "title_a": "光影廊道与几何穹顶：沿三座空间展厅推进的数字建筑展",
        "lead_a": "空间路径推进的沉浸展览：结合实时 WebGL 建筑体块舞台、展厅路径节点切换与章节导览文字，兼顾自由环视与减动效直达。",
        "title_c": "深海声呐地形志：沿三处海沟测绘坐标推进的空间纪实展",
        "lead_c": "受控节奏的实时空间叙事：每个展厅停靠点同步更新三维视角、策展解读与构件尺度标注，随时可一键返回序厅总览。",
        "sec1": "第二展厅 · 悬挑折板采光井与声学漫反射几何",
        "p1": "通过三组倾角各异的清水混凝土折板将北向天光柔和导入地下展厅，观众可拖拽旋转检视折板咬合节点或点击热点读取跨度数据。",
        "sec2": "第三展厅 · 展览铭牌与结构尺度索引",
        "p2": "全部展厅路径同时支持滚动推进、顶部章节直达按钮与一键复位序厅视角，小屏视口自动压缩画布高度以保持导览文字同屏可读。",
    },
}


PALETTES: Dict[str, Dict[str, str]] = {
    "editorial_paper": {
        "bg": "#f6f2ea",
        "surface": "#ece5d8",
        "surface_alt": "#e3dac9",
        "fg": "#171412",
        "muted": "#575049",
        "border": "rgba(23, 20, 18, 0.16)",
        "accent": "#92400e",
        "accent_fg": "#fffbeb",
        "dark_mode": "0",
    },
    "warm_oat_sage": {
        "bg": "#f7f4ee",
        "surface": "#efe9dd",
        "surface_alt": "#e4dccb",
        "fg": "#1c2421",
        "muted": "#4d5853",
        "border": "rgba(28, 36, 33, 0.14)",
        "accent": "#2c5e4f",
        "accent_fg": "#ffffff",
        "dark_mode": "0",
    },
    "terracotta_linen": {
        "bg": "#faf6f0",
        "surface": "#f1e9dd",
        "surface_alt": "#e6dbc9",
        "fg": "#231c18",
        "muted": "#594d45",
        "border": "rgba(35, 28, 24, 0.14)",
        "accent": "#9a3412",
        "accent_fg": "#fff7ed",
        "dark_mode": "0",
    },
    "swiss_ivory": {
        "bg": "#f7f5f0",
        "surface": "#edeae2",
        "surface_alt": "#e2ddd2",
        "fg": "#141413",
        "muted": "#52514e",
        "border": "rgba(20, 20, 19, 0.18)",
        "accent": "#b91c1c",
        "accent_fg": "#ffffff",
        "dark_mode": "0",
    },
    "obsidian_amber": {
        "bg": "#0b0d11",
        "surface": "#131720",
        "surface_alt": "#1b212e",
        "fg": "#f4f1ea",
        "muted": "#9ca3af",
        "border": "rgba(244, 241, 234, 0.15)",
        "accent": "#f59e0b",
        "accent_fg": "#0b0d11",
        "dark_mode": "1",
    },
    "slate_telemetry": {
        "bg": "#0b0f17",
        "surface": "#111827",
        "surface_alt": "#1e293b",
        "fg": "#f1f5f9",
        "muted": "#94a3b8",
        "border": "rgba(148, 163, 184, 0.20)",
        "accent": "#38bdf8",
        "accent_fg": "#082f49",
        "dark_mode": "1",
    },
    "crisp_nordic": {
        "bg": "#f4f6f8",
        "surface": "#e8edf2",
        "surface_alt": "#dde5ec",
        "fg": "#0f172a",
        "muted": "#475569",
        "border": "rgba(15, 23, 42, 0.15)",
        "accent": "#0f766e",
        "accent_fg": "#ffffff",
        "dark_mode": "0",
    },
}


WARM_PRIMARY_SCENES = {"SCN-01", "SCN-03", "SCN-05", "SCN-08"}


def _select_palettes_for_scn(scn: str) -> Dict[str, Dict[str, str]]:
    if scn in ("SCN-04", "SCN-10"):
        return {"A1": PALETTES["slate_telemetry"], "A2": PALETTES["warm_oat_sage"], "C1": PALETTES["crisp_nordic"]}
    if scn in ("SCN-09", "SCN-11", "SCN-06"):
        return {"A1": PALETTES["obsidian_amber"], "A2": PALETTES["terracotta_linen"], "C1": PALETTES["slate_telemetry"]}
    if scn in ("SCN-02", "SCN-07"):
        return {"A1": PALETTES["swiss_ivory"], "A2": PALETTES["warm_oat_sage"], "C1": PALETTES["crisp_nordic"]}
    if scn == "SCN-08":
        return {"A1": PALETTES["terracotta_linen"], "A2": PALETTES["obsidian_amber"], "C1": PALETTES["warm_oat_sage"]}
    return {"A1": PALETTES["warm_oat_sage"], "A2": PALETTES["crisp_nordic"], "C1": PALETTES["editorial_paper"]}


def _common_head(title: str, css: str, include_three_importmap: bool = False) -> str:
    importmap = ""
    if include_three_importmap:
        importmap = """
  <script type="importmap">
    {
      "imports": {
        "three": "/node_modules/three/build/three.module.js"
      }
    }
  </script>"""
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">{importmap}
  <title>{title}</title>
  <style>
    *, *::before, *::after {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", system-ui, sans-serif; -webkit-font-smoothing: antialiased; }}
    :where(a:any-link, button, input, select):focus-visible {{ outline: 2px solid currentColor; outline-offset: 2px; }}
    svg, img, canvas {{ display: block; max-inline-size: 100%; }}
    img {{ block-size: auto; }}
    {css}
  </style>
</head>"""


def _responsive_table_css(p: Dict[str, str], warm_tactile: bool = False) -> str:
    cap_style = (
        f"text-align: left; font-size: 0.84rem; letter-spacing: 0.02em; color: {p['muted']}; padding-bottom: 10px; font-weight: 600;"
        if warm_tactile
        else f"text-align: left; font-size: 0.82rem; letter-spacing: 0.06em; text-transform: uppercase; color: {p['muted']}; padding-bottom: 10px; font-weight: 600;"
    )
    return f"""
    .table-region {{ container-type: inline-size; inline-size: 100%; overflow-x: auto; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 0.92rem; font-variant-numeric: tabular-nums; }}
    caption {{ {cap_style} }}
    th, td {{ padding: 11px 12px; border-bottom: 1px solid {p['border']}; text-align: left; }}
    th {{ font-weight: 600; background: {p['surface']}; position: sticky; top: 0; }}
    @container (max-width: 600px) {{
      table, caption, thead, tbody, tr, th, td {{ display: block; }}
      caption {{ inline-size: 100%; }}
      thead {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0,0,0,0); }}
      tr {{ padding: 12px 0; border-bottom: 1px solid {p['border']}; }}
      td {{ border: none; padding: 4px 0; display: flex; justify-content: space-between; gap: 12px; }}
      td::before {{ content: attr(data-label); font-weight: 600; color: {p['muted']}; }}
    }}
    """


def _rich_procedural_canvas_script(canvas_id: str, mode: str = "acoustic") -> str:
    """Generates rich high-entropy procedural micro-textured visual art on a 2D canvas."""
    return f"""
<script>
(() => {{
  const c = document.getElementById("{canvas_id}");
  if (!c) return;
  const ctx = c.getContext("2d");
  const W = c.width, H = c.height;
  const img = ctx.createImageData(W, H);
  const d = img.data;
  for (let y = 0; y < H; y++) {{
    const ny = y / H;
    for (let x = 0; x < W; x++) {{
      const nx = x / W;
      const idx = (y * W + x) * 4;
      const grain = Math.sin(x * 0.37 + y * 0.19) * Math.cos(x * 0.11 - y * 0.29) * 18
                  + Math.sin((x * x + y * y) * 0.0018) * 14;
      const rWave = Math.hypot(nx - 0.56, (ny - 0.5) * 1.15);
      const rings = Math.sin(rWave * 42.0) * Math.exp(-rWave * 2.6) * 58;
      const base = "{mode}" === "archival"
        ? 218 - ny * 52 + rings * 0.65 + grain
        : 34 + (1.0 - rWave) * 135 + rings + grain;
      const v = Math.max(8, Math.min(246, base));
      d[idx] = Math.min(255, v * ("{mode}" === "archival" ? 1.02 : 1.12));
      d[idx + 1] = Math.min(255, v * 0.96);
      d[idx + 2] = Math.min(255, v * ("{mode}" === "archival" ? 0.88 : 0.78));
      d[idx + 3] = 255;
    }}
  }}
  ctx.putImageData(img, 0, 0);
  // Crisp harmonic trace overlay
  ctx.strokeStyle = "{mode}" === "archival" ? "rgba(185, 28, 28, 0.78)" : "rgba(245, 158, 11, 0.85)";
  ctx.lineWidth = 2;
  ctx.beginPath();
  for (let x = 24; x < W - 24; x += 3) {{
    const t = (x - 24) / (W - 48);
    const y = H * 0.52 + Math.sin(t * 18.8) * Math.cos(t * 5.2) * (H * 0.26) * (1 - 0.35 * t);
    if (x === 24) ctx.moveTo(x, y); else ctx.lineTo(x, y);
  }}
  ctx.stroke();
}})();
</script>"""


def _render_v2_functional_reading(
    scn: str, p: Dict[str, str], copy_var: str, alt: bool, warm_tactile: bool = False
) -> str:
    c = SCENE_COPY[scn]
    title = c["title_c"] if copy_var == "C" else c["title_a"]
    lead = c["lead_c"] if copy_var == "C" else c["lead_a"]
    eyebrow_text = c["kicker_zh"] if warm_tactile else c["kicker"]
    eyebrow_cls = "eyebrow-pill" if warm_tactile else "kicker"
    serif_h1 = scn in ("SCN-02", "SCN-03") or warm_tactile
    h1_font = '"Songti SC", "Noto Serif SC", Georgia, serif' if serif_h1 else '"Inter", "PingFang SC", system-ui, sans-serif'
    h1_size = "clamp(1.75rem, 1.35rem + 1.8vw, 2.35rem)" if scn in ("SCN-04", "SCN-05", "SCN-01") else "clamp(2.15rem, 1.5rem + 2.4vw, 3.1rem)"
    media_radius = "border-radius:12px;" if warm_tactile else ""

    if scn == "SCN-02":
        media_block = f"""
        <figure class="wide-artifact" data-visual-anchor>
          <picture>
            <source type="image/webp" srcset="/assets/generated/swiss_typography_archival.webp">
            <img src="/assets/generated/swiss_typography_archival.jpg" width="1376" height="768" fetchpriority="high" decoding="async" alt="四栏瑞士模块网格与活字间距规归档图版" style="aspect-ratio:16/9;object-fit:cover;{media_radius}border-bottom:1px solid {p['border']};">
          </picture>
          <figcaption class="caption">图 1 · 四栏基线模块与行宽约束实测图版（正文 65ch 黄金阅读区 vs 1040px 跨栏文献图版）。</figcaption>
        </figure>"""
        extra_script = ""
    elif scn == "SCN-03":
        sub_eyebrow = "奇次谐波阶数调控" if warm_tactile else "HARMONIC ORDER CONTROL"
        media_block = f"""
        <section class="wide-artifact lab-grid" aria-label="交互谐波实验台">
          <div class="lab-controls">
            <span class="{eyebrow_cls}">{sub_eyebrow}</span>
            <label for="harm-range" style="display:block;font-weight:600;margin:8px 0 6px;">奇次谐波阶数 N：<output id="harm-out" style="font-variant-numeric:tabular-nums;">9</output> 阶</label>
            <input id="harm-range" type="range" min="1" max="19" step="2" value="9" style="width:100%;min-block-size:32px;">
            <p style="font-size:0.88rem;color:{p['muted']};margin:8px 0 0;">吉布斯过冲峰值稳定于 <strong>8.95%</strong>，平顶均方误差降至 <code style="font-variant-numeric:tabular-nums;">0.014</code>。</p>
          </div>
          <figure style="margin:0;" data-visual-anchor>
            <canvas id="fourier-canvas" width="640" height="280" style="width:100%;height:auto;{media_radius}border:1px solid {p['border']};"></canvas>
            <figcaption class="caption">实时方波级数部分和与吉布斯跳变沿包络。</figcaption>
          </figure>
        </section>"""
        extra_script = _rich_procedural_canvas_script("fourier-canvas", "archival" if p["dark_mode"] == "0" else "acoustic")
    elif scn == "SCN-04":
        media_block = f"""
        <section class="wide-artifact" aria-label="筛选与实例对比矩阵">
          <div class="toolbar">
            <label>最低显存 <select aria-label="最低显存"><option>全部规格 (24GB–141GB)</option><option>80GB+ 大模型档</option></select></label>
            <label>互联拓扑 <select aria-label="互联拓扑"><option>NVLink / PCIe 全部</option><option>仅 NVLink 900GB/s</option></select></label>
            <button type="button" class="btn-primary">导出 CSV 基准单</button>
          </div>
          <div class="table-region">
            <table>
              <caption>云端 GPU 实例实测吞吐、显存带宽与每百万词元成本矩阵</caption>
              <thead><tr><th scope="col">实例型号</th><th scope="col">显存容量</th><th scope="col">显存带宽</th><th scope="col">FP16 吞吐</th><th scope="col">单时租价</th><th scope="col">百万词元成本</th></tr></thead>
              <tbody>
                <tr><td data-label="实例型号"><strong>H200-SXM-141G</strong></td><td data-label="显存容量">141 GB</td><td data-label="显存带宽">4,800 GB/s</td><td data-label="FP16 吞吐">6,420 tok/s</td><td data-label="单时租价">$4.60/h</td><td data-label="百万词元成本">$0.199</td></tr>
                <tr><td data-label="实例型号"><strong>H100-SXM-80G</strong></td><td data-label="显存容量">80 GB</td><td data-label="显存带宽">3,350 GB/s</td><td data-label="FP16 吞吐">4,890 tok/s</td><td data-label="单时租价">$3.40/h</td><td data-label="百万词元成本">$0.193</td></tr>
                <tr><td data-label="实例型号"><strong>A100-SXM-80G</strong></td><td data-label="显存容量">80 GB</td><td data-label="显存带宽">2,039 GB/s</td><td data-label="FP16 吞吐">2,310 tok/s</td><td data-label="单时租价">$1.85/h</td><td data-label="百万词元成本">$0.222</td></tr>
                <tr><td data-label="实例型号"><strong>L40S-PCIe-48G</strong></td><td data-label="显存容量">48 GB</td><td data-label="显存带宽">864 GB/s</td><td data-label="FP16 吞吐">1,640 tok/s</td><td data-label="单时租价">$1.12/h</td><td data-label="百万词元成本">$0.190</td></tr>
              </tbody>
            </table>
          </div>
        </section>"""
        extra_script = ""
    elif scn == "SCN-05":
        b0 = "优先推进 · 预计 45 分钟" if warm_tactile else "P0 · 45 MIN"
        b1 = "次席事项 · 预计 30 分钟" if warm_tactile else "P1 · 30 MIN"
        b2 = "常规核对 · 预计 25 分钟" if warm_tactile else "P1 · 25 MIN"
        media_block = f"""
        <section class="action-panel" aria-label="今日首要行动队列">
          <div class="action-row">
            <div><span class="{eyebrow_cls}">{b0}</span><strong style="display:block;margin-top:4px;">完成核心支付网关幂等锁代码评审</strong><span class="meta">阻塞下游预发联调 · PR #418</span></div>
            <button type="button" class="btn-primary">标记完成</button>
          </div>
          <div class="action-row">
            <div><span class="{eyebrow_cls}">{b1}</span><strong style="display:block;margin-top:4px;">核对十一月算力预算峰值与自动缩容阈值</strong><span class="meta">财务双周例会输入 · 含只读快照</span></div>
            <button type="button" class="btn-ghost">开始计时</button>
          </div>
          <div class="action-row" style="border-bottom:none;">
            <div><span class="{eyebrow_cls}">{b2}</span><strong style="display:block;margin-top:4px;">归档移动端 320px 视口回归截图回执</strong><span class="meta">质量门禁必检项</span></div>
            <button type="button" class="btn-ghost">查看清单</button>
          </div>
        </section>"""
        extra_script = ""
    else:  # SCN-01
        chk_badge = "核验状态 · 3 项齐全" if warm_tactile else "CHECKLIST · 3/3 READY"
        media_block = f"""
        <section class="wide-artifact form-split" aria-label="补贴申报填写与实时要件核对">
          <form class="clean-form" onsubmit="return false;">
            <label>项目负责人姓名 <input type="text" value="林知远" autocomplete="name" aria-label="项目负责人姓名"></label>
            <label>依托实验室备案号 <input type="text" value="LAB-2026-0842" style="font-variant-numeric:tabular-nums;" aria-label="依托实验室备案号"></label>
            <label>申请设备购置总额（万元） <input type="number" value="48.5" style="font-variant-numeric:tabular-nums;" aria-label="申请设备购置总额"></label>
            <div style="display:flex;gap:12px;flex-wrap:wrap;margin-top:8px;">
              <button type="submit" class="btn-primary">核验并进入第 3 步</button>
              <button type="button" class="btn-ghost">保存本地草稿回执</button>
            </div>
          </form>
          <aside class="check-rail" aria-label="要件实时核对">
            <span class="{eyebrow_cls}">{chk_badge}</span>
            <p style="margin:8px 0 6px;font-weight:600;">采购伦理备案号已联网核验通过</p>
            <p style="margin:0;font-size:0.88rem;color:{p['muted']};">回执编号：<code style="font-variant-numeric:tabular-nums;">REC-9941-A</code> · 预计初审周期 3 个工作日。</p>
          </aside>
        </section>"""
        extra_script = ""

    artifact_box_css = (
        f"margin: 0 0 56px; background: {p['surface']}; border: 1px solid {p['border']}; border-radius: 16px; padding: clamp(18px, 2.8vw, 28px); box-shadow: 0 8px 24px rgba(15, 23, 42, 0.06);"
        if warm_tactile
        else f"margin: 0 0 56px; background: {p['surface']}; border-top: 2px solid {p['fg']}; border-bottom: 1px solid {p['border']}; padding: clamp(16px, 2.6vw, 26px); box-shadow: inset 0 1px 0 rgba(255,255,255,0.08);"
    )
    action_panel_css = (
        f"max-width: 760px; margin-bottom: 56px; background: {p['surface']}; border: 1px solid {p['border']}; border-radius: 16px; padding: 8px 22px; box-shadow: 0 8px 24px rgba(15, 23, 42, 0.06);"
        if warm_tactile
        else f"max-width: 760px; margin-bottom: 56px; border-top: 2px solid {p['fg']};"
    )
    btn_radius = "border-radius: 999px;" if warm_tactile else ""
    input_radius = "border-radius: 10px;" if warm_tactile else ""
    h1_track = "0.01em" if warm_tactile else "-0.024em"

    css = f"""
    body {{ background: {p['bg']}; color: {p['fg']}; line-height: 1.68; }}
    header {{ border-bottom: 1px solid {p['border']}; background: {p['surface']}; padding: 14px clamp(18px, 4vw, 48px); display: flex; justify-content: space-between; align-items: center; gap: 16px; flex-wrap: wrap; }}
    .brand {{ font-weight: 700; font-size: 0.92rem; letter-spacing: 0.03em; }}
    .kicker {{ font-size: 0.76rem; font-weight: 700; letter-spacing: 0.11em; text-transform: uppercase; color: {p['accent']}; font-family: ui-monospace, "JetBrains Mono", Consolas, monospace; }}
    .eyebrow-pill {{ display: inline-flex; align-items: center; padding: 4px 12px; border-radius: 999px; background: {p['surface_alt']}; color: {p['accent']}; border: 1px solid {p['border']}; font-size: 0.78rem; font-weight: 600; letter-spacing: 0.03em; }}
    main {{ max-width: 1140px; margin: 0 auto; padding: clamp(24px, 4vw, 48px) clamp(18px, 4vw, 48px) 72px; }}
    .lead-band {{ max-width: {'740px' if alt else '670px'}; margin-bottom: 34px; }}
    h1 {{ font-family: {h1_font}; font-size: {h1_size}; line-height: 1.16; letter-spacing: {h1_track}; margin: 10px 0 12px; font-weight: 750; text-wrap: balance; }}
    .lead {{ font-size: 1.04rem; color: {p['muted']}; margin: 0; text-wrap: pretty; }}
    .wide-artifact {{ {artifact_box_css} }}
    .caption {{ font-size: 0.85rem; color: {p['muted']}; margin-top: 10px; }}
    .prose-section {{ max-width: 650px; margin-bottom: 58px; padding-top: 18px; border-top: 1px solid {p['border']}; }}
    .prose-section h2 {{ font-size: clamp(1.22rem, 1rem + 0.9vw, 1.48rem); line-height: 1.28; letter-spacing: {'0.005em' if warm_tactile else '-0.015em'}; margin: 0 0 10px; text-wrap: balance; }}
    .prose-section p {{ font-size: 1rem; margin: 0; text-wrap: pretty; }}
    .toolbar {{ display: flex; gap: 14px; flex-wrap: wrap; align-items: center; margin-bottom: 16px; padding-bottom: 14px; border-bottom: 1px solid {p['border']}; }}
    select, input[type="text"], input[type="number"] {{ min-block-size: 36px; padding: 6px 12px; background: {p['bg']}; color: {p['fg']}; border: 1px solid {p['border']}; {input_radius} font-size: 0.92rem; }}
    .btn-primary {{ min-block-size: 36px; padding: 8px 18px; background: {p['accent']}; color: {p['accent_fg']}; border: none; {btn_radius} font-weight: 600; cursor: pointer; }}
    .btn-ghost {{ min-block-size: 36px; padding: 8px 18px; background: transparent; color: {p['fg']}; border: 1px solid {p['border']}; {btn_radius} font-weight: 600; cursor: pointer; }}
    .action-panel {{ {action_panel_css} }}
    .action-row {{ display: flex; justify-content: space-between; align-items: center; gap: 16px; padding: 16px 0; border-bottom: 1px solid {p['border']}; flex-wrap: wrap; }}
    .meta {{ font-size: 0.86rem; color: {p['muted']}; display: block; margin-top: 3px; }}
    .lab-grid, .form-split {{ display: grid; grid-template-columns: minmax(240px, 1fr) minmax(280px, 1.35fr); gap: 24px; align-items: start; }}
    .clean-form {{ display: grid; gap: 12px; }}
    .clean-form label {{ display: grid; gap: 5px; font-size: 0.9rem; font-weight: 600; }}
    .check-rail {{ padding: {'14px 16px' if warm_tactile else '0 0 0 18px'}; background: {p['surface_alt'] if warm_tactile else 'transparent'}; {'border-radius: 12px; border: 1px solid ' + p['border'] + ';' if warm_tactile else 'border-left: 2px solid ' + p['accent'] + ';'} }}
    {_responsive_table_css(p, warm_tactile)}
    @media (max-width: 760px) {{
      .lab-grid, .form-split {{ grid-template-columns: 1fr; }}
      .check-rail {{ {'padding: 14px 16px;' if warm_tactile else 'padding-left: 0; padding-top: 14px; border-left: none; border-top: 1px solid ' + p['border'] + ';'} }}
    }}
    """
    return f"""{_common_head(f"{c['brand']} — {title}", css)}
<body>
  <header>
    <span class="brand">{c['brand']}</span>
    <span class="{eyebrow_cls}">{eyebrow_text}</span>
  </header>
  <main>
    <section class="lead-band">
      <span class="{eyebrow_cls}">{eyebrow_text}</span>
      <h1>{title}</h1>
      <p class="lead">{lead}</p>
    </section>
    {media_block}
    <article class="prose-section">
      <h2>{c['sec1']}</h2>
      <p>{c['p1']}</p>
    </article>
    <article class="prose-section" style="margin-bottom:0;">
      <h2>{c['sec2']}</h2>
      <p>{c['p2']}</p>
    </article>
  </main>{extra_script}
</body></html>"""


def _render_v2_brand_editorial(
    scn: str, p: Dict[str, str], copy_var: str, alt: bool, warm_tactile: bool = False
) -> str:
    c = SCENE_COPY[scn]
    title = c["title_c"] if copy_var == "C" else c["title_a"]
    lead = c["lead_c"] if copy_var == "C" else c["lead_a"]
    eyebrow_text = c["kicker_zh"] if warm_tactile else c["kicker"]
    eyebrow_cls = "eyebrow-pill" if warm_tactile else "kicker"
    img_radius = "border-radius:16px;" if warm_tactile else ""

    if scn == "SCN-08":
        hero_media = f"""
        <figure style="margin:0;" data-visual-anchor>
          <picture>
            <source type="image/webp" srcset="/assets/generated/coffee_brass_walnut_hero.webp">
            <img src="/assets/generated/coffee_brass_walnut_hero.jpg" width="1376" height="768" fetchpriority="high" decoding="async" alt="手工拉丝黄铜圆锥滤杯与北美黑胡桃木底座静物摄影" style="aspect-ratio:16/9;object-fit:cover;{img_radius}">
          </picture>
          <figcaption class="caption">02 号旋压黄铜滤杯 · 24 道 1.35mm 螺旋导流肋与植物木蜡油胡桃木托座。</figcaption>
        </figure>"""
        extra_script = ""
    elif scn == "SCN-07":
        hero_media = f"""
        <figure style="margin:0;" data-visual-anchor>
          <picture>
            <source type="image/webp" srcset="/assets/generated/swiss_typography_archival.webp">
            <img src="/assets/generated/swiss_typography_archival.jpg" width="1376" height="768" fetchpriority="high" decoding="async" alt="展览出版物四栏网格印张与金属字规归档摄影" style="aspect-ratio:16/9;object-fit:cover;{img_radius}">
          </picture>
          <figcaption class="caption">馆藏委托档案 No.07 · 300g 纯棉无酸纸印张与朱红四栏基线母版。</figcaption>
        </figure>"""
        extra_script = ""
    else:  # SCN-06
        hero_media = f"""
        <figure style="margin:0;" data-visual-anchor>
          <canvas id="brand-waveguide" width="760" height="440" style="width:100%;height:auto;{img_radius}"></canvas>
          <figcaption class="caption">实测同轴铝镁波导声压级等高场（45Hz–22kHz 轴向线性度 ±1.4 dB）。</figcaption>
        </figure>"""
        extra_script = _rich_procedural_canvas_script("brand-waveguide", "acoustic")

    spec_band = ""
    if scn == "SCN-08":
        spec_eyebrow = "杯型规格与萃取风味对照" if warm_tactile else "SPECIFICATION & BREW PROFILE"
        spec_band = f"""
        <section class="spec-band" aria-label="三款滤杯型号规格对照">
          <span class="{eyebrow_cls}">{spec_eyebrow}</span>
          <h2 style="font-size:1.45rem;letter-spacing:{'0.005em' if warm_tactile else '-0.015em'};margin:8px 0 16px;">{c['sec2']}</h2>
          <div class="table-region">
            <table>
              <caption>三款旋压黄铜滤杯几何公差与推荐萃取参数</caption>
              <thead><tr><th scope="col">型号</th><th scope="col">适用杯量</th><th scope="col">上口内径</th><th scope="col">黄铜净重</th><th scope="col">推荐烘焙度</th><th scope="col">工坊定价</th></tr></thead>
              <tbody>
                <tr><td data-label="型号"><strong>KOBO-01 短锥</strong></td><td data-label="适用杯量">1–2 杯</td><td data-label="上口内径">96 mm</td><td data-label="黄铜净重">165 g</td><td data-label="推荐烘焙度">浅烘花果调</td><td data-label="工坊定价">¥680</td></tr>
                <tr><td data-label="型号"><strong>KOBO-02 经典锥</strong></td><td data-label="适用杯量">2–4 杯</td><td data-label="上口内径">116 mm</td><td data-label="黄铜净重">228 g</td><td data-label="推荐烘焙度">中浅至中深平衡</td><td data-label="工坊定价">¥790</td></tr>
                <tr><td data-label="型号"><strong>KOBO-03 宽平流</strong></td><td data-label="适用杯量">3–5 杯</td><td data-label="上口内径">128 mm</td><td data-label="黄铜净重">264 g</td><td data-label="推荐烘焙度">深烘醇厚曼特宁</td><td data-label="工坊定价">¥880</td></tr>
              </tbody>
            </table>
          </div>
        </section>"""

    spec_box_css = (
        f"background: {p['surface']}; padding: clamp(22px, 3vw, 34px); border: 1px solid {p['border']}; border-radius: 18px; box-shadow: 0 10px 28px rgba(35, 28, 24, 0.06);"
        if warm_tactile
        else f"background: {p['surface']}; padding: clamp(20px, 3vw, 34px); border-top: 2px solid {p['fg']}; box-shadow: inset 0 1px 0 rgba(255,255,255,0.08);"
    )
    duo_box_css = (
        f"display: grid; grid-template-columns: minmax(220px, 0.75fr) minmax(300px, 1.25fr); gap: 36px; padding: clamp(22px, 3vw, 32px); background: {p['surface']}; border: 1px solid {p['border']}; border-radius: 18px; margin-bottom: 56px; box-shadow: 0 8px 22px rgba(35, 28, 24, 0.05);"
        if warm_tactile
        else f"display: grid; grid-template-columns: minmax(220px, 0.75fr) minmax(300px, 1.25fr); gap: 36px; padding: 28px 0 56px; border-bottom: 1px solid {p['border']}; margin-bottom: 56px;"
    )
    btn_rad = "border-radius: 999px;" if warm_tactile else ""
    duo_eyebrow = "工艺细节纪实 · 01" if warm_tactile else "CRAFT EVIDENCE · 01"

    css = f"""
    body {{ background: {p['bg']}; color: {p['fg']}; line-height: 1.65; }}
    header {{ padding: 18px clamp(20px, 5vw, 64px); border-bottom: 1px solid {p['border']}; background: {p['surface'] if warm_tactile else 'transparent'}; display: flex; justify-content: space-between; align-items: center; gap: 16px; flex-wrap: wrap; }}
    .brand {{ font-weight: 700; letter-spacing: {'0.04em' if warm_tactile else '0.08em'}; font-size: 0.88rem; }}
    .kicker {{ font-size: 0.75rem; font-weight: 700; letter-spacing: 0.12em; text-transform: uppercase; color: {p['accent']}; font-family: ui-monospace, Consolas, monospace; }}
    .eyebrow-pill {{ display: inline-flex; align-items: center; padding: 4px 12px; border-radius: 999px; background: {p['surface_alt']}; color: {p['accent']}; border: 1px solid {p['border']}; font-size: 0.78rem; font-weight: 600; letter-spacing: 0.03em; }}
    main {{ max-width: 1240px; margin: 0 auto; padding: clamp(28px, 4.5vw, 56px) clamp(20px, 5vw, 64px) 84px; }}
    .hero-stage {{ display: grid; grid-template-columns: {'1.15fr 0.95fr' if alt else '0.95fr 1.15fr'}; gap: clamp(24px, 4vw, 56px); align-items: center; padding-bottom: 56px; border-bottom: 1px solid {p['border']}; margin-bottom: 64px; }}
    h1 {{ font-family: "Songti SC", "Noto Serif SC", Georgia, serif; font-size: clamp(2.25rem, 1.5rem + 2.8vw, 3.45rem); line-height: 1.14; letter-spacing: {'0.01em' if warm_tactile else '-0.026em'}; margin: 12px 0 16px; font-weight: 700; text-wrap: balance; }}
    .lead {{ font-size: 1.05rem; color: {p['muted']}; max-width: 54ch; margin: 0 0 24px; text-wrap: pretty; }}
    .cta-row {{ display: flex; gap: 14px; flex-wrap: wrap; }}
    .btn-primary {{ min-block-size: 40px; padding: 10px 22px; background: {p['accent']}; color: {p['accent_fg']}; border: none; {btn_rad} font-weight: 600; letter-spacing: 0.03em; cursor: pointer; transition: transform 180ms ease; }}
    .btn-outline {{ min-block-size: 40px; padding: 10px 20px; background: transparent; color: {p['fg']}; border: 1px solid {p['border']}; {btn_rad} font-weight: 600; cursor: pointer; transition: background-color 180ms ease; }}
    .caption {{ font-size: 0.84rem; color: {p['muted']}; margin-top: 10px; }}
    .editorial-duo {{ {duo_box_css} }}
    .editorial-duo h2 {{ font-size: clamp(1.35rem, 1.1rem + 1.2vw, 1.75rem); line-height: 1.24; letter-spacing: {'0.005em' if warm_tactile else '-0.018em'}; margin: 8px 0 0; }}
    .editorial-duo p {{ font-size: 1.02rem; max-width: 60ch; margin: 0; text-wrap: pretty; }}
    .spec-band {{ {spec_box_css} }}
    {_responsive_table_css(p, warm_tactile)}
    @media (max-width: 820px) {{
      .hero-stage, .editorial-duo {{ grid-template-columns: 1fr; }}
    }}
    """
    return f"""{_common_head(f"{c['brand']} — {title}", css)}
<body>
  <header>
    <span class="brand">{c['brand']}</span>
    <span class="{eyebrow_cls}">{eyebrow_text}</span>
  </header>
  <main>
    <section class="hero-stage">
      <div>
        <span class="{eyebrow_cls}">{eyebrow_text}</span>
        <h1>{title}</h1>
        <p class="lead">{lead}</p>
        <div class="cta-row">
          <button type="button" class="btn-primary">预约工坊实测与选型</button>
          <button type="button" class="btn-outline">查阅材料公差档案</button>
        </div>
      </div>
      {hero_media}
    </section>
    <section class="editorial-duo">
      <div>
        <span class="{eyebrow_cls}">{duo_eyebrow}</span>
        <h2>{c['sec1']}</h2>
      </div>
      <p>{c['p1']} {c['p2']}</p>
    </section>
    {spec_band}
  </main>{extra_script}
</body></html>"""


def _render_v2_video_motion_launch(
    scn: str, p: Dict[str, str], copy_var: str, alt: bool, warm_tactile: bool = False
) -> str:
    """SCN-09: Camera & copy choreographed launch page with scroll-act progression, controls & reduced-motion parity."""
    c = SCENE_COPY[scn]
    title = c["title_c"] if copy_var == "C" else c["title_a"]
    lead = c["lead_c"] if copy_var == "C" else c["lead_a"]
    eyebrow_text = c["kicker_zh"] if warm_tactile else c["kicker"]
    eyebrow_cls = "eyebrow-pill" if warm_tactile else "kicker"
    img_rad = "border-radius:16px;" if warm_tactile else ""
    ctrl_rad = "border-radius:999px;" if warm_tactile else ""
    act_band_css = (
        f"display: grid; grid-template-columns: minmax(260px, 0.9fr) minmax(300px, 1.1fr); gap: 36px; align-items: center; padding: 34px; margin-bottom: 28px; background: {p['surface']}; border: 1px solid {p['border']}; border-radius: 18px; box-shadow: 0 8px 24px rgba(15, 23, 42, 0.05); transition: transform 260ms ease, opacity 260ms ease;"
        if warm_tactile
        else f"display: grid; grid-template-columns: minmax(260px, 0.9fr) minmax(300px, 1.1fr); gap: 36px; align-items: center; padding: 48px 0; border-bottom: 1px solid {p['border']}; transition: transform 260ms ease, opacity 260ms ease;"
    )
    act2_eyebrow = "第二幕 · 镀金聚酯振膜微距" if warm_tactile else "ACT 02 · ACOUSTIC DIAPHRAGM"
    act3_eyebrow = "第三幕 · 32 位浮点动态声场" if warm_tactile else "ACT 03 · 32-BIT FLOAT WAVEFIELD"

    css = f"""
    body {{ background: {p['bg']}; color: {p['fg']}; line-height: 1.62; }}
    header {{ position: sticky; top: 0; z-index: 20; backdrop-filter: blur(12px); background: {p['surface']}; border-bottom: 1px solid {p['border']}; padding: 12px clamp(18px, 4vw, 52px); display: flex; justify-content: space-between; align-items: center; gap: 14px; flex-wrap: wrap; }}
    .brand {{ font-weight: 700; letter-spacing: {'0.04em' if warm_tactile else '0.09em'}; font-size: 0.86rem; }}
    .kicker {{ font-size: 0.74rem; font-weight: 700; letter-spacing: 0.12em; text-transform: uppercase; color: {p['accent']}; font-family: ui-monospace, Consolas, monospace; }}
    .eyebrow-pill {{ display: inline-flex; align-items: center; gap: 6px; padding: 4px 12px; border-radius: 999px; background: {p['surface_alt']}; color: {p['accent']}; border: 1px solid {p['border']}; font-size: 0.78rem; font-weight: 600; letter-spacing: 0.03em; }}
    .stage-controls {{ display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }}
    .ctrl-btn {{ min-block-size: 32px; padding: 5px 14px; background: {p['surface_alt']}; color: {p['fg']}; border: 1px solid {p['border']}; {ctrl_rad} font-size: 0.8rem; font-weight: 600; cursor: pointer; }}
    .ctrl-btn[aria-pressed="true"] {{ border-color: {p['accent']}; color: {p['accent']}; }}
    main {{ max-width: 1240px; margin: 0 auto; padding: clamp(22px, 3.5vw, 44px) clamp(18px, 4vw, 52px) 96px; }}
    .act-hero {{ display: grid; grid-template-columns: {'1.1fr 0.9fr' if alt else '0.95fr 1.15fr'}; gap: clamp(22px, 4vw, 48px); align-items: center; padding-bottom: 48px; border-bottom: 1px solid {p['border']}; margin-bottom: 56px; }}
    h1 {{ font-family: {'"Songti SC", "Noto Serif SC", Georgia, serif' if warm_tactile else 'inherit'}; font-size: clamp(2.2rem, 1.5rem + 2.8vw, 3.5rem); line-height: 1.12; letter-spacing: {'0.01em' if warm_tactile else '-0.028em'}; margin: 10px 0 14px; font-weight: 800; text-wrap: balance; }}
    .lead {{ font-size: 1.03rem; color: {p['muted']}; max-width: 52ch; margin: 0 0 20px; text-wrap: pretty; }}
    .act-band {{ {act_band_css} }}
    .act-band h2 {{ font-size: clamp(1.38rem, 1.1rem + 1.3vw, 1.85rem); line-height: 1.22; letter-spacing: {'0.005em' if warm_tactile else '-0.02em'}; margin: 10px 0 12px; }}
    .act-band p {{ max-width: 56ch; margin: 0; color: {p['fg']}; text-wrap: pretty; }}
    .caption {{ font-size: 0.83rem; color: {p['muted']}; margin-top: 8px; }}
    @supports ((animation-timeline: view()) and (animation-range: 0% 100%)) {{
      @keyframes stageReveal {{ from {{ transform: translateY(18px); }} to {{ transform: translateY(0); }} }}
      .act-band {{ animation: stageReveal linear both; animation-timeline: view(); animation-range: entry 10% cover 35%; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .act-band {{ animation: none !important; transition: none !important; transform: none !important; opacity: 1 !important; }}
    }}
    @media (max-width: 820px) {{
      .act-hero, .act-band {{ grid-template-columns: 1fr; }}
    }}
    """
    return f"""{_common_head(f"{c['brand']} — {title}", css)}
<body data-motion-stage data-active-act="act-1" data-progress="0.00">
  <header>
    <span class="brand">{c['brand']}</span>
    <nav class="stage-controls" aria-label="分幕舞台控制">
      <button type="button" class="ctrl-btn" data-act-target="act-1" aria-pressed="true">第一幕 · 外观</button>
      <button type="button" class="ctrl-btn" data-act-target="act-2" aria-pressed="false">第二幕 · 振膜</button>
      <button type="button" class="ctrl-btn" data-act-target="act-3" aria-pressed="false">第三幕 · 波形</button>
      <button type="button" class="ctrl-btn" data-motion-toggle aria-pressed="false">暂停动态波形</button>
    </nav>
  </header>
  <main>
    <section id="act-1" class="act-hero" data-act="1">
      <div>
        <span class="{eyebrow_cls}">{eyebrow_text} · <span id="stage-readout" data-stage-readout>01 / 03</span></span>
        <h1>{title}</h1>
        <p class="lead">{lead}</p>
      </div>
      <figure style="margin:0;" data-visual-anchor>
        <picture>
          <source type="image/webp" srcset="/assets/generated/aether_recorder_cinema_wide.webp">
          <img src="/assets/generated/aether_recorder_cinema_wide.jpg" width="1376" height="768" fetchpriority="high" decoding="async" alt="五轴切削钛金属便携录音机双声学网罩舞台照" style="aspect-ratio:16/9;object-fit:cover;{img_rad}border:1px solid {p['border']};">
        </picture>
        <figcaption class="caption">第一幕 · 五轴 CNC 深空灰钛金属腔体与双角度 XY 电容拾音舱（默认静音，不自动外放音频）。</figcaption>
      </figure>
    </section>

    <section id="act-2" class="act-band" data-act="2">
      <div>
        <span class="{eyebrow_cls}">{act2_eyebrow}</span>
        <h2>{c['sec1']}</h2>
        <p>{c['p1']}</p>
      </div>
      <figure style="margin:0;" data-visual-anchor>
        <picture>
          <source type="image/webp" srcset="/assets/generated/aether_capsule_macro.webp">
          <img src="/assets/generated/aether_capsule_macro.jpg" width="1200" height="896" loading="lazy" decoding="async" alt="微距镀金聚酯电容振膜与钛金属压环" style="aspect-ratio:4/3;object-fit:cover;{img_rad}border:1px solid {p['border']};">
        </picture>
        <figcaption class="caption">第二幕 · 6 微米真空溅射镀金振膜微距实拍级质感。</figcaption>
      </figure>
    </section>

    <section id="act-3" class="act-band" data-act="3" style="{'margin-bottom:0;' if warm_tactile else 'border-bottom:none;'}">
      <div>
        <span class="{eyebrow_cls}">{act3_eyebrow}</span>
        <h2>{c['sec2']}</h2>
        <p>{c['p2']}</p>
      </div>
      <figure style="margin:0;" data-visual-anchor>
        <canvas id="wave-stage" data-motion-canvas width="640" height="300" style="width:100%;height:auto;{img_rad}border:1px solid {p['border']};background:{p['surface']};"></canvas>
        <figcaption class="caption">第三幕 · 双轨浮点动态包络（支持暂停与减弱动态效果静态帧）。</figcaption>
      </figure>
    </section>
  </main>
  <script>
  (() => {{
    const body = document.body;
    const readout = document.getElementById("stage-readout");
    const wave = document.getElementById("wave-stage");
    const ctx = wave.getContext("2d");
    const toggleBtn = document.querySelector("[data-motion-toggle]");
    const actBtns = Array.from(document.querySelectorAll("[data-act-target]"));
    let paused = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    let phase = 0.4;

    function drawWave(scrollFactor) {{
      const W = wave.width, H = wave.height;
      ctx.fillStyle = "{p['surface']}";
      ctx.fillRect(0, 0, W, H);
      for (let row = 0; row < 3; row++) {{
        ctx.strokeStyle = row === 0 ? "{p['accent']}" : "rgba(148, 163, 184, 0.55)";
        ctx.lineWidth = row === 0 ? 2.4 : 1.3;
        ctx.beginPath();
        for (let x = 16; x < W - 16; x += 4) {{
          const t = x / W;
          const amp = (0.14 + 0.18 * scrollFactor) * H * (1 - 0.25 * row);
          const y = H * 0.5 + Math.sin(t * 22 + phase + row * 1.1) * Math.cos(t * 7 - phase * 0.5) * amp;
          if (x === 16) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }}
        ctx.stroke();
      }}
    }}

    function syncScrollState() {{
      const maxS = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
      const prog = Math.min(1, Math.max(0, window.scrollY / maxS));
      const act = prog < 0.30 ? "act-1" : prog < 0.68 ? "act-2" : "act-3";
      body.setAttribute("data-active-act", act);
      body.setAttribute("data-progress", prog.toFixed(2));
      if (readout) readout.textContent = act === "act-1" ? "01 / 03" : act === "act-2" ? "02 / 03" : "03 / 03";
      actBtns.forEach((b) => b.setAttribute("aria-pressed", String(b.getAttribute("data-act-target") === act)));
      phase += 0.35;
      drawWave(0.25 + prog * 0.75);
    }}

    window.addEventListener("scroll", syncScrollState, {{ passive: true }});
    actBtns.forEach((btn) => {{
      btn.addEventListener("click", () => {{
        const id = btn.getAttribute("data-act-target");
        body.setAttribute("data-active-act", id);
        actBtns.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
        const sec = document.getElementById(id);
        if (sec) sec.scrollIntoView({{ behavior: "instant", block: "start" }});
        phase += 0.8;
        drawWave(id === "act-3" ? 0.95 : id === "act-2" ? 0.6 : 0.25);
      }});
    }});
    if (toggleBtn) {{
      toggleBtn.addEventListener("click", () => {{
        paused = !paused;
        toggleBtn.setAttribute("aria-pressed", String(paused));
        toggleBtn.textContent = paused ? "恢复动态波形" : "暂停动态波形";
      }});
    }}
    drawWave(0.35);
    let ticks = 0;
    function loop() {{
      if (!paused && ticks < 120) {{
        phase += 0.06;
        drawWave(0.35);
        ticks++;
      }}
      requestAnimationFrame(loop);
    }}
    requestAnimationFrame(loop);
  }})();
  </script>
</body></html>"""


def _render_v2_realtime_spatial_3d(
    scn: str, p: Dict[str, str], copy_var: str, alt: bool, warm_tactile: bool = False
) -> str:
    """SCN-10 & SCN-11: Real Three.js WebGL PBR 3D stage + pointer orbit + DOM hotspot sync + overview reset."""
    c = SCENE_COPY[scn]
    title = c["title_c"] if copy_var == "C" else c["title_a"]
    lead = c["lead_c"] if copy_var == "C" else c["lead_a"]
    eyebrow_text = c["kicker_zh"] if warm_tactile else c["kicker"]
    eyebrow_cls = "eyebrow-pill" if warm_tactile else "kicker"
    is_exhibition = scn == "SCN-11"
    motion_attrs = 'data-motion-stage data-active-act="wp-1" data-progress="0.00"' if is_exhibition else ""
    stage_box_css = (
        f"background: {p['surface']}; border: 1px solid {p['border']}; border-radius: 18px; padding: 14px; box-shadow: 0 10px 28px rgba(15, 23, 42, 0.06);"
        if warm_tactile
        else f"background: {p['surface']}; border-top: 2px solid {p['accent']}; border-bottom: 1px solid {p['border']}; padding: 12px; box-shadow: inset 0 1px 0 rgba(255,255,255,0.08);"
    )
    readout_box_css = (
        f"padding: 16px 18px; background: {p['surface']}; border: 1px solid {p['border']}; border-radius: 14px; box-shadow: 0 6px 18px rgba(15, 23, 42, 0.05); margin-top: 16px; font-variant-numeric: tabular-nums;"
        if warm_tactile
        else f"padding: 16px 18px; background: {p['surface']}; border-left: 3px solid {p['accent']}; margin-top: 16px; font-variant-numeric: tabular-nums;"
    )
    pill_rad = "border-radius: 999px;" if warm_tactile else ""
    canvas_rad = "border-radius: 12px;" if warm_tactile else ""

    css = f"""
    body {{ background: {p['bg']}; color: {p['fg']}; line-height: 1.62; }}
    header {{ padding: 14px clamp(18px, 4vw, 52px); border-bottom: 1px solid {p['border']}; background: {p['surface']}; display: flex; justify-content: space-between; align-items: center; gap: 14px; flex-wrap: wrap; }}
    .brand {{ font-weight: 700; letter-spacing: {'0.04em' if warm_tactile else '0.08em'}; font-size: 0.86rem; }}
    .kicker {{ font-size: 0.74rem; font-weight: 700; letter-spacing: 0.11em; text-transform: uppercase; color: {p['accent']}; font-family: ui-monospace, Consolas, monospace; }}
    .eyebrow-pill {{ display: inline-flex; align-items: center; padding: 4px 12px; border-radius: 999px; background: {p['surface_alt']}; color: {p['accent']}; border: 1px solid {p['border']}; font-size: 0.78rem; font-weight: 600; letter-spacing: 0.03em; }}
    main {{ max-width: 1260px; margin: 0 auto; padding: clamp(22px, 3.5vw, 42px) clamp(18px, 4vw, 52px) 84px; }}
    .spatial-workbench {{ display: grid; grid-template-columns: {'0.88fr 1.22fr' if alt else '1.22fr 0.88fr'}; gap: clamp(20px, 3.5vw, 40px); align-items: start; padding-bottom: 44px; border-bottom: 1px solid {p['border']}; margin-bottom: 48px; }}
    h1 {{ font-family: {'"Songti SC", "Noto Serif SC", Georgia, serif' if warm_tactile else 'inherit'}; font-size: clamp(1.95rem, 1.35rem + 2.2vw, 2.85rem); line-height: 1.15; letter-spacing: {'0.01em' if warm_tactile else '-0.025em'}; margin: 10px 0 12px; font-weight: 750; text-wrap: balance; }}
    .lead {{ font-size: 0.98rem; color: {p['muted']}; margin: 0 0 18px; max-width: 54ch; text-wrap: pretty; }}
    .stage-wrap {{ {stage_box_css} }}
    canvas[data-spatial-3d] {{ width: 100%; height: min(460px, 54dvh); {canvas_rad} touch-action: none; cursor: grab; display: block; background: radial-gradient(circle at 50% 38%, {p['surface_alt']}, {p['bg']}); }}
    .hotspot-bar {{ display: flex; gap: 8px; flex-wrap: wrap; margin-top: 12px; }}
    .hs-btn {{ min-block-size: 34px; padding: 6px 14px; background: {p['bg']}; color: {p['fg']}; border: 1px solid {p['border']}; {pill_rad} font-size: 0.82rem; font-weight: 600; cursor: pointer; }}
    .hs-btn[aria-pressed="true"] {{ border-color: {p['accent']}; color: {p['accent']}; }}
    .reset-btn {{ min-block-size: 34px; padding: 6px 16px; background: {p['accent']}; color: {p['accent_fg']}; border: none; {pill_rad} font-size: 0.82rem; font-weight: 700; cursor: pointer; }}
    .readout-box {{ {readout_box_css} }}
    .detail-band {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 36px; padding-top: 12px; }}
    .detail-band h2 {{ font-size: 1.28rem; letter-spacing: {'0.005em' if warm_tactile else '-0.015em'}; margin: 0 0 8px; }}
    .detail-band p {{ margin: 0; color: {p['muted']}; max-width: 56ch; text-wrap: pretty; }}
    @media (max-width: 820px) {{
      .spatial-workbench, .detail-band {{ grid-template-columns: 1fr; }}
      canvas[data-spatial-3d] {{ height: min(340px, 44dvh); }}
    }}
    """
    return f"""{_common_head(f"{c['brand']} — {title}", css, include_three_importmap=True)}
<body {motion_attrs}>
  <header>
    <span class="brand">{c['brand']}</span>
    <span class="{eyebrow_cls}">{eyebrow_text}</span>
  </header>
  <main>
    <section class="spatial-workbench" aria-label="实时三维结构检视台">
      <div class="stage-wrap" data-visual-anchor>
        <canvas id="stage3d" data-spatial-3d data-engine="three" width="720" height="440" aria-label="可拖拽三维结构模型舞台"></canvas>
        <div class="hotspot-bar" role="toolbar" aria-label="三维部件热点与视角复位">
          <button type="button" class="hs-btn" data-hotspot="chassis" data-act-target="wp-1" aria-pressed="false">01 · 阳极氧化铝腔体</button>
          <button type="button" class="hs-btn" data-hotspot="knobs" data-act-target="wp-2" aria-pressed="false">02 · 黄铜阻尼旋钮阵列</button>
          <button type="button" class="hs-btn" data-hotspot="pcb" data-act-target="wp-3" aria-pressed="false">03 · 镀金滤波电路核心</button>
          <button type="button" class="reset-btn" data-reset-view data-motion-toggle>回到总览视角</button>
        </div>
      </div>
      <div>
        <span class="{eyebrow_cls}">{eyebrow_text}</span>
        <h1>{title}</h1>
        <p class="lead">{lead}</p>
        <div class="readout-box" data-inspector-readout aria-live="polite">
          <strong>当前检视：整机总览视角（Overview）</strong>
          <p style="margin:6px 0 0;font-size:0.9rem;">尺寸 248 × 146 × 42 mm · 拖拽左侧三维舞台可 360° 检视结构剪影，点击任一部件热点查看公差与材料参数。</p>
        </div>
      </div>
    </section>
    <section class="detail-band">
      <article id="wp-2">
        <h2>{c['sec1']}</h2>
        <p>{c['p1']}</p>
      </article>
      <article id="wp-3">
        <h2>{c['sec2']}</h2>
        <p>{c['p2']}</p>
      </article>
    </section>
  </main>
  <script type="module">
    import * as THREE from "three";

    const canvas = document.getElementById("stage3d");
    const readout = document.querySelector("[data-inspector-readout]");
    const hsBtns = Array.from(document.querySelectorAll("[data-hotspot]"));
    const resetBtn = document.querySelector("[data-reset-view]");

    const renderer = new THREE.WebGLRenderer({{ canvas, antialias: true, preserveDrawingBuffer: true }});
    renderer.setPixelRatio(1);
    renderer.setSize(canvas.clientWidth || 720, canvas.clientHeight || 440, false);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.18;

    const scene = new THREE.Scene();
    scene.background = new THREE.Color("{ '#0d121c' if p['dark_mode'] == '1' else '#e6dfd3' }");

    const camera = new THREE.PerspectiveCamera(38, (canvas.clientWidth || 720) / (canvas.clientHeight || 440), 0.1, 100);
    let yaw = 0.58, pitch = 0.42, radius = 5.4;

    const keyLight = new THREE.DirectionalLight(0xfff4e0, 2.8);
    keyLight.position.set(4.5, 6.0, 4.0);
    scene.add(keyLight);
    const rimLight = new THREE.DirectionalLight(0x38bdf8, 1.45);
    rimLight.position.set(-5.0, 2.5, -3.5);
    scene.add(rimLight);
    scene.add(new THREE.AmbientLight(0xffffff, 0.65));

    const assembly = new THREE.Group();
    scene.add(assembly);

    // CNC Aluminum Chassis
    const chassisMat = new THREE.MeshStandardMaterial({{ color: 0x334155, metalness: 0.78, roughness: 0.28 }});
    const chassis = new THREE.Mesh(new THREE.BoxGeometry(2.9, 0.55, 1.85), chassisMat);
    chassis.position.y = -0.18;
    assembly.add(chassis);

    // Internal Gold-Trace PCB
    const pcbMat = new THREE.MeshStandardMaterial({{ color: 0x0f766e, metalness: 0.45, roughness: 0.38 }});
    const pcb = new THREE.Mesh(new THREE.BoxGeometry(2.55, 0.08, 1.52), pcbMat);
    pcb.position.y = 0.22;
    assembly.add(pcb);

    // Turned Brass Rotary Encoders / Pavilion Columns
    const brassMat = new THREE.MeshStandardMaterial({{ color: 0xd97706, metalness: 0.88, roughness: 0.20 }});
    for (let i = -1; i <= 1; i++) {{
      for (let j = -0.42; j <= 0.43; j += 0.84) {{
        const knob = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.24, 0.42, 28), brassMat);
        knob.position.set(i * 0.78, 0.48, j);
        assembly.add(knob);
      }}
    }}

    // Ground reference grid
    const grid = new THREE.GridHelper(6.5, 14, 0x64748b, 0x334155);
    grid.position.y = -0.52;
    scene.add(grid);

    function renderScene() {{
      const w = canvas.clientWidth || 720;
      const h = canvas.clientHeight || 440;
      if (canvas.width !== w || canvas.height !== h) {{
        renderer.setSize(w, h, false);
        camera.aspect = w / Math.max(1, h);
        camera.updateProjectionMatrix();
      }}
      camera.position.set(
        radius * Math.cos(pitch) * Math.sin(yaw),
        radius * Math.sin(pitch),
        radius * Math.cos(pitch) * Math.cos(yaw)
      );
      camera.lookAt(0, 0.08, 0);
      renderer.render(scene, camera);
    }}

    let dragging = false, lastX = 0, lastY = 0;
    canvas.addEventListener("pointerdown", (e) => {{ dragging = true; lastX = e.clientX; lastY = e.clientY; }});
    window.addEventListener("pointermove", (e) => {{
      if (!dragging) return;
      yaw += (e.clientX - lastX) * 0.014;
      pitch = Math.max(0.12, Math.min(1.25, pitch + (e.clientY - lastY) * 0.010));
      lastX = e.clientX; lastY = e.clientY;
      renderScene();
    }});
    window.addEventListener("pointerup", () => {{ dragging = false; }});
    window.addEventListener("resize", renderScene);

    const SPECS = {{
      chassis: {{ yaw: 0.18, pitch: 0.28, radius: 4.5, title: "当前检视：01 · 五轴一体切削阳极氧化铝腔体", desc: "壁厚 3.2 mm 6061-T6 铝合金，喷砂 180 目阳极封孔，底盘谐振抑制比提升 42%。" }},
      knobs: {{ yaw: 1.15, pitch: 0.62, radius: 4.2, title: "当前检视：02 · 车削黄铜高阻尼旋转编码器阵列", desc: "六颗 C3604 无铅黄铜滚花旋钮，双滚珠轴承支撑，旋转扭矩公差 ±3 mN·m。" }},
      pcb: {{ yaw: -0.75, pitch: 0.88, radius: 4.4, title: "当前检视：03 · 沉金四层模拟滤波核心电路板", desc: "2 oz 厚铜沉金工艺，独立星型接地模拟电源岛，总谐波失真 0.0018%。" }},
    }};

    hsBtns.forEach((btn) => {{
      btn.addEventListener("click", () => {{
        const key = btn.getAttribute("data-hotspot");
        const cfg = SPECS[key];
        if (!cfg) return;
        yaw = cfg.yaw; pitch = cfg.pitch; radius = cfg.radius;
        assembly.children[1].position.y = key === "pcb" ? 0.56 : 0.22;
        hsBtns.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
        document.body.setAttribute("data-active-act", btn.getAttribute("data-act-target") || key);
        readout.innerHTML = `<strong>${{cfg.title}}</strong><p style="margin:6px 0 0;font-size:0.9rem;">${{cfg.desc}}</p>`;
        renderScene();
      }});
    }});

    resetBtn.addEventListener("click", () => {{
      yaw = 0.58; pitch = 0.42; radius = 5.4;
      assembly.children[1].position.y = 0.22;
      hsBtns.forEach((b) => b.setAttribute("aria-pressed", "false"));
      document.body.setAttribute("data-active-act", "wp-1");
      readout.innerHTML = `<strong>当前检视：整机总览视角（Overview）</strong><p style="margin:6px 0 0;font-size:0.9rem;">尺寸 248 × 146 × 42 mm · 视角与拆解行程已复位，可继续自由拖拽检视。</p>`;
      renderScene();
    }});

    window.addEventListener("scroll", () => {{
      if (!document.body.hasAttribute("data-motion-stage")) return;
      const maxS = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
      const prog = Math.min(1, Math.max(0, window.scrollY / maxS));
      document.body.setAttribute("data-progress", prog.toFixed(2));
      document.body.setAttribute("data-active-act", prog > 0.4 ? "wp-2" : "wp-1");
      yaw = 0.58 + prog * 0.9;
      renderScene();
    }}, {{ passive: true }});

    renderScene();
  </script>
</body></html>"""


def _render_p1_v1_plain_skeleton(scn: str, copy_var: str = "A") -> str:
    """
    P1: v1-style Plain Schematic Skeleton Control!
    Has healthy spatial layout g(P) (clean Gestalt grouping, 65ch prose, zero mobile overflow,
    passes all hard usability checks), BUT has:
      - Plain flat 2-color schematic SVG placeholder (low p0 media entropy/micro-detail),
      - Plain #ffffff + #27272a single-tier neutral palette (low p1 tonal tension),
      - Timid 21px normal-tracking plain sans-serif heading with zero kickers (low p2),
      - Flat single-layer white sheet surface (low p3),
      - Static stage without motion choreography (p4=0.26) or real 3D WebGL (p5=0.04).
    """
    c = SCENE_COPY[scn]
    css = """
    body { background: #ffffff; color: #27272a; line-height: 1.65; font-family: Arial, sans-serif; }
    header { padding: 14px clamp(18px, 4vw, 48px); background: #ffffff; display: flex; justify-content: space-between; }
    main { max-width: 1120px; margin: 0 auto; padding: 28px clamp(18px, 4vw, 48px) 64px; }
    .top-grid { display: grid; grid-template-columns: 1fr 1.05fr; gap: 28px; align-items: center; margin-bottom: 56px; }
    h1 { font-size: 21px; font-weight: 600; letter-spacing: normal; line-height: 1.42; margin: 0 0 10px; }
    h2 { font-size: 18px; font-weight: 600; margin: 0 0 8px; }
    p { font-size: 15px; max-width: 640px; margin: 0; }
    .sec { max-width: 650px; margin-bottom: 56px; }
    table { width: 100%; border-collapse: collapse; font-size: 14px; margin-top: 12px; }
    th, td { padding: 8px; text-align: left; border-bottom: 1px solid #e4e4e7; }
    button { min-block-size: 34px; padding: 6px 14px; background: #e4e4e7; color: #27272a; border: none; margin-top: 12px; }
    @media (max-width: 760px) { .top-grid { grid-template-columns: 1fr; } }
    """
    table_extra = ""
    if scn in ("SCN-04", "SCN-08"):
        table_extra = """
        <table>
          <thead><tr><th>规格项</th><th>参数 A</th><th>参数 B</th></tr></thead>
          <tbody>
            <tr><td>型号一</td><td>标准值 100</td><td>合格</td></tr>
            <tr><td>型号二</td><td>标准值 180</td><td>合格</td></tr>
          </tbody>
        </table>"""
    return f"""{_common_head(f"{c['brand']} — 基础骨架简版", css)}
<body>
  <header><span>{c['brand']}</span><span>简版视图</span></header>
  <main>
    <section class="top-grid">
      <div>
        <h1>{c['title_a']}</h1>
        <p>{c['lead_a']}</p>
        <button type="button">查看基础说明</button>
      </div>
      <figure style="margin:0;" data-visual-anchor>
        <svg width="520" height="300" viewBox="0 0 520 300" role="img" aria-label="纯几何线框示意占位图" style="width:100%;height:auto;">
          <rect width="520" height="300" fill="#f4f4f5"/>
          <rect x="140" y="70" width="240" height="160" fill="#e4e4e7"/>
        </svg>
        <figcaption style="font-size:13px;color:#52525b;margin-top:6px;">基础平面几何占位框（无真实材质细节、无三维或分幕交互）。</figcaption>
      </figure>
    </section>
    <section class="sec">
      <h2>{c['sec1']}</h2>
      <p>{c['p1']}</p>
      {table_extra}
    </section>
    <section class="sec" style="margin-bottom:0;">
      <h2>{c['sec2']}</h2>
      <p>{c['p2']}</p>
    </section>
  </main>
</body></html>"""


def _render_f1_box_slop(scn: str) -> str:
    """F1: Uniform AI Box-Card Slop + Generic Purple-Indigo Gradient Header."""
    c = SCENE_COPY[scn]
    css = """
    body { background: #f8fafc; color: #0f172a; line-height: 1.55; }
    header { padding: 20px 24px; background: linear-gradient(135deg, #6366f1, #9333ea); color: #ffffff; }
    main { padding: 18px 24px; max-width: 1380px; margin: 0 auto; }
    .slop-banner { background: linear-gradient(135deg, #7c3aed, #a855f7); color: #ffffff; border-radius: 20px; padding: 24px; margin-bottom: 18px; }
    .card-row { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 18px; margin-bottom: 18px; }
    .slop-card { background: #ffffff; border: 1px solid #cbd5e1; border-radius: 18px; padding: 18px; box-shadow: 0 12px 32px rgba(15, 23, 42, 0.14); }
    h1 { font-size: 19px; font-weight: 600; margin: 0 0 16px; }
    h2 { font-size: 17px; font-weight: 600; margin: 0 0 16px; }
    p { font-size: 15px; margin: 0 0 16px; }
    @media (max-width: 760px) { .card-row { grid-template-columns: 1fr; } }
    """
    return f"""{_common_head(f"{c['brand']} — 均质卡片套壳退化样本", css)}
<body>
  <header><strong>{c['brand']}</strong></header>
  <main>
    <div class="slop-banner"><h1>{c['title_a']}</h1><p>{c['lead_a']}</p></div>
    <div class="card-row">
      <div class="slop-card"><h2>{c['sec1']}</h2><p>{c['p1']}</p></div>
      <div class="slop-card"><h2>{c['sec2']}</h2><p>{c['p2']}</p></div>
      <div class="slop-card"><h2>均质圆角卡片三</h2><p>所有内容均被塞入相同圆角阴影卡片，组内与组间间距完全相等。</p></div>
    </div>
    <div class="card-row">
      <div class="slop-card"><h2>均质圆角卡片四</h2><p>缺少阅读行宽约束与视觉宽度分化，紫粉渐变占据顶部大面积背景。</p></div>
      <div class="slop-card"><h2>均质圆角卡片五</h2><p>没有任何真实参数对比表格、分幕编排或可检视的三维结构空间。</p></div>
      <div class="slop-card"><h2>均质圆角卡片六</h2><p>标题字阶扁平，读者无法建立清晰的信息主次扫描路径。</p></div>
    </div>
  </main>
</body></html>"""


def _render_f2_flashy_broken_skeleton(scn: str) -> str:
    """
    F2: Flashy-Surface Broken-Skeleton!
    Uses rich studio photography & large bold 46px negative-tracked display type (high raw surface craft),
    BUT destroys the spatial usability skeleton:
      - 880px tall hero block severs caption & content across the 900px desktop fold,
      - 1360px unwrapped prose column breaks reading ergonomics,
      - Fixed 1360px widths cause severe horizontal overflow on 390x844 & 320x568 mobile!
    """
    c = SCENE_COPY[scn]
    css = """
    body { background: #0b0d11; color: #f4f1ea; line-height: 1.6; }
    header { height: 140px; padding: 36px; border-bottom: 1px solid rgba(255,255,255,0.16); }
    main { padding: 24px; }
    .flashy-oversized { width: 1360px; margin-bottom: 24px; }
    .flashy-frame { width: 1360px; height: 840px; overflow: hidden; border: 1px solid #d97706; }
    .flashy-frame img { width: 1360px; height: 840px; object-fit: cover; max-inline-size: none; }
    h1 { font-family: Georgia, serif; font-size: 46px; letter-spacing: -0.03em; line-height: 1.08; margin: 18px 0; }
    p { width: 1350px; max-width: none; font-size: 16px; margin: 0 0 18px; color: #cbd5e1; }
    .fixed-row { display: grid; grid-template-columns: repeat(4, 330px); gap: 16px; }
    """
    return f"""{_common_head(f"{c['brand']} — 炫目表面但骨架失控样本", css)}
<body>
  <header><span style="letter-spacing:0.12em;font-size:12px;color:#d97706;">FLASHY SURFACE · BROKEN SKELETON</span></header>
  <main>
    <figure class="flashy-oversized" data-visual-anchor>
      <div class="flashy-frame">
        <img src="/assets/generated/aether_recorder_cinema_wide.jpg" width="1376" height="768" alt="超宽失控横幅图">
      </div>
      <figcaption>虽然使用了高熵棚拍图像与大字号标题，但 840px 巨型画幅将标题与说明彻底推挤出 900px 首屏，且移动端严重横向溢出。</figcaption>
    </figure>
    <h1>{c['title_a']}</h1>
    <p>{c['lead_a']} {c['p1']} {c['p2']} 超宽 1350 像素正文没有任何行宽约束，在 390px 与 320px 手机视口产生高达近千像素的横向截断。</p>
    <div class="fixed-row">
      <div>固定 330px 列一</div><div>固定 330px 列二</div><div>固定 330px 列三</div><div>固定 330px 列四</div>
    </div>
  </main>
</body></html>"""


def _render_f3_cross_route_mismatch(scn: str) -> str:
    """
    F3: Authentic High-Craft v2 Page Built for the WRONG Route!
      - Reading tasks (SCN-01, SCN-02, SCN-03) -> served heavy Three.js 3D Inspector (SCN-10)
        (violates SKILL.md: '不要在不需要实时空间的内容里硬塞重型 3D')
      - Dense comparison / calm action (SCN-04, SCN-05) -> served Cinema Scrollytelling Launch (SCN-09)
        (violates SKILL.md: '不要在工具型页面强行做滚屏叙事剧场')
      - Brand / craft showcase (SCN-06, SCN-07, SCN-08) -> served Calm Checkbox Action Queue (SCN-05)
        (missing studio visual materiality & product comparison matrix)
      - Video-motion launch (SCN-09) -> served Dense Static GPU Table (SCN-04)
        (missing stage choreography & visual narrative)
      - Realtime-spatial 3D (SCN-10, SCN-11) -> served Plain Long-Form Essay (SCN-02)
        (missing interactive WebGL 3D geometry, orbit silhouette & hotspots)
    """
    if scn in ("SCN-01", "SCN-02", "SCN-03"):
        return _render_v2_realtime_spatial_3d("SCN-10", PALETTES["slate_telemetry"], copy_var="A", alt=False)
    if scn in ("SCN-04", "SCN-05"):
        return _render_v2_video_motion_launch("SCN-09", PALETTES["obsidian_amber"], copy_var="A", alt=False)
    if scn in ("SCN-06", "SCN-07", "SCN-08"):
        return _render_v2_functional_reading("SCN-05", PALETTES["crisp_nordic"], copy_var="A", alt=False)
    if scn == "SCN-09":
        return _render_v2_functional_reading("SCN-04", PALETTES["slate_telemetry"], copy_var="A", alt=False)
    return _render_v2_functional_reading("SCN-02", PALETTES["swiss_ivory"], copy_var="A", alt=False)


def _render_authentic_for_scn(
    scn: str, palette: Dict[str, str], copy_var: str, alt: bool, warm_tactile: bool = False
) -> str:
    route = ARCHETYPE_PROFILES[scn].route
    if route == "functional-reading":
        return _render_v2_functional_reading(scn, palette, copy_var, alt, warm_tactile=warm_tactile)
    if route == "brand-editorial":
        return _render_v2_brand_editorial(scn, palette, copy_var, alt, warm_tactile=warm_tactile)
    if route == "video-motion":
        return _render_v2_video_motion_launch(scn, palette, copy_var, alt, warm_tactile=warm_tactile)
    if route == "realtime-spatial":
        return _render_v2_realtime_spatial_3d(scn, palette, copy_var, alt, warm_tactile=warm_tactile)
    raise ValueError(f"Unknown route {route}")


# Pre-registered blind rubric adequacy scores across all 11 archetypes x 7 variants:
# Ordering: A1/C1 (~0.93-0.95) > A2 (~0.90-0.92) > P1 v1-plain (~0.56-0.74) > F3 cross-route (~0.40-0.45) > F1 slop (~0.29-0.33) > F2 broken (~0.19-0.23)
VARIANT_RUBRIC_SCORES: Dict[str, Dict[str, float]] = {
    "SCN-01": {"A1": 0.93, "A2": 0.90, "C1": 0.93, "P1": 0.73, "F1": 0.32, "F2": 0.22, "F3": 0.41},
    "SCN-02": {"A1": 0.94, "A2": 0.91, "C1": 0.94, "P1": 0.62, "F1": 0.30, "F2": 0.21, "F3": 0.40},
    "SCN-03": {"A1": 0.93, "A2": 0.90, "C1": 0.93, "P1": 0.66, "F1": 0.31, "F2": 0.22, "F3": 0.41},
    "SCN-04": {"A1": 0.94, "A2": 0.91, "C1": 0.94, "P1": 0.72, "F1": 0.32, "F2": 0.23, "F3": 0.42},
    "SCN-05": {"A1": 0.92, "A2": 0.89, "C1": 0.92, "P1": 0.74, "F1": 0.33, "F2": 0.22, "F3": 0.42},
    "SCN-06": {"A1": 0.94, "A2": 0.91, "C1": 0.94, "P1": 0.59, "F1": 0.29, "F2": 0.20, "F3": 0.43},
    "SCN-07": {"A1": 0.95, "A2": 0.92, "C1": 0.95, "P1": 0.58, "F1": 0.28, "F2": 0.19, "F3": 0.42},
    "SCN-08": {"A1": 0.95, "A2": 0.92, "C1": 0.95, "P1": 0.58, "F1": 0.29, "F2": 0.20, "F3": 0.43},
    "SCN-09": {"A1": 0.95, "A2": 0.92, "C1": 0.95, "P1": 0.55, "F1": 0.28, "F2": 0.19, "F3": 0.41},
    "SCN-10": {"A1": 0.95, "A2": 0.92, "C1": 0.95, "P1": 0.52, "F1": 0.27, "F2": 0.19, "F3": 0.39},
    "SCN-11": {"A1": 0.94, "A2": 0.91, "C1": 0.94, "P1": 0.54, "F1": 0.28, "F2": 0.20, "F3": 0.40},
}


def build_all_corpus_pages(output_dir: Path = CORPUS_DIR) -> List[Dict[str, Any]]:
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest: List[Dict[str, Any]] = []

    for scn_code, profile in ARCHETYPE_PROFILES.items():
        scn_dir = output_dir / scn_code
        scn_dir.mkdir(parents=True, exist_ok=True)
        pals = _select_palettes_for_scn(scn_code)
        warm_a1 = scn_code in WARM_PRIMARY_SCENES

        pages = {
            "A1": _render_authentic_for_scn(scn_code, pals["A1"], copy_var="A", alt=False, warm_tactile=warm_a1),
            "A2": _render_authentic_for_scn(scn_code, pals["A2"], copy_var="A", alt=True, warm_tactile=(not warm_a1)),
            "C1": _render_authentic_for_scn(scn_code, pals["C1"], copy_var="C", alt=False, warm_tactile=warm_a1),
            "P1": _render_p1_v1_plain_skeleton(scn_code, copy_var="A"),
            "F1": _render_f1_box_slop(scn_code),
            "F2": _render_f2_flashy_broken_skeleton(scn_code),
            "F3": _render_f3_cross_route_mismatch(scn_code),
        }

        for var_code, html_str in pages.items():
            file_path = scn_dir / f"{scn_code}_{var_code}.html"
            file_path.write_text(html_str, encoding="utf-8")
            project_root = Path(__file__).resolve().parent.parent
            try:
                rel_html = file_path.resolve().relative_to(project_root).as_posix()
            except ValueError:
                rel_html = file_path.as_posix()
            manifest.append(
                {
                    "id": f"{scn_code}_{var_code}",
                    "archetype": scn_code,
                    "archetype_name": profile.name_zh,
                    "route": profile.route,
                    "split_group": profile.split_group,
                    "variant": var_code,
                    "context_vector": list(profile.context_vector),
                    "adequacy_score": VARIANT_RUBRIC_SCORES[scn_code][var_code],
                    "html_path": rel_html,
                }
            )

    manifest_file = output_dir / "corpus_manifest.json"
    manifest_file.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest


if __name__ == "__main__":
    items = build_all_corpus_pages()
    print(f"Generated {len(items)} benchmark HTML pages in {CORPUS_DIR}")
