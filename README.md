# Spatial-Kernaut v2

> **Task-Conditioned 24-D Spatial & Surface-Craft Kernel Autoresearch and Zero-LLM Vibe-Coding Critic.**  
> **面向非设计师 Vibe Coding 的 24 维耦合视觉核自动发现与全四路线零 LLM 审稿引擎。**

[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)

Spatial-Kernaut v2 is a standalone research prototype built as a companion to [`adaptive-frontend-design`](https://github.com/zthagyamin/adaptive-frontend-design), adapting **KERNAUT** (*Kernel Autoresearch for Open-Ended Model Discovery*, `arXiv:2610.10394v1`, Suwandi, Yin & Murphy, 2026) under a **Split-and-Freeze** paradigm: discover a certified PSD-by-construction Gaussian Process kernel offline across 77 controlled web pages (11 archetypes × 7 variants), then deploy it at runtime with **zero LLM calls (~1.6 s per page in headless Chrome/Edge)** to score layout geometry, surface craft, motion choreography, and WebGL2 3D coherence—returning DOM-selector-level revision prescriptions.

<p align="center">
  <img src="benchmark/results/benchmark_comparison.png" alt="77-Page Sealed Benchmark Comparison" width="49%" />
  <img src="vibe_coding_eval/results/vibe_eval_summary.png" alt="5-Case End-to-End Vibe Coding Evaluation" width="49%" />
</p>

---

## 核心初衷（North Star）

在 `v1`（16-D 纯几何空间骨架）验证「版面骨架与反卡片套壳」的基础上，**`Spatial-Kernaut v2` 采用单核耦合 24-D 层级核架构**，同步升级了**视觉媒材与表面质感**、**流体展示字阶与高对比度配色张力**以及**全四条设计路线（`functional-reading` / `brand-editorial` / `video-motion` / `realtime-spatial`）共 11 类场景原型**的完整覆盖。

让调用前端设计 Skill 的编码 Agent 在面对**不懂设计的普通用户给出的一句话自然语言需求**时：
1. 告别「紫色渐变大横幅 + 三列等宽圆角白卡片 + 平庸灰白线框」的同质化 AI 套壳；
2. 根据任务意图自适应路由至对应路线（长文/数据工作台、器物画册、分幕滚动发布或实时 WebGL2 3D 拆解空间），并在本地无头浏览器真实渲染后，**零大模型调用（Zero-LLM）、约 1.5–1.8 秒内**对网页的**空间秩序、媒材质感、字阶配色张力、分幕动效与 3D 交互一致性**给出任务条件化的后验适配度（$\mu \pm \sigma$）与精确到 DOM 选择器的修订处方。

---

## 目录结构

```text
.
├── assets/
│   ├── asset-manifest.json     # 定制实拍级摄影/档案插图资产元数据与许可清单 (.webp + .jpg 双格式)
│   └── generated/              # 黄铜胡桃木手冲滤杯、瑞士网格活字档案、钛金属录音机宽银幕与麦头微距资产
├── extractor/                  # Layer 1: 真实浏览器多视口 (1440x900 / 390x844 / 320x568) 24-D 耦合感知提取器
│   ├── schema.py               # 24 维输入 z = [g(P)_12, p(P)_6, c(T)_6] 与全四路线 11 类场景原型 (SCN-01..SCN-11)
│   ├── dom_spatial_extractor.mjs # Playwright + CDP 原生截图 + WebP 同步解码等待 + WebGL2/滚动状态探测
│   └── runner.py               # Python 批量提取桥接与截图颜色/边缘基线特征计算
├── kernaut/                    # Layer 2: 受构造正定契约保护的 KERNAUT 24-D 核自动发现引擎
│   ├── contracts.py            # 4 类 PSD 契约 + Static AST + Tier 0–2 形式化验证阶梯
│   ├── archive.py              # 尺度不变居中 CKA 行为指纹与 MAP-Elites 质量多样性档案库
│   ├── gp_eval.py              # Cholesky 精确 GP 回归、解析高斯 CRPS、Halton 低差异超参调优
│   ├── candidates.py           # 6 个基线核 (含 v1 纯空间消融与无任务 18-D 消融) + 11 个 24-D 候选核 + 5 个金丝雀
│   └── campaign.py             # Meta-Train (SCN-02/03/04/06/11) / Meta-Val (SCN-05/07) 搜索与最优核冻结导出
├── critic/                     # Layer 3: 冻结核零 LLM 运行时空间与质感审稿 CLI
│   ├── frozen_spatial_kernel.json # 仅由 train_val 选出并冻结的最优核 κ*_v2 与 49 页支撑范例集
│   ├── intent_router.py        # 单句自然语言需求 -> 全四路线路由与 6 维任务需求向量 c(T)
│   └── diagnose_page.py        # GP 后验打分 + 18 维单轴反事实扫描归因 + 骨架/质感双阶门禁处方生成
├── benchmark/                  # 验收 ①：77 页 (11 原型 × 7 变体) 受控基准评测（含 4 个密封未见原型 28 页）
├── vibe_coding_eval/           # 验收 ②：横跨全部 4 条路线的 5 个单句需求端到端闭环与真实交互/滚屏/3D 验收
├── scripts/
│   └── serve_preview.mjs       # 零依赖本地静态预览服务 (正确挂载 /assets 与 /node_modules/three ES Module)
├── archive_v1/                 # 保留供集成测试对比的 v1 朴素骨架对照基准页 (case1_coffee_craft/v1_revised.html)
├── tests/                      # 24-D 契约金丝雀单元测试与全四路线路由/审稿集成测试
└── docs/
    └── methodology-and-boundaries.md # 论文机制映射、软最小瓶颈核胜出机理与诚实适用边界
```

---

## 24 维耦合感知与任务语境输入 $z = [g(P)_{12}, p(P)_6, c(T)_6] \in [0, 1]^{24}$

### 1. 空间构图与多视口骨架坐标 $g(P) \in [0, 1]^{12}$
| 维度 | 坐标名 | 物理与视觉感知含义 |
| :--- | :--- | :--- |
| `g0` | `intra_inter_gap_ratio` | 组内间距与组间间距比值；越低（`0.14–0.36`）格式塔分组越清晰，`>0.50` 为等距堆砌 |
| `g1` | `box_card_enclosure_rate` | 非表格/非表单内容单元被四周边框或圆角卡片套壳的比例（直接捕捉 AI Box-Card Slop） |
| `g2` | `first_fold_unit_integrity` | `1440x900` 首屏核心任务单元到达度与未腰斩完整度 |
| `g3` | `figure_ground_openness` | 关键活跃区内的有效图底留白开放比 |
| `g4` | `prose_measure_ratio` | 连续正文行宽占桌面视口比例（`~0.40–0.55` 对应 `580–790px` 舒适阅读带） |
| `g5` | `multi_width_differentiation` | 正文栏、宽幅图表/表格舞台与辅助轨之间的多角色宽度分层（`FND-04`） |
| `g6` | `typographic_hierarchy_span` | 主标题、章节标题与正文的字号对数跨度及字重层级（`FND-09`） |
| `g7` | `section_rhythm_diversity` | 连续章节高度与密度的节奏变化度（`0` 为同构克隆行堆砌，`FND-06`） |
| `g8` | `axis_alignment_coherence` | 区块起点/中轴落在共享纵向结构对齐轨上的集中度（`FND-03/05`） |
| `g9` | `media_caption_coupling` | 器物图/示意图/3D 舞台/表格与其图注或控制条的空间紧耦合与同屏共现度 |
| `g10` | `parallel_comparison_density` | 主工作区内对齐属性列与可横向扫视对比单元的结构密度（`SCN-04/08`） |
| `g11` | `mobile_reflow_integrity` | `390x844` 与 `320x568` 双窄屏零横向溢出、可读字号与容器重排完整度（`FND-12/13`） |

### 2. 媒材质感、字阶张力与时空交互坐标 $p(P) \in [0, 1]^6$
| 维度 | 坐标名 | 物理与视觉感知含义 |
| :--- | :--- | :--- |
| `p0` | `media_surface_richness` | 主视觉锚点真实渲染像素的亮度信息熵、局部微纹理梯度密度与明暗动态范围（区分定制摄影/PBR 3D/高精 Canvas 与空白占位框） |
| `p1` | `tonal_chromatic_tension` | 多层级墨色/纸面对比度与 `60-30-10` 焦点色张力（严厉惩罚蓝紫渐变 AI 套壳色） |
| `p2` | `display_typographic_confidence` | 流体 `clamp()` 展示标题字阶、标题负字距（`<= -0.015em`）、大写宽字距眉题（`>= 0.08em`）、衬线/无衬线/等宽声部分工与 `tabular-nums` |
| `p3` | `surface_depth_craft` | 无卡片套壳的 `1px` 单侧方向性细线（hairlines）、多级明度台面层次与柔和环境高光 |
| `p4` | `motion_choreography_integrity` | 多幕滚屏/舞台推进、播放/试听控制与 `prefers-reduced-motion: reduce` 完整可读性对等 |
| `p5` | `spatial_3d_coherence` | WebGL2 3D 舞台拖拽视差轮廓响应、语义化 DOM 热点读数联动、一键回到总览及手机端防滚屏锁死构图 |

### 3. 全四路线任务需求向量 $c(T) \in [0, 1]^6$
- `c0` (`ctx_continuous_reading`)：连续深度阅读与档案考据（`SCN-01`, `SCN-02`, `SCN-03`）
- `c1` (`ctx_parallel_comparison`)：多对象并置对比与参数筛选工作台（`SCN-04`, `SCN-08`）
- `c2` (`ctx_narrative_showcase`)：器物/品牌视觉叙事与摄影质感展陈（`SCN-06`, `SCN-07`, `SCN-08`）
- `c3` (`ctx_immediate_action`)：即时输入、计划操作与交互演练（`SCN-01`, `SCN-03`, `SCN-05`）
- `c4` (`ctx_temporal_motion_story`)：分幕滚屏叙事与声学/影像产品发布（`SCN-09`, `SCN-11`）
- `c5` (`ctx_realtime_spatial_3d`)：360° 实时三维结构检视、爆炸图热点与相机复位（`SCN-10`, `SCN-11`）

---

## 快速安装与复现 / Installation & Quick Start

环境要求：Windows / macOS / Linux，`Python 3.11+`、`Node.js 20+`，以及本地 Chrome 或 Edge（可通过环境变量 `CHROME_BIN` 指定浏览器路径）。

```bash
git clone https://github.com/zthagyamin/spatial-kernaut.git
cd spatial-kernaut
pip install -r requirements.txt
npm install
```

```powershell
# 1. 运行 24-D 契约阶梯 + 5 个金丝雀拦截（纯 CPU，约 2s）
$env:PYTHONPATH = "."; python -X utf8 -m unittest tests/test_kernaut_contracts.py -v

# 2. 运行含真实无头浏览器渲染的完整单元测试（约 40-60s）
$env:PYTHONPATH = "."; python -X utf8 -m unittest discover -s tests -v

# 3. 运行 77 页受控基准提取 + KERNAUT 24-D 核搜索并导出冻结核（自动生成 benchmark/results/screenshots/）
$env:PYTHONPATH = "."; python -X utf8 -m benchmark.run_benchmark

# 4. 运行横跨全部 4 条路线的 5 案例单句 Vibe Coding 闭环验收
$env:PYTHONPATH = "."; python -X utf8 -m vibe_coding_eval.run_vibe_eval

# 5. 对任意单句需求与 HTML 草稿运行零 LLM 空间与质感审稿器（约 1.6s）
$env:PYTHONPATH = "."; python -X utf8 -m critic.diagnose_page `
  --prompt "帮我做一个能360度拖动查看内部结构的桌面模块化合成器展示页，点击旋钮、铝壳和电路板热点能看清尺寸材质并一键回到总览" `
  --html vibe_coding_eval/cases/case5_synth_space/v2_revised.html

# 6. 启动本地零依赖静态预览服务器，在桌面浏览器体验 5 个 v2 成稿
node scripts/serve_preview.mjs
# 访问：http://127.0.0.1:4173/
```

---

## 核心实测结果摘要

### 验收 ①：77 页全四路线受控基准与 4 个密封未见原型（`SCN-01 / 08 / 09 / 10`，28 页）泛化评测

> **标注口径说明**：77 页受控语料的目标分值来自 [benchmark/build_corpus.py](benchmark/build_corpus.py) 中按设计规范预先设定的分档锚点（rubric anchors），用于隔离评测不同核函数对跨路线结构/质感退化的泛化拟合能力，并非第三方众包人工盲评。以下表格全部数字与仓库自带的 [benchmark/results/benchmark_summary.json](benchmark/results/benchmark_summary.json) 同批严格对齐。

仅由 `Meta-Train`（`SCN-02/03/04/06/11`）拟合、`Meta-Val`（`SCN-05/07`，`val_crps = 0.03974`）选出并冻结的 **`cand_10_softmin_skeleton_craft_bottleneck`**（软最小骨架门控乘性质感核，`d_nov = 0.5583`），在完全未参与搜索与选模的 **4 类跨路线密封场景（含首次出现的 `video-motion` `SCN-09` 与 `realtime-spatial` `SCN-10`）** 上，在 **CRPS、RMSE、两两排序一致率、`v2` vs `v1` 区分度与跨路线错配裕度** 5 项核心指标上均居第一（在“简版 vs 破损页”单列净优势上 `+0.333` 低于线性/RBF 等基线，但仍保持显著正分离）：

| 模型 | Sealed Test CRPS (↓) | Test RMSE (↓) | 两两排序一致率 (↑) | `v2` 成稿 vs `v1` 简版区分度 (↑) | 简版正常骨架 vs 破损炫技页 (↑) | 跨路线错配裕度 (↑) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Screenshot Color/Edge Kernel | `0.1541 ± 0.0074` | `0.2642` | `88.19%` | `+0.035` | `+0.106` | `+0.092` |
| Task-Blind Perceptual (18-D) | `0.1225 ± 0.0144` | `0.2203` | `82.99%` | `+0.046` | `+0.423` | `-0.044` |
| Linear Kernel (24-D) | `0.1196 ± 0.0171` | `0.2253` | `86.11%` | `+0.066` | **`+0.431`** | `-0.010` |
| `v1` Spatial-Only Ablation (12-D+Ctx) | `0.1128 ± 0.0265` | `0.2535` | `84.72%` | `+0.114` | `+0.396` | `+0.184` |
| ARD Matérn-5/2 (Group-Scaled 24-D) | `0.0901 ± 0.0176` | `0.1949` | `88.54%` | `+0.128` | `+0.398` | `+0.227` |
| Isotropic Matérn-5/2 (24-D) | `0.0831 ± 0.0148` | `0.1753` | `88.19%` | `+0.140` | `+0.396` | `+0.253` |
| Isotropic RBF (24-D) | `0.0820 ± 0.0149` | `0.1760` | `88.19%` | `+0.147` | `+0.393` | `+0.278` |
| **Frozen $\kappa^\star_{v2}$ (`cand_10_softmin_skeleton_craft_bottleneck`)** | **`0.0625 ± 0.0108`** | **`0.1154`** | **`98.61%`** | **`+0.225`** | `+0.333` | **`+0.369`** |

### 验收 ②：横跨全部 4 条路线的 5 案例非设计师单句 Vibe Coding 闭环

| 案例 | 用户一句话原始需求 | 自动路由结果 | `v0` 套壳草稿 | `v1` 纯骨架简版 | `v2` 全维度成稿 ($\mu \pm \sigma$) | 真实交互 / 滚屏 / WebGL2 3D 验收 |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Case 1** | 帮我做一个展示独立手冲咖啡器具工坊的网页，让大家看清黄铜与胡桃木器具工艺并选购三款滤杯 | `SCN-08` · `brand-editorial` (未见) | `0.135` (`g1=93%`) | `0.661` (`p0=0.20`) | **`0.934 ± 0.058`** | 实拍主图解码就绪 + 滤杯截面切换与预定清单同步；三视口零溢出 |
| **Case 2** | 帮我做一个对比不同云端 GPU 实例价格、显存和适用场景的选型小工具 | `SCN-04` · `functional-reading` | `0.150` (`g1=100%`) | `0.880` (`p0=0.12`) | **`0.935 ± 0.045`** | Roofline 算力天花板图 + 显存筛选与性价比重算通过；三视口零溢出 |
| **Case 3** | 帮我做一个讲解现代网格排版史与中英混排行长比例的图文科普页 | `SCN-02` · `functional-reading` | `0.169` (`g4=0.94`) | `0.850` (`p0=0.33`) | **`0.970 ± 0.060`** | 瑞士活字档案插图 + 宋体/无衬线混排标尺拖动重算通过；三视口零溢出 |
| **Case 4** | 帮我做一个新款钛金属便携录音机的发布专题页，随着滚动分幕展示双麦克风声学结构、动态降噪波形和实录样音试听 | `SCN-09` · `video-motion` (未见) | `0.173` (`g1=100%`) | — | **`0.883 ± 0.079`** | 三幕滚屏推进 (`ACT 03 / 87%`) + Web Audio 样音合成试听 + `reduced-motion` 对等通过 |
| **Case 5** | 帮我做一个能360度拖动查看内部结构的桌面模块化合成器展示页，点击旋钮、铝壳和电路板热点能看清尺寸材质并一键回到总览 | `SCN-10` · `realtime-spatial` (未见) | `0.179` (`g1=100%`) | — | **`0.984 ± 0.087`** | Three.js WebGL2 PBR 拖拽旋转 + 电路板 `88%` 爆炸图联动 + `Overview` 复位；手机端 `40dvh` 不锁滚屏 |

5 份 `v2` 成稿之间的 18 维感知结构欧氏距离矩阵最小距离为 **`0.517`**（最大 **`1.196`**），证明同一颗冻结核能够依据用户一句话意图，在暖纸工坊画册、紧凑算力矩阵、瑞士档案专论、暗室分幕发布与三维硬件拆解台之间自适应分化。

<p align="center">
  <img src="benchmark/results/kernel_gram_structure.png" alt="Discovered Kernel Gram Matrix Structure" width="80%" />
</p>

---

## License

Released under the [Apache License 2.0](LICENSE). AI-generated concept imagery under `assets/generated/` is documented in [assets/asset-manifest.json](assets/asset-manifest.json).
