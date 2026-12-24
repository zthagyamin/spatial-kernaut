# 方法论映射、实证结论与适用边界（Spatial-Kernaut v2 Methodology & Boundaries）

本文档严格区分 **论文机制映射**、**`Spatial-Kernaut v2` 已验证的实证事实** 与 **尚未覆盖的边界假设**，为后续按需将零 LLM 审稿门禁合入 `adaptive-frontend-design` 提供可审计的工程依据。

---

## 一、`arXiv:2610.10394v1`（KERNAUT）与 24-D 耦合网页感知的同构映射

Suwandi, Yin & Murphy (2026) 提出的 **KERNAUT** 核心洞见是：与其在脆弱的字符串语法树（如 `RBF + Periodic * Linear`）中做局部组合搜索，不如在**构造正定（PSD-by-construction）契约**保护下，在程序空间中发现非平稳几何变换（非线性输入拉回、显式特征映射、谱混合与残差复合），并以精确高斯过程（GP）的解析 CRPS 与尺度不变 CKA 行为指纹做严谨选模与归档。

在 `Spatial-Kernaut v2` 中，我们将论文 **Section 4.3.4（GlucoseBench 上下文条件化预测）** 升级为单核耦合的 **24 维层级状态空间** $z = [g(P)_{12}, p(P)_6, c(T)_6] \in [0, 1]^{24}$：

| KERNAUT 论文机制 | 论文参考章节 | 本原型对应实现模块 | 24-D 网页视觉与交互评估中的具体作用 |
| :--- | :--- | :--- | :--- |
| **构造正定契约（PSD-by-Construction Contracts）** | Sec. 3.1 | `kernaut/contracts.py` (`closure`, `feature_map`, `input_transform`, `spectral`, `residual_*`) | 保证任意复杂的非线性骨架门控与路线残差变换 $k(z, z')$ 严格对称半正定，GP 后验方差 $\sigma^2(z) \ge 0$ 恒成立 |
| **静态 AST + Tier 0–2 验证阶梯** | Sec. 3.2 & App. A.6 | `kernaut/contracts.py` + `tests/test_kernaut_contracts.py` | 100% 拦截跨样本全批归一化泄漏（Canary 1）、非对称伪核（Canary 2）、随机调用（Canary 3）、单样本坍缩（Canary 4）与重复点奇异（Canary 5） |
| **居中 CKA 行为指纹与 MAP-Elites 档案** | Sec. 3.3 | `kernaut/archive.py` | 用核对齐新颖度 $d_{\text{nov}} = 1 - \text{CKA}_{\text{centered}}(K_c, K_{\text{ref}})$ 证明胜出核与平稳 Matérn 基线存在真实几何差异（`d_nov = 0.5583`） |
| **确定性 Halton 超参调优与解析 CRPS** | Sec. 3.4 | `kernaut/gp_eval.py` | 用低差异 Halton 序列在 `Meta-Train`（35 页）与 `Meta-Val`（14 页）上无梯度暴炸地调优温度、门控权重与长度尺度 |
| **Split-and-Freeze（离线搜核，零 LLM 部署）** | Sec. 4 / Option A | `kernaut/campaign.py` -> `critic/frozen_spatial_kernel.json` | 核发现仅在离线运行一次；Agent 日常写网页时直接加载冻结核对 49 个支撑范例求逆（矩阵计算 `< 5ms`，总耗时 `~1.6s` 全在真实浏览器测量） |
| **空间骨架 × 媒材质感 × 全四路线上下文耦合** | Sec. 4.3.4 扩展 | `extractor/schema.py` ($z = [g(P)_{12}, p(P)_6, c(T)_6]$) | 同时解决「纯骨架正常但表面像简陋线框（`v1` 痛点）」与「表面炫技但版面溢出错乱（AI 炫技废稿）」双重问题 |

---

## 二、为什么 `cand_10_softmin_skeleton_craft_bottleneck` 在未见场景上大幅胜出？

在严格隔离 `SCN-01`、`SCN-08`、`SCN-09`、`SCN-10`（共 28 个未见网页，含训练期未见过的单品滚屏发布 `SCN-09` 与纯 3D 硬件检视台 `SCN-10`；目标分值为 `benchmark/build_corpus.py` 中预设分档锚点）的密封测试中，由验证集（`val_crps = 0.03974`）选出的 **`cand_10_softmin_skeleton_craft_bottleneck`** 取得了 **`CRPS = 0.06245 ± 0.01081`** 与 **`98.61%` 两两排序一致率**，将 `v1` 纯空间消融核误差（`0.11279`）降低了 **44.6%**，并将 24-D ARD Matérn-5/2 基线误差（`0.09008`）降低了 **30.7%**（全部数字与 `benchmark/results/benchmark_summary.json` 严格一致）。

其核心原因在于它通过 `input_transform` 拉回映射编码了人类设计审稿中的**非补偿性层级法则（Non-Compensatory Design Hierarchy）**：

1. **软最小空间瓶颈门控（Smooth Soft-Min Skeleton Floor）**：
   核映射对 6 项核心空间健康指标——分组清晰度 `1 - g0`、无卡片套壳度 `1 - g1`、首屏完整度 `g2`、行宽舒适窗折叠 `1 - 2.2|g4 - 0.47|`、轴线对齐度 `g8` 与窄屏重排完整度 `g11`——计算温度为 $\tau = 6.72$ 的光滑软最小值 $s_{\min}(g)$。只要任一核心骨架维度崩塌（例如卡片套壳率 `95%` 或手机端溢出截断），$s_{\min}(g)$ 立即跌入低谷，将测试集两两排序一致率从 `v1` 纯空间消融的 `84.72%` 提升至 **`98.61%`**。
2. **骨架对媒材质感的乘性门控（Multiplicative Skeleton × Craft Gating）**：
   若仅将质感特征 $p_0..p_3$ 与空间特征 $g_0..g_{11}$ 线性并列（如平稳 ARD Matérn 核），一张「塞满高清大图和酷炫暗色微光、但首屏被腰斩且三列卡片溢出的废稿（`F2_flashy_broken`）」会在欧氏距离上靠近高水准成稿。`cand_10` 构造了乘性交互坐标 $\phi_{\text{gated}}(z) = \max(0, s_{\min}(g)) \cdot \bar{p}_{\text{craft}}$：
   - 当骨架破损时，$s_{\min}(g) \to 0$，再华丽的摄影或渐变也无法抬高其有效质感坐标（`Plain-Broken` 净优势达 **`+0.3333`**）；
   - 当骨架健康时（$s_{\min}(g) \approx 0.85$），定制摄影/PBR 材质、展示级流体字阶与无套壳明度台面被完全释放，使 `v2` 高质感成稿相对 `v1` 朴素线框简版的平均得分拉开 **`+0.2247`**（ARD Matérn 仅为 `+0.1276`）。
3. **全四路线目标残差拉回（All-4-Routes Residual Coordinates）**：
   拉回映射利用 $c(T)$ 计算媒材丰富度残差、滚屏分幕动效残差（$p_4 - t_{\text{mot}}(c_4)$）、实时三维交互残差（$p_5 - t_{\text{3d}}(c_5)$）与并置比较密度残差（$g_{10} - t_{\text{comp}}(c_1)$）。因此：
   - 普通长文页（`c4 ≈ 0, c5 ≈ 0`）不会因为没有 WebGL 3D 画布或分幕滚屏而被误扣分；
   - 一旦用户需求指向发布专题（`SCN-09`）或 360° 硬件检视（`SCN-10`），缺失真实分幕推进或缺失可拖拽 3D 舞台的静态套壳页立即在残差轴上暴露巨大偏离，使跨路线错配裕度达到全场最高的 **`+0.3693`**（无任务 18-D 感知核为 `-0.0441`）。

---

## 三、已验证的实证事实 vs. 诚实披露的适用边界

### 已验证的实证事实（Verified Facts）
1. **77 页全四路线泛化与契约零违规**：全部候选核 100% 通过 Static AST + Tier 0–2（最大变质关系误差 `< 1e-15`），5 个诊断金丝雀 100% 在预期层级被拦截；`SCN-11`（旗舰 3D + 滚屏混合训练原型）学到的耦合规律成功泛化到了密封未见的纯 `video-motion`（`SCN-09`）与纯 `realtime-spatial`（`SCN-10`）场景。
2. **5 案例全路线闭环与真实隐蔽工程缺陷捕获**：
   在将 Case 1–5 推向高质感 `v2` 成稿的实测闭环中，多视口提取器与零 LLM 审稿器捕获并验证修复了 3 类极具代表性的前端隐蔽陷阱：
   - **暗色台面层次误滑向「隐形卡片套壳」陷阱**：最初在暗色模式（Case 2/4/5）的非地标 `<div>/<figure>` 上同时叠加不透明抬升背景与内发光阴影时，`dom_spatial_extractor.mjs` 忠实检出 `g1 = 0.44`（视觉上退化回盒框阵列）。改用语义化地标（`<header>`, `<thead>`, `<footer>`）承载明度层、内容区严格采用单侧 `1px/2px` 方向性细线（hairlines）后，`g1` 降至 `0.00` 且表面深度 `p3` 达 `0.838`。
   - **首屏 LCP WebP 异步解码竞态（Paint Race）**：Case 1 首屏主图起初设置 `decoding="async"`，导致首次渲染帧偶发在 WebP 离屏解码完成前落盘（`p0` 骤降至 `0.033`）。按现代 Web 最佳实践为 `fetchpriority="high"` 主图改配同步解码并在提取器中等待 `img.decode()` 后，`p0` 稳定在 `0.831`。
   - **移动端 WebGL 画布手势锁死滚屏风险**：`touch-action: none` 若铺满全屏会截断手机纵向滚动；Case 5 将交互 `<canvas data-spatial-3d>` 在窄屏下严格收束至 `40dvh` 并在下方紧耦语义化热点按钮，实测 `390x844` 与 `320x568` 既可拖拽 3D 模型又不阻断正文浏览。

### 诚实披露的适用边界（Known Boundaries & Limitations）
1. **媒体与 3D 质量测量的是「客观光学/几何与交互一致性」，而非人类艺术审美**：
   `p0..p5` 能够可靠区分「真实高动态范围实拍图 / PBR 多光源金属反射 / 同步响应的滚屏与 3D 视差」与「空白框 / 单色渐变套壳 / 死按钮假画布」，但**不能判断摄影构图是否具有获奖级艺术感染力、Web Audio 合成音色是否动听，或文案叙事是否打动人心**。
2. **桌面无头 Chrome 测量与真机物理手感的差异**：
   多视口几何、对比度、触控热区尺寸（`>= 24x24 CSS px`）与 WebGL2 帧渲染已在本地硬件加速 Chrome 中完成确定性验证，但未替代 iOS Safari / Android 真机上的手指惯性阻尼手感、OLED 频闪观感及长时间高负载 WebGL 发热降频测试。
3. **后续合入正式 `adaptive-frontend-design` Skill 的建议路径**：
   建议将 `extractor/` + `critic/` 作为正式 Skill 中「实屏核验（Visual & Spatial Gate）」的可选零成本脚本挂钩：Agent 完成页面初稿后先跑一次 `diagnose_page.py`（`~1.6s`），同时检查 `hard_usability`（零溢出/对比度/24px 热区）、骨架门控（反卡片套壳/行宽/首屏到达）与质感路线门禁（`p0..p5`），达标后再交付用户预览。
