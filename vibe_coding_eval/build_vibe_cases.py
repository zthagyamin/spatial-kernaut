"""
Builds 5 Realistic End-to-End Non-Designer 1-Sentence Vibe-Coding Cases Across All 4 Routes (`Spatial-Kernaut v2`):

  1. Case 1 (`case1_coffee_craft`, `SCN-08` `brand-editorial`):
     Prompt: "帮我做一个展示独立手冲咖啡器具工坊的网页，让大家看清黄铜与胡桃木器具工艺并选购三款滤杯"
  2. Case 2 (`case2_gpu_workbench`, `SCN-04` `functional-reading`):
     Prompt: "帮我做一个对比不同云端 GPU 实例价格、显存和适用场景的选型小工具"
  3. Case 3 (`case3_typography_essay`, `SCN-02` `functional-reading`):
     Prompt: "帮我做一个讲解现代网格排版史与中英混排行长比例的图文科普页"
  4. Case 4 (`case4_recorder_launch`, `SCN-09` `video-motion`):
     Prompt: "帮我做一个新款钛金属便携录音机的发布专题页，随着滚动分幕展示双麦克风声学结构、动态降噪波形和实录样音试听"
  5. Case 5 (`case5_synth_space`, `SCN-10` `realtime-spatial`):
     Prompt: "帮我做一个能360度拖动查看内部结构的桌面模块化合成器展示页，点击旋钮、铝壳和电路板热点能看清尺寸材质并一键回到总览"

Each case contains:
  - `v0_naive.html`: Authentic naive raw-LLM Vibe-Coding draft exhibiting real failure modes
    (AI purple-gradient slop, uniform box-cards, severed first fold, missing motion/3D stage, or mobile overflow).
  - `v2_revised.html`: Full v2 revision guided by `diagnose_page.py` (24-D coupled spatial + craft + stage critic)
    and `adaptive-frontend-design` + `modern-web-guidance` best practices.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

CASES_DIR = Path(__file__).resolve().parent / "cases"


VIBE_CASES_META: List[Dict[str, str]] = [
    {
        "case_id": "case1_coffee_craft",
        "expected_archetype": "SCN-08",
        "expected_route": "brand-editorial",
        "prompt": "帮我做一个展示独立手冲咖啡器具工坊的网页，让大家看清黄铜与胡桃木器具工艺并选购三款滤杯",
        "title_zh": "独立手冲器物工坊与三款滤杯选型",
    },
    {
        "case_id": "case2_gpu_workbench",
        "expected_archetype": "SCN-04",
        "expected_route": "functional-reading",
        "prompt": "帮我做一个对比不同云端 GPU 实例价格、显存和适用场景的选型小工具",
        "title_zh": "云端 GPU 显存带宽与单价对比台",
    },
    {
        "case_id": "case3_typography_essay",
        "expected_archetype": "SCN-02",
        "expected_route": "functional-reading",
        "prompt": "帮我做一个讲解现代网格排版史与中英混排行长比例的图文科普页",
        "title_zh": "现代网格排版史与混排行长专论",
    },
    {
        "case_id": "case4_recorder_launch",
        "expected_archetype": "SCN-09",
        "expected_route": "video-motion",
        "prompt": "帮我做一个新款钛金属便携录音机的发布专题页，随着滚动分幕展示双麦克风声学结构、动态降噪波形和实录样音试听",
        "title_zh": "钛金属便携录音机三幕发布专题",
    },
    {
        "case_id": "case5_synth_space",
        "expected_archetype": "SCN-10",
        "expected_route": "realtime-spatial",
        "prompt": "帮我做一个能360度拖动查看内部结构的桌面模块化合成器展示页，点击旋钮、铝壳和电路板热点能看清尺寸材质并一键回到总览",
        "title_zh": "模块化合成器实时 3D 结构检视台",
    },
]


# ==============================================================================
# CASE 1: Coffee Craft Workshop & 3 Dripper Selection (SCN-08 · brand-editorial)
# ==============================================================================
CASE1_V0_HTML = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>手冲咖啡器具工坊</title>
  <style>
    * { box-sizing: border-box; }
    body { margin: 0; font-family: sans-serif; background: #f8fafc; color: #0f172a; line-height: 1.5; }
    header { height: 110px; padding: 24px; background: #ffffff; border-bottom: 1px solid #e2e8f0; }
    main { padding: 20px; max-width: 1380px; margin: 0 auto; }
    .hero-box { background: linear-gradient(135deg, #6366f1, #8b5cf6); color: #fff; border-radius: 20px; padding: 48px; height: 820px; margin-bottom: 20px; box-shadow: 0 10px 25px rgba(99,102,241,0.2); }
    .hero-box h1 { font-size: 22px; margin: 0 0 20px; }
    .hero-box p { font-size: 16px; margin: 0 0 20px; }
    .card-grid { display: grid; grid-template-columns: repeat(3, 430px); gap: 20px; margin-bottom: 20px; }
    .card { background: #ffffff; border: 1px solid #cbd5e1; border-radius: 18px; padding: 20px; box-shadow: 0 4px 12px rgba(0,0,0,0.06); }
    .card h2 { font-size: 18px; margin: 0 0 20px; }
    .card p { font-size: 15px; margin: 0 0 20px; }
    .btn { padding: 10px 16px; background: #6366f1; color: #fff; border: none; border-radius: 10px; }
  </style>
</head>
<body>
  <header><strong>KOBO 咖啡器具工坊官网</strong></header>
  <main>
    <figure class="hero-box">
      <h1>欢迎来到独立手冲咖啡器具工坊</h1>
      <p>我们采用黄铜与北美黑胡桃木手工打造高品质滤杯，适合各种手冲爱好者日常萃取。</p>
      <svg width="760" height="620" viewBox="0 0 760 620" role="img" aria-label="占位大图">
        <rect width="760" height="620" fill="rgba(255,255,255,0.18)" rx="16"/>
      </svg>
      <figcaption>工坊主视觉图注被 820px 渐变大横幅推挤到首屏 900px 折线之外</figcaption>
    </figure>
    <div class="card-grid">
      <div class="card"><h2>黄铜旋压工艺</h2><p>整块黄铜板退火旋压成型，表面保留细腻车削纹理。</p></div>
      <div class="card"><h2>胡桃木隔热托</h2><p>北美黑胡桃木CNC精修打磨，植物木蜡油手工封护。</p></div>
      <div class="card"><h2>螺旋导流肋设计</h2><p>二十四道凸起导流肋确保排气顺畅，不堵塞水流。</p></div>
    </div>
    <div class="card-grid">
      <div class="card"><h2>一号滤杯</h2><p>适合浅烘单人手冲，流速较快，价格 328 元。</p><button class="btn">购买</button></div>
      <div class="card"><h2>二号滤杯</h2><p>适合一到两人日常萃取，口感均衡，价格 368 元。</p><button class="btn">购买</button></div>
      <div class="card"><h2>三号滤杯</h2><p>宽底造型适合中深烘慢速萃取，价格 398 元。</p><button class="btn">购买</button></div>
    </div>
  </main>
</body>
</html>"""


CASE1_V2_HTML = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>KOBO 器物工坊 — 三次退火黄铜旋压与黑胡桃木手冲滤杯详考</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; }
    :root {
      --bg: #f4efe6;
      --surface: #e8e0d2;
      --surface-hi: #fdfbf7;
      --ink: #181411;
      --muted: #574e46;
      --rule: #cfc4b2;
      --brass: #8a4b08;
      --brass-fg: #fefce8;
    }
    body {
      margin: 0;
      background-color: var(--bg);
      background-image: radial-gradient(circle at 78% 18%, rgba(180, 105, 14, 0.08), transparent 52%);
      color: var(--ink);
      font-family: "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif;
      line-height: 1.68;
      -webkit-font-smoothing: antialiased;
    }
    :where(a:any-link, button, select):focus-visible {
      outline: 3px solid var(--brass);
      outline-offset: 3px;
    }
    img { display: block; max-inline-size: 100%; block-size: auto; }
    .mono {
      font-family: "JetBrains Mono", "Cascadia Mono", Consolas, ui-monospace, monospace;
      font-variant-numeric: tabular-nums;
    }
    header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      padding: 14px clamp(18px, 5vw, 84px);
      background: var(--surface-hi);
      border-bottom: 1px solid var(--rule);
    }
    .brand { font-weight: 800; letter-spacing: 0.1em; font-size: 0.86rem; text-transform: uppercase; }
    nav ul { display: flex; flex-wrap: wrap; gap: 20px; list-style: none; margin: 0; padding: 0; }
    nav a {
      display: inline-flex;
      align-items: center;
      min-block-size: 32px;
      padding-inline: 4px;
      color: var(--ink);
      text-decoration: none;
      font-size: 0.92rem;
      font-weight: 600;
    }
    nav a:hover { color: var(--brass); }

    main { max-inline-size: 1320px; margin-inline: auto; padding: 36px clamp(18px, 5vw, 84px) 72px; }

    .hero-stage {
      display: grid;
      grid-template-columns: minmax(0, 0.98fr) minmax(0, 1.12fr);
      gap: clamp(26px, 4vw, 56px);
      align-items: center;
      padding-block-end: 48px;
      border-bottom: 1px solid var(--rule);
      margin-block-end: 64px;
    }
    .eyebrow {
      display: block;
      font-size: 0.76rem;
      letter-spacing: 0.14em;
      text-transform: uppercase;
      color: var(--brass);
      font-weight: 700;
      margin-block-end: 8px;
    }
    h1 {
      font-family: "Songti SC", "Noto Serif SC", "Source Han Serif SC", Georgia, serif;
      font-size: clamp(2.15rem, 1.45rem + 2.3vw, 3.25rem);
      font-weight: 700;
      line-height: 1.14;
      margin: 0 0 12px;
      letter-spacing: -0.025em;
    }
    .lead {
      font-size: 1.02rem;
      color: var(--muted);
      max-inline-size: 56ch;
      margin: 0 0 18px;
    }
    .model-switcher {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      margin-block-end: 14px;
    }
    .cup-btn {
      min-block-size: 38px;
      padding: 7px 15px;
      border: 1px solid var(--ink);
      background: var(--surface-hi);
      color: var(--ink);
      font-weight: 600;
      font-size: 0.9rem;
      cursor: pointer;
    }
    .cup-btn[aria-pressed="true"] {
      background: var(--brass);
      border-color: var(--brass);
      color: var(--brass-fg);
    }
    .live-readout {
      padding: 12px 14px;
      background: var(--surface);
      border-inline-start: 3px solid var(--brass);
      font-size: 0.92rem;
      color: var(--ink);
      max-inline-size: 56ch;
    }
    figure.hero-photo {
      margin: 0;
      background: var(--surface);
      border-top: 2px solid var(--brass);
      border-bottom: 1px solid var(--rule);
      padding-block-end: 10px;
    }
    figure.hero-photo img {
      inline-size: 100%;
      aspect-ratio: 16 / 9;
      max-block-size: 390px;
      object-fit: cover;
    }
    figcaption {
      font-size: 0.84rem;
      color: var(--muted);
      padding: 8px 12px 0;
      display: flex;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
    }

    .craft-narrative {
      display: grid;
      grid-template-columns: minmax(0, 0.95fr) minmax(0, 1.05fr);
      gap: clamp(24px, 4vw, 56px);
      align-items: start;
      margin-block-end: 64px;
      padding-block-end: 48px;
      border-bottom: 1px solid var(--rule);
    }
    h2 {
      font-family: "Songti SC", "Noto Serif SC", Georgia, serif;
      font-size: clamp(1.4rem, 1.15rem + 0.9vw, 1.9rem);
      line-height: 1.24;
      letter-spacing: -0.018em;
      margin: 0 0 10px;
    }
    p { max-inline-size: 64ch; margin: 0 0 12px; }
    .tolerance-strip {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 20px;
      padding-block-start: 16px;
      border-top: 1px solid var(--rule);
      margin-block-start: 16px;
    }
    .tol-item strong {
      display: block;
      font-size: 1.38rem;
      color: var(--brass);
      margin-block-end: 4px;
    }
    .tol-item span { font-size: 0.86rem; color: var(--muted); }

    .selection-band { margin-block-end: 36px; }
    .table-wrapper {
      overflow-x: auto;
      max-inline-size: 100%;
      container-type: inline-size;
      margin-block-start: 16px;
      background: var(--surface-hi);
      border-top: 2px solid var(--ink);
    }
    table {
      width: 100%;
      border-collapse: separate;
      border-spacing: 0;
      font-size: 0.94rem;
      font-variant-numeric: tabular-nums;
    }
    caption { text-align: left; font-weight: 700; padding: 10px 14px 8px; font-size: 0.98rem; }
    th, td { padding: 12px 14px; border-bottom: 1px solid var(--rule); text-align: left; }
    thead { position: sticky; inset-block-start: 0; background: var(--surface); z-index: 1; }
    tbody th { position: sticky; inset-inline-start: 0; background: var(--surface-hi); font-weight: 700; }
    tr.active-row th, tr.active-row td { background: #efe4d0; }
    .state-pill {
      display: inline-block;
      font-size: 0.78rem;
      font-weight: 700;
      padding: 2px 7px;
      border: 1px solid var(--brass);
      color: var(--brass);
      margin-inline-start: 6px;
    }
    .state-pill[hidden] { display: none; }
    .order-btn {
      min-block-size: 36px;
      min-inline-size: 88px;
      padding: 6px 14px;
      background: var(--brass);
      color: var(--brass-fg);
      border: none;
      font-weight: 600;
      cursor: pointer;
    }

    @container (width < 580px) {
      table, caption, thead, tbody, tr, th, td { display: block; }
      caption { inline-size: 100%; }
      thead { display: none; }
      tr { padding: 10px 12px; border-bottom: 2px solid var(--rule); }
      th, td { padding: 4px 0; border: none; }
      td:nth-child(2)::before { content: "顶口 / 锥角："; font-weight: 600; color: var(--muted); }
      td:nth-child(3)::before { content: "导流肋高度："; font-weight: 600; color: var(--muted); }
      td:nth-child(4)::before { content: "总净重："; font-weight: 600; color: var(--muted); }
      td:nth-child(5)::before { content: "推荐烘焙与流速："; font-weight: 600; color: var(--muted); }
      td:nth-child(6)::before { content: "工坊定价："; font-weight: 600; color: var(--muted); }
    }

    footer {
      padding: 22px clamp(18px, 5vw, 84px);
      background: var(--surface);
      border-top: 1px solid var(--rule);
      font-size: 0.9rem;
      color: var(--ink);
    }

    @media (max-width: 860px) {
      .hero-stage, .craft-narrative, .tolerance-strip { grid-template-columns: 1fr; gap: 22px; }
    }
  </style>
</head>
<body>
  <header>
    <span class="brand">KOBO ATELIER · 手冲金属与木作工坊</span>
    <nav aria-label="主导航">
      <ul>
        <li><a href="#craft-detail">旋压与榫接工艺</a></li>
        <li><a href="#cup-matrix">三款滤杯选型表</a></li>
      </ul>
    </nav>
  </header>

  <main>
    <section class="hero-stage">
      <div>
        <span class="eyebrow mono" data-kicker>HAND-SPUN C2800 BRASS &amp; AMERICAN BLACK WALNUT</span>
        <h1>三次退火黄铜旋压，让每注水流沿二十四道车削肋均匀呼吸</h1>
        <p class="lead">告别薄壁冲压滤杯的前段失温：以 1.2mm 无铅黄铜内胆稳住 92°C 萃取热惯量，外环配北美黑胡桃木三点微榫隔热底座，按烘焙度调校三款流速几何。</p>
        <div class="model-switcher" role="group" aria-label="快速切换三款滤杯冲煮档案">
          <button type="button" class="cup-btn" data-cup="01" aria-pressed="true">01 浅烘快流短锥</button>
          <button type="button" class="cup-btn" data-cup="02" aria-pressed="false">02 经典六十度锥</button>
          <button type="button" class="cup-btn" data-cup="03" aria-pressed="false">03 深烘平底慢萃</button>
        </div>
        <div id="cup-live-summary" class="live-readout" aria-live="polite">
          当前选型：<strong>KOBO-01 浅烘快流短锥</strong> · <span class="mono">1.45 mm</span> 高导流肋快速排气，建议粉水比 <span class="mono">1:16 / 92°C</span>，凸显柑橘与茉莉花香。
        </div>
      </div>

      <figure class="hero-photo" data-visual-anchor>
        <picture>
          <source type="image/webp" srcset="/assets/generated/coffee_brass_walnut_hero.webp">
          <img src="/assets/generated/coffee_brass_walnut_hero.jpg" width="1376" height="768" fetchpriority="high" decoding="sync" alt="手工拉丝黄铜旋压圆锥滤杯与北美黑胡桃木底座工坊实拍特写">
        </picture>
        <figcaption>
          <span>工坊实拍：C2800 拉丝黄铜锥胆与木蜡油封护黑胡桃木托环</span>
          <span id="photo-spec-tag" class="mono">Ø96mm · RIB 1.45mm · 168g</span>
        </figcaption>
      </figure>
    </section>

    <section id="craft-detail" class="craft-narrative">
      <div>
        <span class="eyebrow mono" data-kicker>METALLURGY &amp; JOINERY · 金属蓄热与木作分体</span>
        <h2>为什么黄铜导热与胡桃木隔热必须分体微榫结合</h2>
      </div>
      <div>
        <p>厚重陶瓷滤杯在未充分预热时会瞬间吸走闷蒸段 4–6°C 水温，令浅烘豆酸质尖锐寡淡。1.2mm 退火黄铜比热容低、热响应极快，仅需少量温水润湿滤纸即可令整只锥胆恒温；外圈烘干北美黑胡桃木以三处 0.1mm 微卡榫承托杯壁，手握取杯不烫手，水洗时一旋即拆。</p>
        <div class="tolerance-strip" aria-label="工坊车削与热处理公差">
          <div class="tol-item"><strong class="mono">±0.06 mm</strong><span>CNC 螺旋肋高公差，杜绝滤纸局部贴壁断流</span></div>
          <div class="tol-item"><strong class="mono">620 °C</strong><span>三次中频退火释放旋压内应力，冷热冲击不变形</span></div>
          <div class="tol-item"><strong class="mono">24 RIBS</strong><span>长短交错车削导流槽，兼顾排气速度与甜感厚度</span></div>
        </div>
      </div>
    </section>

    <section id="cup-matrix" class="selection-band">
      <span class="eyebrow mono" data-kicker>SPECIFICATION MATRIX · 三款几何与现货选型</span>
      <h2>三款黄铜胡桃木滤杯实测几何与选购对照</h2>
      <p>点击上方型号按钮或表内「选定」可同步冲煮流速参数与底部预定清单（高对比行底色与文字标签双重标识当前选中项）。</p>
      <div tabindex="0" role="region" aria-labelledby="dripper-table-cap" class="table-wrapper">
        <table>
          <caption id="dripper-table-cap">KOBO 2026 工坊批次三款手冲滤杯工程参数与定价横评</caption>
          <thead>
            <tr>
              <th scope="col">型号与杯型状态</th>
              <th scope="col">顶口 / 锥角</th>
              <th scope="col">导流肋高</th>
              <th scope="col">总净重</th>
              <th scope="col">适用烘焙与排空时间</th>
              <th scope="col">工坊定价</th>
              <th scope="col">选购操作</th>
            </tr>
          </thead>
          <tbody>
            <tr id="row-01" class="active-row">
              <th scope="row">KOBO-01 浅烘短锥 <span class="state-pill" id="badge-01">当前选定</span></th>
              <td class="mono">96 mm / 60°</td>
              <td class="mono">1.45 mm</td>
              <td class="mono">168 g</td>
              <td>极浅至浅烘花果调 · <span class="mono">1′52″</span></td>
              <td class="mono">¥328</td>
              <td><button type="button" class="order-btn" data-select="01">选定 01 款</button></td>
            </tr>
            <tr id="row-02">
              <th scope="row">KOBO-02 经典六十度锥 <span class="state-pill" id="badge-02" hidden>当前选定</span></th>
              <td class="mono">116 mm / 60°</td>
              <td class="mono">1.35 mm</td>
              <td class="mono">214 g</td>
              <td>中浅至中烘甜感均衡 · <span class="mono">2′18″</span></td>
              <td class="mono">¥368</td>
              <td><button type="button" class="order-btn" data-select="02">选定 02 款</button></td>
            </tr>
            <tr id="row-03">
              <th scope="row">KOBO-03 宽底平流杯 <span class="state-pill" id="badge-03" hidden>当前选定</span></th>
              <td class="mono">124 mm / 平底三孔</td>
              <td class="mono">0.95 mm</td>
              <td class="mono">242 g</td>
              <td>中深烘黑巧醇厚调 · <span class="mono">2′46″</span></td>
              <td class="mono">¥398</td>
              <td><button type="button" class="order-btn" data-select="03">选定 03 款</button></td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>
  </main>

  <footer>
    <span id="cart-status" class="mono" aria-live="polite">预定清单：KOBO-01 浅烘短锥杯（¥328 · 附赠 40 张无漂白锥形滤纸与蜂蜡木托养护膏）</span>
  </footer>

  <script>
    const CUP_DATA = {
      "01": {
        specTag: "Ø96mm · RIB 1.45mm · 168g",
        summary: "当前选型：<strong>KOBO-01 浅烘快流短锥</strong> · <span class='mono'>1.45 mm</span> 高导流肋快速排气，建议粉水比 <span class='mono'>1:16 / 92°C</span>，凸显柑橘与茉莉花香。",
        cart: "预定清单：KOBO-01 浅烘短锥杯（¥328 · 现货 48 小时内工坊发出）"
      },
      "02": {
        specTag: "Ø116mm · RIB 1.35mm · 214g",
        summary: "当前选型：<strong>KOBO-02 经典六十度锥</strong> · <span class='mono'>1.35 mm</span> 均衡螺旋肋，建议粉水比 <span class='mono'>1:15 / 90°C</span>，兼顾明亮果酸与焦糖甜感。",
        cart: "预定清单：KOBO-02 经典六十度锥（¥368 · 现货含北美黑胡桃木隔热托）"
      },
      "03": {
        specTag: "Ø124mm · RIB 0.95mm · 242g",
        summary: "当前选型：<strong>KOBO-03 宽底平流杯</strong> · <span class='mono'>0.95 mm</span> 缓流三孔平底几何，建议粉水比 <span class='mono'>1:14 / 87°C</span>，呈现黑巧与烘焙坚果醇厚度。",
        cart: "预定清单：KOBO-03 宽底平流杯（¥398 · 现货含三孔平底导流片）"
      }
    };

    function activateCup(id) {
      const cfg = CUP_DATA[id];
      if (!cfg) return;
      document.getElementById("photo-spec-tag").textContent = cfg.specTag;
      document.getElementById("cup-live-summary").innerHTML = cfg.summary;
      document.getElementById("cart-status").textContent = cfg.cart;
      document.querySelectorAll(".cup-btn").forEach((b) => {
        b.setAttribute("aria-pressed", String(b.dataset.cup === id));
      });
      ["01", "02", "03"].forEach((code) => {
        document.getElementById("row-" + code).classList.toggle("active-row", code === id);
        document.getElementById("badge-" + code).hidden = code !== id;
      });
    }

    document.querySelectorAll(".cup-btn").forEach((btn) => {
      btn.addEventListener("click", () => activateCup(btn.dataset.cup));
    });
    document.querySelectorAll(".order-btn").forEach((btn) => {
      btn.addEventListener("click", () => activateCup(btn.dataset.select));
    });
  </script>
</body>
</html>"""


# ==============================================================================
# CASE 2: Cloud GPU Selection Workbench (SCN-04 · functional-reading)
# ==============================================================================
CASE2_V0_HTML = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>云端 GPU 选型工具</title>
  <style>
    * { box-sizing: border-box; }
    body { margin: 0; font-family: sans-serif; background: #f1f5f9; color: #0f172a; }
    .big-hero { height: 560px; background: linear-gradient(120deg, #3b82f6, #9333ea); color: white; display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; padding: 40px; }
    .big-hero h1 { font-size: 24px; margin: 0 0 18px; }
    main { padding: 18px; max-width: 1360px; margin: 0 auto; }
    .gpu-cards { display: grid; grid-template-columns: repeat(3, 440px); gap: 18px; }
    .gpu-card { background: white; border: 1px solid #cbd5e1; border-radius: 16px; padding: 18px; box-shadow: 0 4px 12px rgba(0,0,0,0.06); }
    .gpu-card h2 { font-size: 18px; margin: 0 0 18px; }
    .gpu-card p { font-size: 15px; margin: 0 0 18px; }
  </style>
</head>
<body>
  <header class="big-hero">
    <h1>新一代智能算力云实例选型中心</h1>
    <p>赋能开发者高效对比云端显卡，轻松开启大模型训练与推理之旅</p>
  </header>
  <main>
    <div class="gpu-cards">
      <div class="gpu-card"><h2>RTX 4090 实例</h2><p>24GB 显存，按需价格每小时 2.4 元，适合个人轻量推理与生图实验。</p></div>
      <div class="gpu-card"><h2>L40S 实例</h2><p>48GB 显存，按需价格每小时 9.6 元，适合中等规模模型推理与渲染任务。</p></div>
      <div class="gpu-card"><h2>A100 80GB 实例</h2><p>80GB 显存，按需价格每小时 15.2 元，适合微调与批量离线推理。</p></div>
      <div class="gpu-card"><h2>H100 80GB SXM</h2><p>80GB 显存，按需价格每小时 23.5 元，适合高并发大模型在线生产服务。</p></div>
      <div class="gpu-card"><h2>H200 141GB 实例</h2><p>141GB 显存，按需价格每小时 29.8 元，适合超长上下文与 70B 单卡部署。</p></div>
      <div class="gpu-card"><h2>MI300X 192GB</h2><p>192GB 显存，按需价格每小时 26.0 元，适合超大参数模型单卡驻留推理。</p></div>
    </div>
  </main>
</body>
</html>"""


CASE2_V2_HTML = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>CloudGPU Bench — 云端 GPU 显存带宽、单价与百万词元成本实时对比台</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; }
    :root {
      --bg: #0a0f1a;
      --surface: #18253b;
      --header-bg: #273a59;
      --ink: #f1f5f9;
      --muted: #9eb0c7;
      --border: #334768;
      --accent: #38bdf8;
      --ok: #34d399;
      --warn: #fbbf24;
    }
    body {
      margin: 0;
      background-color: var(--bg);
      background-image: radial-gradient(circle at 82% 8%, rgba(56, 189, 248, 0.09), transparent 45%);
      color: var(--ink);
      font-family: "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif;
      line-height: 1.56;
      font-variant-numeric: tabular-nums;
      -webkit-font-smoothing: antialiased;
    }
    :where(a:any-link, button, select, input):focus-visible {
      outline: 3px solid var(--accent);
      outline-offset: 2px;
    }
    .mono {
      font-family: "JetBrains Mono", "Cascadia Mono", Consolas, ui-monospace, monospace;
      font-variant-numeric: tabular-nums;
    }
    header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      padding: 10px clamp(16px, 4vw, 56px);
      background: var(--surface);
      backdrop-filter: blur(8px);
      border-bottom: 1px solid var(--border);
    }
    .brand { font-weight: 800; font-size: 0.9rem; letter-spacing: 0.08em; text-transform: uppercase; }
    .meta-note { font-size: 0.82rem; color: var(--muted); }

    main { max-inline-size: 1360px; margin-inline: auto; padding: 14px clamp(16px, 4vw, 56px) 36px; }

    .workbench-top {
      display: grid;
      grid-template-columns: minmax(0, 1.15fr) minmax(0, 0.85fr);
      gap: clamp(18px, 2.6vw, 34px);
      align-items: center;
      margin-block-end: 12px;
    }
    .kicker {
      display: block;
      font-size: 0.75rem;
      font-weight: 700;
      letter-spacing: 0.12em;
      text-transform: uppercase;
      color: var(--accent);
      margin-block-end: 6px;
    }
    h1 {
      font-size: clamp(1.75rem, 1.3rem + 1.5vw, 2.45rem);
      font-weight: 800;
      line-height: 1.16;
      margin: 0 0 8px;
      letter-spacing: -0.024em;
    }
    .lead { margin: 0; color: var(--muted); max-inline-size: 64ch; font-size: 0.95rem; }

    figure.roofline-card {
      margin: 0;
      background: rgba(24, 37, 59, 0.28);
      border-top: 2px solid var(--accent);
      border-bottom: 1px solid var(--border);
      padding: 8px 10px 6px;
    }
    figure.roofline-card canvas {
      display: block;
      inline-size: 100%;
      block-size: auto;
    }
    figure.roofline-card figcaption {
      font-size: 0.78rem;
      color: var(--muted);
      margin-block-start: 6px;
    }

    .filter-bar {
      display: flex;
      flex-wrap: wrap;
      align-items: end;
      gap: 12px 18px;
      padding: 10px 0;
      border-block: 1px solid var(--border);
      margin-block-end: 12px;
    }
    .ctrl-group { display: flex; flex-direction: column; gap: 4px; }
    label { font-size: 0.82rem; font-weight: 600; color: var(--muted); }
    select {
      min-block-size: 38px;
      padding: 6px 12px;
      border: 1px solid #475569;
      background: var(--surface);
      color: var(--ink);
      font-size: 0.9rem;
    }
    .reset-btn {
      min-block-size: 38px;
      padding: 6px 14px;
      border: 1px solid var(--accent);
      background: var(--header-bg);
      color: var(--accent);
      font-weight: 700;
      cursor: pointer;
    }
    .summary-pill {
      margin-inline-start: auto;
      font-size: 0.88rem;
      font-weight: 700;
      color: var(--accent);
    }

    .table-section { margin-block-end: 24px; }
    .table-wrapper {
      overflow-x: auto;
      max-inline-size: 100%;
      container-type: inline-size;
      background: rgba(24, 37, 59, 0.28);
      border-top: 2px solid var(--accent);
      border-bottom: 1px solid var(--border);
    }
    table { width: 100%; border-collapse: separate; border-spacing: 0; font-size: 0.92rem; }
    caption { text-align: left; font-weight: 700; padding: 10px 12px 8px; color: var(--ink); }
    th, td { padding: 10px 12px; border-bottom: 1px solid var(--border); text-align: left; }
    thead { position: sticky; inset-block-start: 0; background: var(--header-bg); z-index: 1; }
    tbody th { position: sticky; inset-inline-start: 0; background: var(--surface); font-weight: 700; }
    .badge-ok {
      display: inline-block;
      padding: 2px 8px;
      border: 1px solid var(--ok);
      color: var(--ok);
      font-weight: 700;
      font-size: 0.82rem;
    }
    .badge-multi {
      display: inline-block;
      padding: 2px 8px;
      border: 1px solid var(--warn);
      color: var(--warn);
      font-weight: 700;
      font-size: 0.82rem;
    }

    @container (width < 620px) {
      table, caption, thead, tbody, tr, th, td { display: block; }
      caption { inline-size: 100%; }
      thead { display: none; }
      tr { padding: 10px 12px; border-bottom: 2px solid var(--border); }
      th, td { padding: 3px 0; border: none; }
      td:nth-child(2)::before { content: "显存容量："; font-weight: 600; color: var(--muted); }
      td:nth-child(3)::before { content: "显存带宽："; font-weight: 600; color: var(--muted); }
      td:nth-child(4)::before { content: "FP16 吞吐："; font-weight: 600; color: var(--muted); }
      td:nth-child(5)::before { content: "按需单价："; font-weight: 600; color: var(--muted); }
      td:nth-child(6)::before { content: "百万词元成本："; font-weight: 600; color: var(--muted); }
      td:nth-child(7)::before { content: "当前模型适配："; font-weight: 600; color: var(--muted); }
      td:nth-child(8)::before { content: "主力适用场景："; font-weight: 600; color: var(--muted); }
    }

    .guidance-band {
      display: grid;
      grid-template-columns: minmax(0, 1fr) minmax(260px, 0.78fr);
      gap: 32px;
      padding-block-start: 18px;
      border-top: 1px solid var(--border);
    }
    .guidance-band aside {
      background: transparent;
      border-top: 2px solid var(--accent);
      border-bottom: 1px solid var(--border);
      padding: 10px 0;
    }
    h2 { font-size: 1.25rem; letter-spacing: -0.015em; margin: 0 0 10px; }
    p { max-inline-size: 64ch; margin: 0 0 10px; font-size: 0.94rem; color: var(--muted); }
    dl { margin: 0; display: grid; grid-template-columns: auto 1fr; gap: 8px 16px; font-size: 0.9rem; }
    dt { color: var(--muted); }
    dd { margin: 0; font-weight: 700; color: var(--ink); }

    footer {
      padding: 18px clamp(16px, 4vw, 56px);
      background: var(--surface);
      border-top: 1px solid var(--border);
      font-size: 0.84rem;
      color: var(--muted);
    }
    @media (max-width: 860px) {
      .workbench-top, .guidance-band { grid-template-columns: 1fr; gap: 18px; }
      .summary-pill { margin-inline-start: 0; }
    }
  </style>
</head>
<body>
  <header>
    <span class="brand">CLOUDGPU BENCH · 算力实例工程选型台</span>
    <span class="meta-note mono">BENCHMARK: FP16 · BATCH=32 · KV-CACHE INCLUDED</span>
  </header>

  <main>
    <section class="workbench-top">
      <div>
        <span class="kicker mono" data-kicker>ROOFLINE COST &amp; VRAM MATRIX</span>
        <h1>云端 GPU 实例价格、显存带宽与推理性价比工作台</h1>
        <p class="lead">首屏直接按参数量与显存下限过滤主流云端实例，实时折算每百万 Token 综合成本，并用显式文字徽章标出「单卡直装」与「多卡张量并行」边界。</p>
      </div>
      <figure class="roofline-card" data-visual-anchor>
        <canvas id="roofline-canvas" width="520" height="148" aria-label="显存带宽与每百万词元推理成本散点对照图"></canvas>
        <figcaption class="mono">HBM 带宽 (TB/s) vs 百万词元成本 (¥/1M tok) 实时包络图</figcaption>
      </figure>
    </section>

    <section class="table-section" aria-label="交互筛选与实例对比矩阵">
      <div class="filter-bar">
        <div class="ctrl-group">
          <label for="model-size">目标部署模型规模（FP16 含 KV 缓存）</label>
          <select id="model-size">
            <option value="18">7B–8B 模型（需 ≥18 GB 显存）</option>
            <option value="42">14B–32B 模型（需 ≥42 GB 显存）</option>
            <option value="80" selected>70B–72B 模型（需 ≥80 GB 显存）</option>
            <option value="140">120B 长窗口模型（需 ≥140 GB 显存）</option>
          </select>
        </div>
        <div class="ctrl-group">
          <label for="min-vram">最低单卡显存过滤</label>
          <select id="min-vram">
            <option value="0" selected>显示全部 6 款实例</option>
            <option value="48">仅看 ≥ 48 GB</option>
            <option value="80">仅看 ≥ 80 GB</option>
            <option value="140">仅看 ≥ 140 GB</option>
          </select>
        </div>
        <div class="ctrl-group">
          <label for="sort-by">排序依据</label>
          <select id="sort-by">
            <option value="value" selected>百万词元性价比优先</option>
            <option value="price_asc">按小时单价从低到高</option>
            <option value="tps_desc">按吞吐速度从高到低</option>
          </select>
        </div>
        <button type="button" id="reset-filters" class="reset-btn">重置筛选</button>
        <div id="filter-live-status" class="summary-pill mono" aria-live="polite">
          当前显示 6 款实例 · 综合最优性价比：AMD-MI300X-192G
        </div>
      </div>

      <div tabindex="0" role="region" aria-labelledby="gpu-table-cap" class="table-wrapper">
        <table>
          <caption id="gpu-table-cap">主流云端 GPU 单卡规格、HBM 带宽与百万词元成本横评表</caption>
          <thead>
            <tr>
              <th scope="col">实例型号</th>
              <th scope="col">单卡显存</th>
              <th scope="col">显存带宽</th>
              <th scope="col">FP16 吞吐</th>
              <th scope="col">按需单价</th>
              <th scope="col">每百万词元成本</th>
              <th scope="col">当前模型适配状态</th>
              <th scope="col">主力适用场景</th>
            </tr>
          </thead>
          <tbody id="gpu-tbody"></tbody>
        </table>
      </div>
    </section>

    <section class="guidance-band">
      <div>
        <span class="kicker mono" data-kicker>MEMORY-BANDWIDTH ECONOMICS</span>
        <h2>为什么推理选型不能只看小时单价，还要看 HBM 显存带宽</h2>
        <p>自回归解码阶段受限于显存带宽（Memory-Bandwidth Bound）：每生成一个词元都必须将完整模型权重从显存搬运至张量核心。H200 与 MI300X 虽然单卡时租较高，但凭借 4.8–5.3 TB/s 带宽实现逾两倍并发吞吐，折算每百万词元实际成本反而显著低于多卡拼接方案。</p>
      </div>
      <aside aria-label="三条快速决策准则">
        <h2>三条快速选型准则</h2>
        <dl>
          <dt>8B 验证 / 生图实验</dt><dd class="mono">RTX 4090-24G (¥2.4/h)</dd>
          <dt>32B 生产 / 视觉多模态</dt><dd class="mono">NV-L40S-48G (PCIe 易扩)</dd>
          <dt>70B–120B 高并发在线</dt><dd class="mono">MI300X / H200 单卡驻留</dd>
        </dl>
      </aside>
    </section>
  </main>

  <footer class="mono">CloudGPU Bench v2 · 零外部依赖高对比本地工程选型台</footer>

  <script>
    const GPUS = [
      { name: "RTX 4090-24G", vram: 24, bwNum: 1.01, bw: "1.01 TB/s", tps: 620, price: 2.4, scene: "8B 轻量推理 / SDXL 生图实验" },
      { name: "NV-L40S-48G", vram: 48, bwNum: 0.86, bw: "864 GB/s", tps: 1180, price: 9.6, scene: "32B 生产服务 / 视觉渲染推理" },
      { name: "NV-A100-80G", vram: 80, bwNum: 2.04, bw: "2.04 TB/s", tps: 1640, price: 15.2, scene: "LoRA 微调 / 批量离线数据处理" },
      { name: "NV-H100-80G-SXM", vram: 80, bwNum: 3.35, bw: "3.35 TB/s", tps: 2840, price: 23.5, scene: "高并发在线 API / 分布式预训练" },
      { name: "HGX-H200-141G", vram: 141, bwNum: 4.80, bw: "4.80 TB/s", tps: 3920, price: 29.8, scene: "128K 超长上下文 / 大批次推理" },
      { name: "AMD-MI300X-192G", vram: 192, bwNum: 5.30, bw: "5.30 TB/s", tps: 4110, price: 26.0, scene: "70B–120B 超大模型单卡免切分驻留" }
    ];

    function drawRoofline(rows) {
      const cvs = document.getElementById("roofline-canvas");
      const ctx = cvs.getContext("2d");
      const W = cvs.width, H = cvs.height;
      ctx.fillStyle = "#0e1624";
      ctx.fillRect(0, 0, W, H);

      ctx.strokeStyle = "rgba(148, 163, 184, 0.2)";
      ctx.lineWidth = 1;
      for (let gx = 48; gx < W - 16; gx += 76) {
        ctx.beginPath(); ctx.moveTo(gx, 14); ctx.lineTo(gx, H - 24); ctx.stroke();
      }
      for (let gy = 22; gy < H - 22; gy += 32) {
        ctx.beginPath(); ctx.moveTo(42, gy); ctx.lineTo(W - 14, gy); ctx.stroke();
      }

      // Shaded efficiency band
      const grad = ctx.createLinearGradient(42, 16, W - 16, H - 24);
      grad.addColorStop(0, "rgba(56, 189, 248, 0.22)");
      grad.addColorStop(1, "rgba(52, 211, 153, 0.06)");
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.moveTo(42, H - 24);
      ctx.quadraticCurveTo(210, 40, W - 18, 22);
      ctx.lineTo(W - 18, H - 24);
      ctx.closePath();
      ctx.fill();

      rows.forEach((r, idx) => {
        const x = 48 + (r.bwNum / 5.6) * (W - 86);
        const y = H - 26 - Math.min(1, (5.0 - Math.min(4.8, r.costPerM)) / 3.8) * (H - 52);
        ctx.fillStyle = r.cardsNeeded === 1 ? "#34d399" : "#fbbf24";
        ctx.beginPath();
        ctx.arc(x, y, 5.2, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = "#e2e8f0";
        ctx.font = "11px Consolas, monospace";
        const dy = idx % 2 === 0 ? -7 : 12;
        ctx.fillText(r.name.replace("NV-", "").replace("AMD-", "").replace("HGX-", ""), Math.min(W - 104, x + 7), Math.max(14, Math.min(H - 8, y + dy)));
      });
    }

    function renderTable() {
      const reqVram = Number(document.getElementById("model-size").value);
      const minVram = Number(document.getElementById("min-vram").value);
      const sortBy = document.getElementById("sort-by").value;

      let rows = GPUS.filter((g) => g.vram >= minVram).map((g) => {
        const cardsNeeded = Math.ceil(reqVram / g.vram);
        const costPerM = ((g.price * cardsNeeded) / (g.tps * 3600)) * 1e6;
        return { ...g, cardsNeeded, costPerM };
      });

      if (sortBy === "price_asc") rows.sort((a, b) => a.price - b.price);
      else if (sortBy === "tps_desc") rows.sort((a, b) => b.tps - a.tps);
      else rows.sort((a, b) => a.costPerM - b.costPerM);

      const tbody = document.getElementById("gpu-tbody");
      tbody.innerHTML = rows.map((r) => {
        const fitText = r.cardsNeeded === 1
          ? `<span class="badge-ok">[单卡直装] 余 ${r.vram - reqVram} GB</span>`
          : `<span class="badge-multi">[需 ${r.cardsNeeded} 卡并行]</span>`;
        return `<tr>
          <th scope="row" class="mono">${r.name}</th>
          <td class="mono">${r.vram} GB</td>
          <td class="mono">${r.bw}</td>
          <td class="mono">${r.tps.toLocaleString()} tok/s</td>
          <td class="mono">¥${r.price.toFixed(1)} /h</td>
          <td class="mono">¥${r.costPerM.toFixed(2)} /1M</td>
          <td>${fitText}</td>
          <td>${r.scene}</td>
        </tr>`;
      }).join("");

      const best = rows[0] ? rows[0].name : "无匹配型号";
      document.getElementById("filter-live-status").textContent =
        `当前显示 ${rows.length} 款实例 · 综合最优性价比：${best}`;
      drawRoofline(rows);
    }

    ["model-size", "min-vram", "sort-by"].forEach((id) => {
      document.getElementById(id).addEventListener("change", renderTable);
    });
    document.getElementById("reset-filters").addEventListener("click", () => {
      document.getElementById("model-size").value = "80";
      document.getElementById("min-vram").value = "0";
      document.getElementById("sort-by").value = "value";
      renderTable();
    });
    renderTable();
  </script>
</body>
</html>"""


# ==============================================================================
# CASE 3: Modern Grid History & CJK Line-Measure Essay (SCN-02 · functional-reading)
# ==============================================================================
CASE3_V0_HTML = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>网格排版史科普</title>
  <style>
    * { box-sizing: border-box; }
    body { margin: 0; font-family: sans-serif; background: #f8fafc; color: #0f172a; line-height: 1.5; }
    main { padding: 16px; }
    .box { background: #ffffff; border: 1px solid #cbd5e1; border-radius: 16px; padding: 16px; margin-bottom: 16px; box-shadow: 0 4px 10px rgba(0,0,0,0.05); }
    h1 { font-size: 20px; margin: 0 0 16px; }
    h2 { font-size: 18px; margin: 0 0 16px; }
    p { width: 1360px; font-size: 16px; margin: 0 0 16px; }
  </style>
</head>
<body>
  <main>
    <div class="box">
      <h1>现代网格排版史与中英混排行长比例科普</h1>
      <p>从二十世纪初的现代主义印刷运动到今天的响应式网页设计，网格系统一直是组织视觉秩序的核心工具。然而许多网页直接把文字拉满整个 1440 像素宽屏幕，一行多达八九十个汉字，读者从行尾回到下一行行首时视线极易迷失串行。</p>
    </div>
    <div class="box">
      <h2>1928 年：新排印学与非对称构图</h2>
      <p>扬·奇肖尔德在《新排印学》中打破了古典居中对称的装饰边框，主张以清晰的功能层级、无衬线标题和主动留白引导阅读视线，使留白本身成为积极的构图元素而非剩余边角料。</p>
    </div>
    <div class="box">
      <h2>1961 年：瑞士国际主义模块网格</h2>
      <p>约瑟夫·米勒-布罗克曼将页面划分为严谨的栏宽与水槽模块，让正文、图片与图注既共享精确的纵向对齐轴，又允许大幅视觉图表跨越多个文字栏形成丰富的尺度对比。</p>
    </div>
    <div class="box">
      <h2>中英混排的黄金行宽区间</h2>
      <p>中文方块字密度高，每行宜控制在三十四至四十二个汉字左右，对应西文约六十至七十五个字符；同时行高建议保持在字号的 1.65 至 1.75 倍之间，为混排基线留出稳定的纵向轨道。</p>
    </div>
  </main>
</body>
</html>"""


CASE3_V2_HTML = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>从瑞士模数网格到流体屏显：现代排版史与中英混排行长比例考</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; }
    :root {
      --paper: #f6f2e9;
      --surface: #ebe4d6;
      --surface-hi: #fcfaf5;
      --ink: #141312;
      --muted: #524c44;
      --rule: #cbc1b0;
      --vermilion: #b91c1c;
    }
    body {
      margin: 0;
      background-color: var(--paper);
      background-image: radial-gradient(circle at 18% 10%, rgba(185, 28, 28, 0.045), transparent 46%);
      color: var(--ink);
      font-family: "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif;
      line-height: 1.72;
      -webkit-font-smoothing: antialiased;
    }
    :where(a:any-link, button, input):focus-visible {
      outline: 3px solid var(--vermilion);
      outline-offset: 3px;
    }
    img { display: block; max-inline-size: 100%; block-size: auto; }
    .mono {
      font-family: "JetBrains Mono", "Cascadia Mono", Consolas, ui-monospace, monospace;
      font-variant-numeric: tabular-nums;
    }

    header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      padding: 14px clamp(18px, 6vw, 88px);
      background: var(--surface-hi);
      border-bottom: 2px solid var(--ink);
    }
    .journal-id { font-weight: 800; letter-spacing: 0.1em; font-size: 0.84rem; text-transform: uppercase; }
    .issue-tag { font-size: 0.82rem; color: var(--vermilion); font-weight: 700; letter-spacing: 0.08em; }

    main { max-inline-size: 1320px; margin-inline: auto; padding: 36px clamp(18px, 6vw, 88px) 72px; }

    .article-shell {
      display: grid;
      grid-template-columns: 220px minmax(0, 1fr);
      gap: clamp(28px, 4vw, 60px);
      align-items: start;
    }
    nav.toc-rail {
      position: sticky;
      inset-block-start: 24px;
      border-top: 2px solid var(--vermilion);
      padding-block-start: 12px;
    }
    .toc-title { font-size: 0.76rem; letter-spacing: 0.12em; text-transform: uppercase; color: var(--muted); font-weight: 700; margin: 0 0 8px; }
    nav.toc-rail ol { margin: 0; padding-inline-start: 18px; font-size: 0.9rem; display: flex; flex-direction: column; gap: 4px; }
    nav.toc-rail a {
      display: inline-flex;
      align-items: center;
      min-block-size: 30px;
      color: var(--ink);
      text-decoration: none;
      font-weight: 600;
    }
    nav.toc-rail a:hover { color: var(--vermilion); }

    .essay-header { margin-block-end: 28px; }
    .kicker {
      color: var(--vermilion);
      font-weight: 700;
      font-size: 0.76rem;
      letter-spacing: 0.14em;
      text-transform: uppercase;
      display: block;
      margin-block-end: 8px;
    }
    h1 {
      font-family: "Songti SC", "Noto Serif SC", "Source Han Serif SC", Georgia, serif;
      font-size: clamp(2.1rem, 1.45rem + 2.1vw, 3.05rem);
      line-height: 1.16;
      letter-spacing: -0.024em;
      margin: 0 0 12px;
      max-inline-size: 23ch;
    }
    .standfirst {
      font-size: 1.04rem;
      color: var(--muted);
      max-inline-size: 62ch;
      margin: 0;
    }

    figure.archival-plate {
      margin: 0 0 56px;
      max-inline-size: 980px;
      background: var(--surface);
      border-top: 2px solid var(--vermilion);
      border-bottom: 1px solid var(--rule);
      padding-block-end: 10px;
    }
    figure.archival-plate img {
      inline-size: 100%;
      aspect-ratio: 16 / 9;
      max-block-size: 330px;
      object-fit: cover;
    }
    figcaption {
      font-size: 0.85rem;
      color: var(--muted);
      padding: 8px 12px 0;
      max-inline-size: 74ch;
    }

    section.chapter {
      margin-block-end: 64px;
      padding-block-start: 28px;
      border-top: 1px solid var(--rule);
    }
    h2 {
      font-family: "Songti SC", "Noto Serif SC", Georgia, serif;
      font-size: clamp(1.35rem, 1.1rem + 0.8vw, 1.75rem);
      line-height: 1.28;
      letter-spacing: -0.016em;
      margin: 0 0 10px;
    }
    p { max-inline-size: 65ch; margin: 0 0 12px; font-size: 1rem; }

    .measure-sandbox {
      max-inline-size: 960px;
      padding: 20px 22px;
      background: var(--surface);
      border-inline-start: 4px solid var(--vermilion);
      margin-block: 22px;
    }
    .sandbox-controls {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 14px;
      margin-block-end: 12px;
    }
    .sandbox-controls label { font-weight: 700; font-size: 0.92rem; }
    input[type="range"] { inline-size: min(280px, 100%); min-block-size: 34px; accent-color: var(--vermilion); cursor: pointer; }
    .measure-specimen-text {
      background: var(--surface-hi);
      padding: 16px 20px;
      border-bottom: 1px solid var(--rule);
      transition: max-inline-size 0.12s ease;
      max-inline-size: 660px;
    }
    .measure-badge { font-size: 0.88rem; font-weight: 700; color: var(--vermilion); }

    .table-wrapper { overflow-x: auto; max-inline-size: 940px; container-type: inline-size; margin-top: 18px; background: var(--surface-hi); border-top: 2px solid var(--ink); }
    table { width: 100%; border-collapse: separate; border-spacing: 0; font-size: 0.93rem; font-variant-numeric: tabular-nums; }
    caption { text-align: left; font-weight: 700; padding: 10px 12px 8px; }
    th, td { padding: 10px 12px; border-bottom: 1px solid var(--rule); text-align: left; }
    thead { position: sticky; inset-block-start: 0; background: var(--surface); }
    tbody th { position: sticky; inset-inline-start: 0; background: var(--surface-hi); font-weight: 700; }

    @container (width < 520px) {
      table, caption, thead, tbody, tr, th, td { display: block; }
      caption { inline-size: 100%; }
      thead { display: none; }
      tr { padding: 10px 12px; border-bottom: 1px solid var(--rule); }
      th, td { padding: 3px 0; border: none; }
      td:nth-child(2)::before { content: "推荐每行字数："; font-weight: 600; color: var(--muted); }
      td:nth-child(3)::before { content: "推荐 CSS 度量："; font-weight: 600; color: var(--muted); }
      td:nth-child(4)::before { content: "行高与段距比："; font-weight: 600; color: var(--muted); }
    }

    footer {
      padding: 24px clamp(18px, 6vw, 88px);
      background: var(--surface);
      border-top: 1px solid var(--rule);
      font-size: 0.86rem;
      color: var(--muted);
    }

    @media (max-width: 860px) {
      .article-shell { grid-template-columns: 1fr; gap: 22px; }
      nav.toc-rail { position: static; }
    }
  </style>
</head>
<body>
  <header>
    <span class="journal-id">TYPOGRAPHIA SINICA · 版面与阅读人因专论</span>
    <span class="issue-tag mono">ARCHIVAL MONOGRAPH NO. 07 · 1928–2026</span>
  </header>

  <main>
    <div class="article-shell">
      <nav class="toc-rail" aria-label="文章章节目录">
        <p class="toc-title mono">INDEX · 章节索引</p>
        <ol>
          <li><a href="#ch-1928">01 · 1928 主动留白革命</a></li>
          <li><a href="#ch-1961">02 · 1961 瑞士跨栏模数</a></li>
          <li><a href="#ch-measure">03 · 混排行宽交互实验</a></li>
        </ol>
      </nav>

      <article>
        <div class="essay-header">
          <span class="kicker mono" data-kicker>SWISS MODULAR GRID &amp; CJK SACCADE ERGONOMICS</span>
          <h1>现代网格排版史与中英混排行长比例：为什么好版面从不把文字塞满全屏</h1>
          <p class="standfirst">从扬·奇肖尔德的「主动留白」到米勒-布罗克曼的四栏模数母版，网格的使命从来不是给每段文字套上圆角卡片，而是用克制的阅读行宽与跨栏证据舞台引导人眼回扫。</p>
        </div>

        <figure class="archival-plate" data-visual-anchor>
          <picture>
            <source type="image/webp" srcset="/assets/generated/swiss_typography_archival.webp">
            <img src="/assets/generated/swiss_typography_archival.jpg" width="1376" height="768" fetchpriority="high" decoding="sync" alt="瑞士国际主义四栏朱红基线网格母版、纯棉活版印张与黄铜字规归档俯拍">
          </picture>
          <figcaption>图版 I（300g 纯棉无酸纸母版与黄铜排印尺）：窄栏承载连续论证，宽幅跨栏承载比例图谱与对照数据。</figcaption>
        </figure>

        <section id="ch-1928" class="chapter">
          <span class="kicker mono" data-kicker>CHAPTER 01 · ASYMMETRIC ACTIVE WHITESPACE</span>
          <h2>一、1928–1961：从装饰外框走向非对称结构对齐轨</h2>
          <p>二十世纪初以前，传统书籍普遍依赖居中对称轴与四周装饰花边维持版面稳定。1928 年扬·奇肖尔德在《新排印学》中证明：把留白主动推向版心外侧形成图底张力，无需任何多余方框即可建立锋利的信息层级。</p>
          <p id="ch-1961">1961 年约瑟夫·米勒-布罗克曼在《平面设计中的网格系统》中进一步确立跨栏模数法则：连续正文严格锁定在 60–70 西文字符（约 36–42 汉字）的单栏舒适带内，而历史图版与工程表格则跨越两至四栏展开，形成「窄正文、宽证据」的空间节奏。</p>
        </section>

        <section id="ch-measure" class="chapter" style="margin-block-end: 24px;">
          <span class="kicker mono" data-kicker>CHAPTER 02 · INTERACTIVE CJK MEASURE SPECIMEN</span>
          <h2>二、中英混排的眼球回扫极限与实时行宽标尺</h2>
          <p>阅读时眼球依靠「凝视—扫视」跳跃推进。当单行超过 50 个汉字（约 820px 以上）时，视线从行尾折返下一行行首的俯角过小，极易串行漏读；若压入过窄卡片列又会频繁打断中英术语词组。</p>

          <div class="measure-sandbox" role="region" aria-labelledby="ruler-heading">
            <div class="sandbox-controls">
              <label id="ruler-heading" for="measure-slider">拖动标尺实测行宽：</label>
              <input id="measure-slider" type="range" min="320" max="920" step="20" value="660">
              <span id="measure-readout" class="measure-badge mono" aria-live="polite">660 px · 约 39 汉字（黄金舒适阅读带）</span>
            </div>
            <p id="specimen-para" class="measure-specimen-text">
              在现代高分屏环境下，中文方块字与 Latin 排印术语（如 Modular Grid、x-height 与 Baseline）混排时，将行宽锁定在 620px 至 720px（即 CSS <code class="mono">60ch–70ch</code>），配合 1.68–1.75 的无单位行高，能够兼顾语义连贯性与长文阅读耐力。
            </p>
          </div>

          <div tabindex="0" role="region" aria-labelledby="cjk-table-cap" class="table-wrapper">
            <table>
              <caption id="cjk-table-cap">中英混排不同内容角色的行宽与行高模数速查表</caption>
              <thead>
                <tr>
                  <th scope="col">内容角色</th>
                  <th scope="col">推荐每行字数</th>
                  <th scope="col">推荐 CSS 度量</th>
                  <th scope="col">行高与节间距比例</th>
                </tr>
              </thead>
              <tbody>
                <tr><th scope="row">沉浸长文正文</th><td class="mono">34–42 汉字 (60–72 ch)</td><td class="mono">max-inline-size: 65ch</td><td class="mono">line-height 1.72 · 段距 0.8em</td></tr>
                <tr><th scope="row">目录边栏与图注</th><td class="mono">18–26 汉字 (32–45 ch)</td><td class="mono">220px – 340px</td><td class="mono">line-height 1.55 · 紧贴主图 8px</td></tr>
                <tr><th scope="row">跨栏图版与表格</th><td class="mono">按列对齐不折断数值</td><td class="mono">920px – 1040px</td><td class="mono">章节间距 ≥ 组内间距 3.5 倍</td></tr>
              </tbody>
            </table>
          </div>
        </section>
      </article>
    </div>
  </main>

  <footer class="mono">TYPOGRAPHIA SINICA · 瑞士网格史与中英混排可读性科普专论</footer>

  <script>
    const slider = document.getElementById("measure-slider");
    const specimen = document.getElementById("specimen-para");
    const readout = document.getElementById("measure-readout");

    slider.addEventListener("input", () => {
      const w = Number(slider.value);
      specimen.style.maxInlineSize = w + "px";
      const estChars = Math.round(w / 16.8);
      let verdict = "（黄金舒适阅读带）";
      if (w < 460) verdict = "（过窄：术语词组频繁断行）";
      else if (w > 780) verdict = "（过宽：换行回扫易串行）";
      readout.textContent = `${w} px · 约 ${estChars} 汉字 ${verdict}`;
    });
  </script>
</body>
</html>"""


# ==============================================================================
# CASE 4: Titanium Field Recorder Launch (SCN-09 · video-motion)
# ==============================================================================
CASE4_V0_HTML = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>新款便携录音机发布页</title>
  <style>
    * { box-sizing: border-box; }
    body { margin: 0; font-family: sans-serif; background: #f8fafc; color: #0f172a; }
    .banner { height: 830px; background: linear-gradient(135deg, #6366f1, #ec4899); color: #fff; padding: 56px; border-radius: 0 0 28px 28px; }
    .banner h1 { font-size: 22px; margin: 0 0 18px; }
    main { padding: 20px; max-width: 1380px; margin: 0 auto; }
    .row { display: grid; grid-template-columns: repeat(3, 435px); gap: 20px; margin-bottom: 20px; }
    .card { background: #fff; border: 1px solid #cbd5e1; border-radius: 18px; padding: 20px; box-shadow: 0 6px 16px rgba(0,0,0,0.06); }
    .card h2 { font-size: 18px; margin: 0 0 18px; }
    .card p { font-size: 15px; margin: 0 0 18px; }
  </style>
</head>
<body>
  <div class="banner">
    <h1>全新钛金属便携录音机震撼发布</h1>
    <p>专业级双麦克风与智能降噪算法，满足户外采访与音乐录制需求。</p>
  </div>
  <main>
    <div class="row">
      <div class="card"><h2>双麦克风结构</h2><p>高灵敏度镀金电容音头，捕捉丰富声音细节。</p></div>
      <div class="card"><h2>动态降噪波形</h2><p>内置实时降噪芯片，自动过滤风噪与环境杂音。</p></div>
      <div class="card"><h2>实录样音试听</h2><p>点击播放样音（静态占位卡片，无真实波形与试听交互）。</p></div>
    </div>
  </main>
</body>
</html>"""


CASE4_V2_HTML = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>AETHER M1 — 五级钛金属便携声学录音机三幕发布专题</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; }
    :root {
      --bg: #090b10;
      --surface: #1b2233;
      --surface-hi: #2d3852;
      --ink: #f5f3ef;
      --muted: #aab2c4;
      --rule: #313a50;
      --amber: #f59e0b;
      --amber-fg: #111318;
      --cyan: #38bdf8;
    }
    body {
      margin: 0;
      background-color: var(--bg);
      background-image: radial-gradient(circle at 75% 12%, rgba(245, 158, 11, 0.10), transparent 48%);
      color: var(--ink);
      font-family: "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif;
      line-height: 1.64;
      -webkit-font-smoothing: antialiased;
    }
    :where(a:any-link, button):focus-visible {
      outline: 3px solid var(--amber);
      outline-offset: 2px;
    }
    img, canvas { display: block; max-inline-size: 100%; block-size: auto; }
    .mono {
      font-family: "JetBrains Mono", "Cascadia Mono", Consolas, ui-monospace, monospace;
      font-variant-numeric: tabular-nums;
    }

    header {
      position: sticky;
      inset-block-start: 0;
      z-index: 20;
      background: var(--surface);
      backdrop-filter: blur(8px);
      border-bottom: 1px solid var(--rule);
      padding: 10px clamp(16px, 4.5vw, 64px);
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
    }
    .brand { font-weight: 800; letter-spacing: 0.1em; font-size: 0.86rem; text-transform: uppercase; }
    .director-bar { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
    .ctrl-btn {
      min-block-size: 34px;
      padding: 5px 12px;
      background: var(--surface-hi);
      color: var(--ink);
      border: 1px solid #3f485e;
      font-size: 0.82rem;
      font-weight: 600;
      cursor: pointer;
    }
    .ctrl-btn[aria-pressed="true"] {
      border-color: var(--amber);
      color: var(--amber);
    }

    main { max-inline-size: 1300px; margin-inline: auto; padding: 28px clamp(16px, 4.5vw, 64px) 84px; }

    .kicker {
      display: block;
      font-size: 0.75rem;
      font-weight: 700;
      letter-spacing: 0.13em;
      text-transform: uppercase;
      color: var(--amber);
      margin-block-end: 8px;
    }
    .act-hero {
      display: grid;
      grid-template-columns: minmax(0, 0.96fr) minmax(0, 1.14fr);
      gap: clamp(24px, 4vw, 52px);
      align-items: center;
      min-block-size: min(740px, 82dvh);
      padding-block: 16px 52px;
      border-bottom: 1px solid var(--rule);
      margin-block-end: 72px;
    }
    h1 {
      font-size: clamp(2.2rem, 1.5rem + 2.4vw, 3.45rem);
      font-weight: 800;
      line-height: 1.09;
      letter-spacing: -0.028em;
      margin: 0 0 12px;
    }
    .lead { font-size: 1.02rem; color: var(--muted); max-inline-size: 54ch; margin: 0 0 18px; }
    .hero-metrics {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 14px;
      padding-block-start: 14px;
      border-top: 1px solid var(--rule);
    }
    .hero-metrics strong { display: block; font-size: 1.25rem; color: var(--amber); }
    .hero-metrics span { font-size: 0.8rem; color: var(--muted); }
    .hero-fft-strip {
      margin-block-start: 14px;
      padding-block-start: 10px;
      border-top: 1px solid var(--rule);
    }

    figure.cinema-frame {
      margin: 0;
      background: rgba(27, 34, 51, 0.28);
      border-top: 2px solid var(--amber);
      border-bottom: 1px solid var(--rule);
      padding-block-end: 10px;
    }
    figure.cinema-frame img {
      inline-size: 100%;
      aspect-ratio: 16 / 9;
      max-block-size: 400px;
      object-fit: cover;
      filter: contrast(1.06) brightness(1.04);
    }
    figcaption {
      font-size: 0.82rem;
      color: var(--muted);
      padding: 8px 12px 0;
    }

    .act-band {
      display: grid;
      grid-template-columns: minmax(0, 0.92fr) minmax(0, 1.08fr);
      gap: clamp(24px, 4vw, 52px);
      align-items: center;
      padding-block: 24px 56px;
      border-bottom: 1px solid var(--rule);
      margin-block-end: 64px;
      transition: transform 260ms ease, opacity 260ms ease;
    }
    .act-console-band {
      display: block;
      padding-block: 16px 56px;
      border-bottom: 1px solid var(--rule);
      margin-block-end: 64px;
      transition: transform 260ms ease, opacity 260ms ease;
    }
    h2 {
      font-size: clamp(1.45rem, 1.15rem + 1.1vw, 2.05rem);
      line-height: 1.18;
      letter-spacing: -0.02em;
      margin: 0 0 10px;
    }
    p { max-inline-size: 62ch; margin: 0 0 12px; color: var(--muted); }

    @keyframes stageReveal {
      from { transform: translate3d(0, 20px, 0); opacity: 0.82; }
      to { transform: translate3d(0, 0, 0); opacity: 1; }
    }
    @supports ((animation-timeline: view()) and (animation-range: 0% 100%)) {
      .act-band, .act-console-band {
        animation: stageReveal linear both;
        animation-timeline: view();
        animation-range: entry 8% cover 34%;
      }
    }

    .audition-deck {
      margin-block-start: 18px;
      background: rgba(27, 34, 51, 0.28);
      border-top: 2px solid var(--amber);
      border-bottom: 1px solid var(--rule);
      padding: 16px 18px;
    }
    .deck-toolbar {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
      margin-block-end: 12px;
    }
    .audition-primary {
      min-block-size: 38px;
      padding: 7px 16px;
      background: var(--amber);
      color: var(--amber-fg);
      border: none;
      font-weight: 800;
      font-size: 0.88rem;
      cursor: pointer;
    }
    .audition-caption {
      margin-block-start: 10px;
      padding: 8px 12px;
      background: transparent;
      border-inline-start: 3px solid var(--cyan);
      font-size: 0.86rem;
      color: var(--ink);
    }

    .table-wrapper { overflow-x: auto; max-inline-size: 100%; container-type: inline-size; background: rgba(27, 34, 51, 0.28); border-top: 2px solid var(--ink); border-bottom: 1px solid var(--rule); }
    table { width: 100%; border-collapse: separate; border-spacing: 0; font-size: 0.92rem; font-variant-numeric: tabular-nums; }
    caption { text-align: left; font-weight: 700; padding: 10px 12px 8px; }
    th, td { padding: 10px 12px; border-bottom: 1px solid var(--rule); text-align: left; }
    thead { position: sticky; inset-block-start: 0; background: var(--surface-hi); }
    tbody th { position: sticky; inset-inline-start: 0; background: var(--surface); font-weight: 700; }

    @container (width < 560px) {
      table, caption, thead, tbody, tr, th, td { display: block; }
      caption { inline-size: 100%; }
      thead { display: none; }
      tr { padding: 10px 12px; border-bottom: 1px solid var(--rule); }
      th, td { padding: 3px 0; border: none; }
      td:nth-child(2)::before { content: "AETHER M1 指标："; font-weight: 600; color: var(--muted); }
      td:nth-child(3)::before { content: "传统 24-bit 录音笔："; font-weight: 600; color: var(--muted); }
      td:nth-child(4)::before { content: "户外实录收益："; font-weight: 600; color: var(--muted); }
    }

    @media (prefers-reduced-motion: reduce) {
      .act-band, .act-console-band { animation: none; transition: none; transform: none; opacity: 1; }
    }

    footer {
      padding: 20px clamp(16px, 4.5vw, 64px);
      background: var(--surface);
      border-top: 1px solid var(--rule);
      font-size: 0.84rem;
      color: var(--muted);
    }

    @media (max-width: 860px) {
      .act-hero, .act-band, .hero-metrics { grid-template-columns: 1fr; gap: 20px; }
    }
  </style>
</head>
<body data-motion-stage data-active-act="act-1" data-progress="0.00">
  <header>
    <span class="brand">AETHER ACOUSTICS · M1 钛金属声学发布台</span>
    <nav class="director-bar" aria-label="三幕章节跳转与动效控制">
      <button type="button" class="ctrl-btn" data-act-target="act-1" aria-pressed="true">第一幕 · 钛壳机身</button>
      <button type="button" class="ctrl-btn" data-act-target="act-2" aria-pressed="false">第二幕 · 双麦振膜</button>
      <button type="button" class="ctrl-btn" data-act-target="act-3" aria-pressed="false">第三幕 · 降噪与试听</button>
      <button type="button" id="motion-toggle" class="ctrl-btn" data-motion-toggle aria-pressed="false">暂停动态波形</button>
    </nav>
  </header>

  <main>
    <section id="act-1" class="act-hero" data-act="1">
      <div>
        <span class="kicker mono" data-kicker>LAUNCH MONOGRAPH · <span id="stage-readout" data-stage-readout>ACT 01 / 03 · 0%</span></span>
        <h1>五轴切削五级钛金属，把录音棚声学塞进掌心</h1>
        <p class="lead">AETHER M1 采用一体成型 TC4 钛合金抗风振腔体与双 ADC 32-bit 浮点架构，随页面滚动依次拆解正交双电容音头、自适应波束降噪包络与实录对比试听。</p>
        <div class="hero-metrics" aria-label="核心声学指标">
          <div><strong class="mono">138 dB SPL</strong><span>无削波最大声压级</span></div>
          <div><strong class="mono">-127 dBu</strong><span>超低等效输入底噪</span></div>
          <div><strong class="mono">32-bit Float</strong><span>双 ADC 免增益防爆音</span></div>
        </div>
        <div class="hero-fft-strip" data-visual-anchor>
          <canvas id="hero-fft" width="540" height="96" aria-label="20Hz-20kHz 钛金属双振膜频响与 32-bit 浮点动态频谱仪"></canvas>
        </div>
      </div>

      <figure class="cinema-frame" data-visual-anchor>
        <picture>
          <source type="image/webp" srcset="/assets/generated/aether_recorder_cinema_wide.webp">
          <img src="/assets/generated/aether_recorder_cinema_wide.jpg" width="1376" height="768" fetchpriority="high" decoding="sync" alt="AETHER M1 五轴切削钛金属便携录音机双声学网罩舞台宽幅实拍">
        </picture>
        <figcaption class="mono">ACT I · CNC TC4 TITANIUM UNIBODY &amp; 90° X/Y STEREO GRILLE (默认静音，由用户主动触发试听)</figcaption>
      </figure>
    </section>

    <section id="act-2" class="act-band" data-act="2">
      <div>
        <span class="kicker mono" data-kicker>ACT 02 · DUAL 6μm GOLD-SPUTTERED CAPSULES</span>
        <h2>第二幕：双 14mm 镀金振膜与声学迷宫抗风腔</h2>
        <p>两枚配对误差小于 ±0.3 dB 的 6 微米真空溅射镀金聚酯振膜呈 90° X/Y 正交排列，消除离轴相位抵消；钛金属蜂窝护网下方内嵌双层声学阻尼迷宫，在未开启算法前即物理衰减 14 dB 户外阵风低频冲击。</p>
      </div>
      <figure class="cinema-frame" data-visual-anchor>
        <picture>
          <source type="image/webp" srcset="/assets/generated/aether_capsule_macro.webp">
          <img src="/assets/generated/aether_capsule_macro.jpg" width="1200" height="896" loading="lazy" decoding="async" alt="6微米镀金电容麦克风振膜与精密车削钛金属压环微距特写" style="aspect-ratio: 4/3; max-block-size: 340px;">
        </picture>
        <figcaption class="mono">ACT II · 6μm GOLD MYLAR DIAPHRAGM · MATCHED PAIR ±0.3 dB</figcaption>
      </figure>
    </section>

    <section id="act-3" class="act-console-band" data-act="3">
      <div>
        <span class="kicker mono" data-kicker>ACT 03 · ADAPTIVE BEAMFORMING &amp; LIVE AUDITION</span>
        <h2>第三幕：实时双麦差分降噪波形与样音 A/B 试听台</h2>
        <p>副麦实时采样环境散射噪声场，FPGA 在 0.8 毫秒延迟内剥离稳态风噪与空调底噪，完整保留 80Hz–18kHz 人声泛音细节。下方宽幅声学控制台支持切换波形包络与主动触发合成样音对比。</p>
      </div>

      <div class="audition-deck" data-visual-anchor>
        <div class="deck-toolbar" role="group" aria-label="降噪模式与样音试听控制">
          <button type="button" class="ctrl-btn" data-denoise-mode="raw" aria-pressed="false">原始街头环境 (-18 dBFS 底噪)</button>
          <button type="button" class="ctrl-btn" data-denoise-mode="clean" aria-pressed="true">双麦自适应降噪 (-64 dBFS 纯净)</button>
          <button type="button" id="audition-btn" class="audition-primary">点击试听样音对比 (默认静音)</button>
        </div>
        <canvas id="wave-stage" data-motion-canvas width="980" height="236" aria-label="双通道实时声学波形与本底噪声电平画布"></canvas>
        <div id="audition-caption" class="audition-caption mono" aria-live="polite">
          [当前模式：双麦自适应降噪] 实测底噪 -64.2 dBFS · 人声基频与泛音清晰锁定，未启用自动外放。
        </div>
      </div>
    </section>

    <section aria-label="声学工程规格对照">
      <span class="kicker mono" data-kicker>ENGINEERING COMPARISON</span>
      <h2>旗舰便携声学规格对照表</h2>
      <div tabindex="0" role="region" aria-labelledby="rec-table-cap" class="table-wrapper">
        <table>
          <caption id="rec-table-cap">AETHER M1 与常规 24-bit 塑料壳录音笔实测指标横评</caption>
          <thead>
            <tr>
              <th scope="col">核心声学维度</th>
              <th scope="col">AETHER M1 (五级钛)</th>
              <th scope="col">常规 24-bit 便携机</th>
              <th scope="col">复杂现场实录收益</th>
            </tr>
          </thead>
          <tbody>
            <tr><th scope="row">模数转换动态范围</th><td class="mono">双 ADC 32-bit Float (142 dB)</td><td class="mono">单 ADC 24-bit (106 dB)</td><td>突发雷鸣/鼓点零削波失真，后期无损拉回电平</td></tr>
            <tr><th scope="row">腔体握持振动抑制</th><td class="mono">TC4 钛合金悬浮减震架</td><td class="mono">ABS 塑料直连外壳</td><td>手持移动采访降低 19 dB 手指摩擦低频隆隆声</td></tr>
            <tr><th scope="row">双麦波束风噪抑制</th><td class="mono">0.8 ms FPGA 相干抵消</td><td class="mono">固定高通滤波切低频</td><td>消除风噪同时不损伤男低音与原声吉他胸腔共鸣</td></tr>
          </tbody>
        </table>
      </div>
    </section>
  </main>

  <footer class="mono">AETHER ACOUSTICS M1 · 遵循无未静音自动播放与减弱动态等价规范</footer>

  <script>
    (() => {
      const body = document.body;
      const readout = document.getElementById("stage-readout");
      const wave = document.getElementById("wave-stage");
      const ctx = wave.getContext("2d");
      const toggleBtn = document.getElementById("motion-toggle");
      const actBtns = Array.from(document.querySelectorAll("[data-act-target]"));
      const modeBtns = Array.from(document.querySelectorAll("[data-denoise-mode]"));
      const auditionBtn = document.getElementById("audition-btn");
      const auditionCap = document.getElementById("audition-caption");

      let paused = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      let denoiseMode = "clean";
      let phase = 0.5;
      let scrollRatio = 0.0;
      let audioCtx = null;

      function drawWave() {
        const W = wave.width, H = wave.height;
        ctx.fillStyle = "#0d1017";
        ctx.fillRect(0, 0, W, H);

        // Reticle grid
        ctx.strokeStyle = "rgba(148, 163, 184, 0.16)";
        ctx.lineWidth = 1;
        for (let gx = 40; gx < W; gx += 64) {
          ctx.beginPath(); ctx.moveTo(gx, 0); ctx.lineTo(gx, H); ctx.stroke();
        }
        for (let gy = 30; gy < H; gy += 45) {
          ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(W, gy); ctx.stroke();
        }

        // Background raw wind/street noise floor envelope
        const noiseAmp = denoiseMode === "raw" ? 46 : 7;
        ctx.strokeStyle = denoiseMode === "raw" ? "rgba(248, 113, 113, 0.72)" : "rgba(56, 189, 248, 0.34)";
        ctx.lineWidth = 1.4;
        ctx.beginPath();
        for (let x = 12; x < W - 12; x += 3) {
          const t = x / W;
          const n = Math.sin(t * 67 + phase * 1.9) * Math.cos(t * 41 - phase * 1.3) * noiseAmp;
          const y = H * 0.5 + n;
          if (x === 12) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();

        // Primary coherent vocal/instrument harmonic wave
        ctx.strokeStyle = "#f59e0b";
        ctx.lineWidth = 2.6;
        ctx.beginPath();
        for (let x = 12; x < W - 12; x += 3) {
          const t = x / W;
          const env = Math.sin(t * Math.PI) * (0.55 + 0.35 * scrollRatio);
          const sig = (Math.sin(t * 24 + phase) + 0.42 * Math.sin(t * 48 - phase * 0.6)) * (H * 0.28) * env;
          const y = H * 0.5 + sig;
          if (x === 12) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();

        ctx.fillStyle = "#e2e8f0";
        ctx.font = "11px Consolas, monospace";
        ctx.fillText(denoiseMode === "clean" ? "FPGA BEAMFORMING ON · NOISE FLOOR -64.2 dBFS" : "RAW OMNI INPUT · WIND NOISE -18.4 dBFS", 16, 22);
      }

      function applyActState(act, pct) {
        body.setAttribute("data-active-act", act);
        body.setAttribute("data-progress", (pct / 100).toFixed(2));
        const label = act === "act-1" ? "ACT 01 / 03" : act === "act-2" ? "ACT 02 / 03" : "ACT 03 / 03";
        readout.textContent = `${label} · ${pct}%`;
        actBtns.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.actTarget === act)));
      }

      function syncScroll() {
        const maxS = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
        scrollRatio = Math.min(1, Math.max(0, window.scrollY / maxS));
        const a2Top = document.getElementById("act-2").getBoundingClientRect().top;
        const a3Top = document.getElementById("act-3").getBoundingClientRect().top;
        const triggerY = window.innerHeight * 0.58;
        const act = a3Top <= triggerY || scrollRatio >= 0.62 ? "act-3" : a2Top <= triggerY || scrollRatio >= 0.28 ? "act-2" : "act-1";
        applyActState(act, Math.round(scrollRatio * 100));
        phase += 0.32;
        drawWave();
      }

      window.addEventListener("scroll", syncScroll, { passive: true });

      actBtns.forEach((btn) => {
        btn.addEventListener("click", () => {
          const id = btn.dataset.actTarget;
          const sec = document.getElementById(id);
          if (sec) sec.scrollIntoView({ behavior: "instant", block: "start" });
          scrollRatio = id === "act-3" ? 0.88 : id === "act-2" ? 0.48 : 0.0;
          applyActState(id, Math.round(scrollRatio * 100));
          phase += 0.75;
          drawWave();
        });
      });

      modeBtns.forEach((btn) => {
        btn.addEventListener("click", () => {
          denoiseMode = btn.dataset.denoiseMode;
          modeBtns.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
          auditionCap.textContent = denoiseMode === "clean"
            ? "[当前模式：双麦自适应降噪] 实测底噪 -64.2 dBFS · 户外低频风噪已剥离，人声泛音完整保留。"
            : "[当前模式：原始街头环境] 实测底噪 -18.4 dBFS · 含阵风冲击包络，用于 A/B 对照降噪前原始拾音。";
          phase += 0.45;
          drawWave();
        });
      });

      toggleBtn.addEventListener("click", () => {
        paused = !paused;
        toggleBtn.setAttribute("aria-pressed", String(paused));
        toggleBtn.textContent = paused ? "恢复动态波形" : "暂停动态波形";
      });

      auditionBtn.addEventListener("click", () => {
        try {
          const AC = window.AudioContext || window.webkitAudioContext;
          if (AC) {
            if (!audioCtx) audioCtx = new AC();
            const now = audioCtx.currentTime;
            const osc = audioCtx.createOscillator();
            const gain = audioCtx.createGain();
            osc.type = "triangle";
            osc.frequency.setValueAtTime(denoiseMode === "clean" ? 440 : 196, now);
            gain.gain.setValueAtTime(0.04, now);
            gain.gain.exponentialRampToValueAtTime(0.0008, now + 0.35);
            osc.connect(gain).connect(audioCtx.destination);
            osc.start(now);
            osc.stop(now + 0.36);
          }
        } catch (_) {}
        auditionCap.textContent = denoiseMode === "clean"
          ? "[样音试听已触发 · 纯净降噪轨] 440Hz 清亮谐波演示已播放（峰值 -6.0 dBFS，底噪 -64.2 dBFS）。"
          : "[样音试听已触发 · 原始风噪轨] 低频环境底噪对比演示已播放（底噪 -18.4 dBFS）。";
      });

      const heroFft = document.getElementById("hero-fft");
      if (heroFft) {
        const hc = heroFft.getContext("2d");
        const HW = heroFft.width, HH = heroFft.height;
        hc.fillStyle = "#0e131f";
        hc.fillRect(0, 0, HW, HH);
        hc.strokeStyle = "rgba(148, 163, 184, 0.22)";
        hc.lineWidth = 1;
        for (let x = 8; x < HW; x += 12) { hc.beginPath(); hc.moveTo(x, 0); hc.lineTo(x, HH); hc.stroke(); }
        for (let y = 10; y < HH; y += 12) { hc.beginPath(); hc.moveTo(0, y); hc.lineTo(HW, y); hc.stroke(); }
        for (let i = 0; i < 64; i++) {
          const bx = 10 + i * 8.1;
          const norm = 0.28 + 0.56 * Math.pow(Math.sin((i / 63) * Math.PI), 0.72) + 0.12 * Math.sin(i * 1.7);
          const bh = Math.round(norm * (HH - 24));
          hc.fillStyle = i % 5 === 0 ? "#f59e0b" : "#38bdf8";
          hc.fillRect(bx, HH - 12 - bh, 5, bh);
          hc.fillStyle = "#fef3c7";
          hc.fillRect(bx, HH - 15 - bh, 5, 2);
        }
        hc.fillStyle = "#e2e8f0";
        hc.font = "10px Consolas, monospace";
        hc.fillText("20Hz–20kHz MATCHED CAPSULE FFT · ±0.3dB CALIBRATION", 12, 14);
      }

      drawWave();
      let ticks = 0;
      function animate() {
        if (!paused && ticks < 24) {
          phase += 0.055;
          drawWave();
          ticks++;
          requestAnimationFrame(animate);
        }
      }
      if (!paused) requestAnimationFrame(animate);
    })();
  </script>
</body>
</html>"""


# ==============================================================================
# CASE 5: 3D Modular Synthesizer Inspector (SCN-10 · realtime-spatial)
# ==============================================================================
CASE5_V0_HTML = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>桌面模块化合成器展示</title>
  <style>
    * { box-sizing: border-box; }
    body { margin: 0; font-family: sans-serif; background: #f1f5f9; color: #0f172a; }
    .top-banner { height: 780px; background: linear-gradient(135deg, #6366f1, #a855f7); color: #fff; padding: 48px; text-align: center; }
    .top-banner h1 { font-size: 22px; margin: 0 0 20px; }
    main { padding: 20px; max-width: 1380px; margin: 0 auto; }
    .grid { display: grid; grid-template-columns: repeat(3, 440px); gap: 20px; }
    .card { background: #fff; border: 1px solid #cbd5e1; border-radius: 16px; padding: 20px; box-shadow: 0 4px 12px rgba(0,0,0,0.06); }
    .card h2 { font-size: 18px; margin: 0 0 18px; }
    .card p { font-size: 15px; margin: 0 0 18px; }
  </style>
</head>
<body>
  <div class="top-banner">
    <h1>桌面模块化合成器结构展示页</h1>
    <p>全铝合金外壳、黄铜旋钮与专业模拟电路板打造纯正模拟之声</p>
    <svg width="520" height="360" viewBox="0 0 520 360"><rect width="520" height="360" fill="rgba(255,255,255,0.2)" rx="18"/></svg>
  </div>
  <main>
    <div class="grid">
      <div class="card"><h2>铝合金外壳</h2><p>一体成型机身，坚固耐用，散热优异。</p></div>
      <div class="card"><h2>精密旋钮</h2><p>金属滚花手感顺滑，调节滤波频率更精准。</p></div>
      <div class="card"><h2>模拟电路板</h2><p>高品质四层电路板设计，声音温暖厚实。</p></div>
    </div>
  </main>
</body>
</html>"""


CASE5_V2_HTML = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>MONOLITH-04 — 桌面半模块化模拟合成器实时 3D 结构检视台</title>
  <script type="importmap">
    {
      "imports": {
        "three": "/node_modules/three/build/three.module.js"
      }
    }
  </script>
  <style>
    *, *::before, *::after { box-sizing: border-box; }
    :root {
      --bg: #0a0e17;
      --surface: #1d2b44;
      --surface-hi: #30466e;
      --ink: #f1f5f9;
      --muted: #9fb1c9;
      --rule: #324667;
      --copper: #f59e0b;
      --copper-fg: #111318;
      --cyan: #38bdf8;
    }
    body {
      margin: 0;
      background-color: var(--bg);
      background-image: radial-gradient(circle at 28% 16%, rgba(56, 189, 248, 0.08), transparent 48%);
      color: var(--ink);
      font-family: "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif;
      line-height: 1.62;
      -webkit-font-smoothing: antialiased;
    }
    :where(a:any-link, button, input):focus-visible {
      outline: 3px solid var(--copper);
      outline-offset: 2px;
    }
    .mono {
      font-family: "JetBrains Mono", "Cascadia Mono", Consolas, ui-monospace, monospace;
      font-variant-numeric: tabular-nums;
    }

    header {
      padding: 12px clamp(16px, 4.5vw, 60px);
      background: var(--surface);
      backdrop-filter: blur(8px);
      border-bottom: 1px solid var(--rule);
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
    }
    .brand { font-weight: 800; letter-spacing: 0.1em; font-size: 0.86rem; text-transform: uppercase; }
    .kicker {
      display: block;
      font-size: 0.74rem;
      font-weight: 700;
      letter-spacing: 0.13em;
      text-transform: uppercase;
      color: var(--copper);
    }

    main { max-inline-size: 1320px; margin-inline: auto; padding: 26px clamp(16px, 4.5vw, 60px) 76px; }

    .spatial-workbench {
      display: grid;
      grid-template-columns: minmax(0, 1.24fr) minmax(0, 0.88fr);
      gap: clamp(22px, 3.6vw, 44px);
      align-items: start;
      padding-block-end: 44px;
      border-bottom: 1px solid var(--rule);
      margin-block-end: 56px;
    }
    .stage-wrap {
      background: rgba(29, 43, 68, 0.25);
      border-top: 2px solid var(--copper);
      border-bottom: 1px solid var(--rule);
      padding: 10px 0 12px;
    }
    canvas[data-spatial-3d] {
      display: block;
      inline-size: 100%;
      block-size: min(440px, 53dvh);
      touch-action: none;
      cursor: grab;
      background: #0d131f;
    }
    canvas[data-spatial-3d]:active { cursor: grabbing; }
    .stage-toolbar {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      align-items: center;
      margin-block-start: 12px;
    }
    .hs-btn {
      min-block-size: 36px;
      padding: 6px 12px;
      background: var(--surface-hi);
      color: var(--ink);
      border: 1px solid #3e4e68;
      font-size: 0.83rem;
      font-weight: 600;
      cursor: pointer;
    }
    .hs-btn[aria-pressed="true"] {
      border-color: var(--copper);
      color: var(--copper);
    }
    .reset-btn {
      min-block-size: 36px;
      padding: 6px 14px;
      background: var(--copper);
      color: var(--copper-fg);
      border: none;
      font-size: 0.83rem;
      font-weight: 800;
      cursor: pointer;
    }
    .explode-row {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 12px;
      margin-block-start: 10px;
      padding-block-start: 10px;
      border-top: 1px solid var(--rule);
      font-size: 0.85rem;
    }
    .explode-row input[type="range"] {
      inline-size: min(240px, 100%);
      min-block-size: 32px;
      accent-color: var(--copper);
      cursor: pointer;
    }

    h1 {
      font-size: clamp(1.95rem, 1.35rem + 1.9vw, 2.75rem);
      font-weight: 800;
      line-height: 1.13;
      letter-spacing: -0.025em;
      margin: 8px 0 12px;
    }
    .lead { font-size: 0.98rem; color: var(--muted); margin: 0 0 16px; max-inline-size: 54ch; }
    .readout-box {
      padding: 12px 0 12px 16px;
      background: transparent;
      border-inline-start: 3px solid var(--copper);
      border-bottom: 1px solid var(--rule);
    }
    .readout-box strong { display: block; font-size: 1.02rem; color: var(--ink); margin-block-end: 6px; }
    .readout-meta {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 8px 14px;
      margin-block-start: 12px;
      padding-block-start: 10px;
      border-top: 1px solid var(--rule);
      font-size: 0.83rem;
    }
    .readout-meta span { color: var(--muted); display: block; }
    .readout-meta b { color: var(--cyan); }

    .arch-band {
      display: grid;
      grid-template-columns: minmax(0, 1.18fr) minmax(260px, 0.82fr);
      gap: clamp(24px, 4vw, 48px);
      align-items: start;
      margin-block-end: 56px;
      padding-block-end: 40px;
      border-bottom: 1px solid var(--rule);
    }
    .arch-specs {
      background: transparent;
      border-top: 2px solid var(--copper);
      border-bottom: 1px solid var(--rule);
      padding: 12px 0;
      margin: 0;
      display: grid;
      grid-template-columns: 1fr;
      gap: 10px;
    }
    .arch-specs dt { font-size: 0.8rem; color: var(--copper); font-weight: 700; letter-spacing: 0.08em; }
    .arch-specs dd { margin: 2px 0 8px; font-size: 0.9rem; color: var(--ink); border-bottom: 1px solid var(--rule); padding-block-end: 8px; }
    .arch-specs dd:last-child { border-bottom: none; margin-block-end: 0; padding-block-end: 0; }
    h2 { font-size: clamp(1.3rem, 1.1rem + 0.7vw, 1.65rem); letter-spacing: -0.016em; margin: 6px 0 10px; }
    p { max-inline-size: 62ch; margin: 0 0 10px; color: var(--muted); font-size: 0.96rem; }

    .table-wrapper { overflow-x: auto; max-inline-size: 100%; container-type: inline-size; background: rgba(29, 43, 68, 0.25); border-top: 2px solid var(--copper); border-bottom: 1px solid var(--rule); }
    table { width: 100%; border-collapse: separate; border-spacing: 0; font-size: 0.92rem; font-variant-numeric: tabular-nums; }
    caption { text-align: left; font-weight: 700; padding: 10px 12px 8px; }
    th, td { padding: 10px 12px; border-bottom: 1px solid var(--rule); text-align: left; }
    thead { position: sticky; inset-block-start: 0; background: var(--surface-hi); }
    tbody th { position: sticky; inset-inline-start: 0; background: var(--surface); font-weight: 700; }

    @container (width < 580px) {
      table, caption, thead, tbody, tr, th, td { display: block; }
      caption { inline-size: 100%; }
      thead { display: none; }
      tr { padding: 10px 12px; border-bottom: 1px solid var(--rule); }
      th, td { padding: 3px 0; border: none; }
      td:nth-child(2)::before { content: "材料牌号："; font-weight: 600; color: var(--muted); }
      td:nth-child(3)::before { content: "实测尺寸公差："; font-weight: 600; color: var(--muted); }
      td:nth-child(4)::before { content: "声学/结构作用："; font-weight: 600; color: var(--muted); }
    }

    footer {
      padding: 20px clamp(16px, 4.5vw, 60px);
      background: var(--surface);
      border-top: 1px solid var(--rule);
      font-size: 0.84rem;
      color: var(--muted);
    }

    @media (max-width: 860px) {
      main { padding-inline: 14px; }
      .spatial-workbench, .arch-band { grid-template-columns: 1fr; gap: 20px; }
      .readout-box { padding: 12px; }
      .readout-meta { grid-template-columns: 1fr; }
      canvas[data-spatial-3d] { block-size: min(300px, 41dvh); }
    }
  </style>
</head>
<body>
  <header>
    <span class="brand">KRAFTWERK LAB · MONOLITH-04 模块化声学硬件</span>
    <span class="kicker mono" data-kicker>REALTIME WEBGL2 PBR STRUCTURAL INSPECTOR</span>
  </header>

  <main>
    <section class="spatial-workbench" aria-label="三维可拖拽内部结构检视台">
      <div class="stage-wrap" data-visual-anchor>
        <canvas id="stage3d" data-spatial-3d data-engine="three" width="740" height="440" aria-label="MONOLITH-04 桌面模块化合成器实时 3D 模型舞台"></canvas>
        <div class="stage-toolbar" role="toolbar" aria-label="三维部件热点与复位">
          <button type="button" class="hs-btn" data-hotspot="knobs" aria-pressed="false">热点 01 · 滚花黄铜旋钮</button>
          <button type="button" class="hs-btn" data-hotspot="chassis" aria-pressed="false">热点 02 · 6061 铝壳与木侧板</button>
          <button type="button" class="hs-btn" data-hotspot="pcb" aria-pressed="false">热点 03 · 四层沉金滤波电路板</button>
          <button type="button" id="reset-3d-btn" class="reset-btn" data-reset-view>回到总览</button>
        </div>
        <div class="explode-row">
          <label for="explode-slider" class="mono">结构爆炸拆解行程：</label>
          <input id="explode-slider" type="range" min="0" max="100" value="18">
          <span id="explode-val" class="mono">18% 展开</span>
        </div>
      </div>

      <div>
        <span class="kicker mono" data-kicker>360° ORBIT &amp; EXPLODED ASSEMBLY</span>
        <h1>360° 拖动透视铝壳、黄铜编码器与四层沉金模拟滤波板</h1>
        <p class="lead">直接在左侧三维舞台拖拽旋转视角，或点击旋钮、铝壳与电路板热点自动切入特写机位并展开内部结构，随时一键回到总览装配态。</p>
        <div id="inspector-panel" class="readout-box" data-inspector-readout aria-live="polite">
          <strong id="ro-title">当前检视：MONOLITH-04 整机总览（Overview）</strong>
          <p id="ro-desc" style="margin:0;color:var(--ink);font-size:0.92rem;">四层机械叠装架构：顶层拉丝铝面板与 12 孔跳线矩阵、中层 6 颗 C3604 黄铜阻尼旋钮、内层 2oz 沉金梯形低通滤波板、底层 CNC 阳极氧化铝一体底壳。</p>
          <div class="readout-meta mono">
            <div><span>外形尺寸 / 净重</span><b id="ro-dim">320 × 198 × 46 mm · 2.18 kg</b></div>
            <div><span>核心材质工艺</span><b id="ro-mat">6061-T6 铝 + C3604 黄铜 + 胡桃木</b></div>
            <div><span>当前机位角度</span><b id="ro-cam">YAW +33° · PITCH +25°</b></div>
            <div><span>机械公差基准</span><b id="ro-tol">CNC ±0.05 mm · ENIG 2oz 铜</b></div>
          </div>
        </div>
      </div>
    </section>

    <section class="arch-band" aria-label="机械与声学分舱解析">
      <div>
        <span class="kicker mono" data-kicker>MECHANICAL &amp; ANALOG ISOLATION ARCHITECTURE</span>
        <h2>为什么面板编码器、沉金滤波板与一体铝壳必须采用分舱叠装</h2>
        <p>桌面级全模拟合成器最忌机械应力与高频数字控制噪声耦合进音频母线：MONOLITH-04 将 6 颗实心车削 C3604 黄铜编码器直接锁固于顶层 3.0mm 阳极氧化铝面板衬套，使推拧按压扭矩完全由金属机壳承受，下方四层沉金滤波板实现零应力悬浮安装。</p>
        <p>音频通路采用物理分岛星型接地与配对晶体管梯形低通拓扑，温漂控制在 0.02%/°C 以内；底层五轴铣削 6061-T6 一体铝槽同时充当全频段法拉第电磁屏蔽笼与线性稳压电源被动散热座，配合两侧北美黑胡桃木护翼形成自然演奏倾角。</p>
      </div>
      <dl class="arch-specs">
        <dt class="mono">LAYER 01 · C3604 滚花黄铜编码器</dt>
        <dd>双滚珠轴承锁母支撑 · 恒定 18 mN·m 阻尼扭矩 · 10 万次旋转寿命</dd>
        <dt class="mono">LAYER 02 · 24dB/oct 四层沉金滤波板</dt>
        <dd>FR-4 TG170 基材 · 2oz 厚铜 ENIG 沉金 · 本底噪声低至 -104 dBu</dd>
        <dt class="mono">LAYER 03 · 6061-T6 一体切削屏蔽底壳</dt>
        <dd>3.5mm 壁厚五轴精铣 · 180 目喷砂阳极封孔 + FAS 级黑胡桃木侧翼</dd>
      </dl>
    </section>

    <section aria-label="部件工程尺寸与材质明细表">
      <span class="kicker mono" data-kicker>BILL OF MATERIALS &amp; DIMENSIONS</span>
      <h2>三大核心结构件尺寸材质对照表</h2>
      <div tabindex="0" role="region" aria-labelledby="synth-table-cap" class="table-wrapper">
        <table>
          <caption id="synth-table-cap">MONOLITH-04 关键结构层级尺寸、材质牌号与公差明细</caption>
          <thead>
            <tr>
              <th scope="col">结构部件</th>
              <th scope="col">材料牌号与表面处理</th>
              <th scope="col">关键几何尺寸与公差</th>
              <th scope="col">电气与人因工程作用</th>
            </tr>
          </thead>
          <tbody>
            <tr><th scope="row">滚花调谐旋钮阵列 (×6)</th><td class="mono">C3604 实心黄铜 · 直纹滚花钝化</td><td class="mono">Ø22.0 × 18.5 mm (±0.03 mm)</td><td>高转动惯量微调滤波截止频率，盲操刻度清晰</td></tr>
            <tr><th scope="row">一体切削底壳与侧翼</th><td class="mono">6061-T6 铝合金 180 目喷砂阳极 + 胡桃木</td><td class="mono">320 × 198 × 38 mm (壁厚 3.5 mm)</td><td>全频段射频屏蔽与 LDO 线性电源被动导热</td></tr>
            <tr><th scope="row">模拟滤波核心电路板</th><td class="mono">FR-4 四层沉金 (ENIG) · 2oz 厚铜</td><td class="mono">284 × 162 × 1.6 mm (星型接地)</td><td>隔离控制数字噪声，保障 -104 dBu 纯净信噪比</td></tr>
          </tbody>
        </table>
      </div>
    </section>
  </main>

  <footer class="mono">MONOLITH-04 3D INSPECTOR · 窄屏自动限高 42dvh 保障纵向滚动顺畅</footer>

  <script type="module">
    import * as THREE from "three";

    const canvas = document.getElementById("stage3d");
    const hsBtns = Array.from(document.querySelectorAll("[data-hotspot]"));
    const resetBtn = document.getElementById("reset-3d-btn");
    const explodeSlider = document.getElementById("explode-slider");
    const explodeVal = document.getElementById("explode-val");

    const roTitle = document.getElementById("ro-title");
    const roDesc = document.getElementById("ro-desc");
    const roDim = document.getElementById("ro-dim");
    const roMat = document.getElementById("ro-mat");
    const roCam = document.getElementById("ro-cam");
    const roTol = document.getElementById("ro-tol");

    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
    renderer.setPixelRatio(1);
    renderer.setSize(canvas.clientWidth || 740, canvas.clientHeight || 440, false);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.38;

    const scene = new THREE.Scene();

    // Procedural Studio Backdrop Texture (warm key glow + 8px micro-perforated acoustic blueprint reticle)
    function makeBackdropTexture() {
      const c = document.createElement("canvas");
      c.width = 512; c.height = 320;
      const g = c.getContext("2d");
      const rad = g.createRadialGradient(256, 136, 18, 256, 160, 290);
      rad.addColorStop(0, "#314463");
      rad.addColorStop(0.52, "#19263b");
      rad.addColorStop(1, "#0b111c");
      g.fillStyle = rad;
      g.fillRect(0, 0, 512, 320);
      g.strokeStyle = "rgba(186, 206, 232, 0.14)";
      g.lineWidth = 1;
      for (let x = 8; x < 512; x += 8) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 320); g.stroke(); }
      for (let y = 8; y < 320; y += 8) { g.beginPath(); g.moveTo(0, y); g.lineTo(512, y); g.stroke(); }
      g.fillStyle = "rgba(245, 158, 11, 0.22)";
      for (let y = 16; y < 320; y += 24) {
        for (let x = 16; x < 512; x += 24) {
          g.fillRect(x - 1, y - 1, 2, 2);
        }
      }
      const tex = new THREE.CanvasTexture(c);
      tex.colorSpace = THREE.SRGBColorSpace;
      return tex;
    }
    scene.background = makeBackdropTexture();

    // Procedural Studio Softbox Environment Map via PMREMGenerator for authentic PBR metal sheen
    const pmrem = new THREE.PMREMGenerator(renderer);
    const envScene = new THREE.Scene();
    envScene.background = new THREE.Color(0x182234);
    const softboxTop = new THREE.Mesh(
      new THREE.PlaneGeometry(14, 14),
      new THREE.MeshBasicMaterial({ color: 0xfff5e0, side: THREE.DoubleSide })
    );
    softboxTop.position.set(2, 8, 2);
    softboxTop.rotation.x = Math.PI / 2;
    envScene.add(softboxTop);
    const rimStrip = new THREE.Mesh(
      new THREE.PlaneGeometry(12, 6),
      new THREE.MeshBasicMaterial({ color: 0x67e8f9, side: THREE.DoubleSide })
    );
    rimStrip.position.set(-8, 3, -5);
    rimStrip.lookAt(0, 0, 0);
    envScene.add(rimStrip);
    const warmBounce = new THREE.Mesh(
      new THREE.PlaneGeometry(10, 5),
      new THREE.MeshBasicMaterial({ color: 0xfbbf24, side: THREE.DoubleSide })
    );
    warmBounce.position.set(7, 1.5, 5);
    warmBounce.lookAt(0, 0, 0);
    envScene.add(warmBounce);
    scene.environment = pmrem.fromScene(envScene, 0.04).texture;

    // Procedural Brushed Metal & Knurled Brass Textures
    function makeBrushedMetalTex(baseHex, stripeAlpha) {
      const c = document.createElement("canvas");
      c.width = 256; c.height = 256;
      const g = c.getContext("2d");
      g.fillStyle = baseHex;
      g.fillRect(0, 0, 256, 256);
      for (let y = 0; y < 256; y += 2) {
        const v = 135 + ((y * 37) % 90);
        g.fillStyle = `rgba(${v},${v + 8},${v + 16},${stripeAlpha})`;
        g.fillRect(0, y, 256, 1);
      }
      // Silkscreen panel scale ticks
      g.strokeStyle = "rgba(226, 232, 240, 0.28)";
      for (let x = 20; x < 240; x += 18) {
        g.beginPath(); g.moveTo(x, 18); g.lineTo(x, 26); g.stroke();
      }
      const tex = new THREE.CanvasTexture(c);
      tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
      tex.repeat.set(3, 2);
      return tex;
    }
    const brushedPlateTex = makeBrushedMetalTex("#2d3c54", 0.16);
    const knurlTex = makeBrushedMetalTex("#d98218", 0.28);

    const camera = new THREE.PerspectiveCamera(30, (canvas.clientWidth || 740) / (canvas.clientHeight || 440), 0.1, 100);
    let yaw = 0.58, pitch = 0.44, radius = 4.35;
    let explodeAmt = 0.18;

    const keyLight = new THREE.DirectionalLight(0xfff5e1, 2.8);
    keyLight.position.set(4.8, 6.5, 4.4);
    scene.add(keyLight);

    const rimLight = new THREE.DirectionalLight(0x38bdf8, 1.9);
    rimLight.position.set(-5.2, 3.4, -3.8);
    scene.add(rimLight);

    const warmFill = new THREE.PointLight(0xf59e0b, 1.6, 12);
    warmFill.position.set(1.8, 2.4, 2.6);
    scene.add(warmFill);

    scene.add(new THREE.AmbientLight(0xe2e8f0, 0.72));

    const root = new THREE.Group();
    scene.add(root);

    // Layer 1: Machined 6061 Aluminum Unibody Base + Heatsink Fins + Walnut Side Cheeks
    const baseGroup = new THREE.Group();
    const aluMat = new THREE.MeshStandardMaterial({ color: 0x4b5e7a, map: brushedPlateTex, metalness: 0.84, roughness: 0.26 });
    const walnutMat = new THREE.MeshStandardMaterial({ color: 0x784421, metalness: 0.10, roughness: 0.54 });
    const baseTray = new THREE.Mesh(new THREE.BoxGeometry(3.2, 0.36, 2.0), aluMat);
    baseGroup.add(baseTray);
    const leftCheek = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.50, 2.08), walnutMat);
    leftCheek.position.set(-1.66, 0.05, 0);
    const rightCheek = leftCheek.clone();
    rightCheek.position.set(1.66, 0.05, 0);
    baseGroup.add(leftCheek, rightCheek);
    root.add(baseGroup);

    // Layer 2: 4-Layer ENIG Gold/Emerald Analog Filter PCB + Discrete Capacitors & Toroid
    const pcbGroup = new THREE.Group();
    const pcbMat = new THREE.MeshStandardMaterial({ color: 0x107559, metalness: 0.42, roughness: 0.32 });
    const goldMat = new THREE.MeshStandardMaterial({ color: 0xfacc15, metalness: 0.94, roughness: 0.16 });
    const capMat = new THREE.MeshStandardMaterial({ color: 0x334155, metalness: 0.72, roughness: 0.24 });
    const pcbBoard = new THREE.Mesh(new THREE.BoxGeometry(2.86, 0.06, 1.68), pcbMat);
    pcbGroup.add(pcbBoard);

    for (let cx = -1.05; cx <= 0.65; cx += 0.34) {
      const trace = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.075, 1.46), goldMat);
      trace.position.set(cx, 0.012, 0);
      pcbGroup.add(trace);
      const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.085, 0.24, 20), capMat);
      cap.position.set(cx + 0.12, 0.14, -0.34);
      pcbGroup.add(cap);
    }
    const toroid = new THREE.Mesh(new THREE.TorusGeometry(0.19, 0.06, 16, 32), goldMat);
    toroid.rotation.x = Math.PI / 2;
    toroid.position.set(0.95, 0.11, 0.32);
    pcbGroup.add(toroid);
    root.add(pcbGroup);

    // Layer 3: Brushed Anodized Slate Faceplate + OLED Spectrum + LED Meter + 12 Chrome Patch Jacks + Patch Cables
    const panelGroup = new THREE.Group();
    const panelMat = new THREE.MeshStandardMaterial({
      color: 0x33445e,
      map: brushedPlateTex,
      bumpMap: brushedPlateTex,
      bumpScale: 0.015,
      metalness: 0.78,
      roughness: 0.28
    });
    const panelPlate = new THREE.Mesh(new THREE.BoxGeometry(3.12, 0.07, 1.92), panelMat);
    panelGroup.add(panelPlate);

    const oledMat = new THREE.MeshStandardMaterial({ color: 0x0b1220, emissive: 0x38bdf8, emissiveIntensity: 0.65, roughness: 0.15 });
    const oled = new THREE.Mesh(new THREE.BoxGeometry(0.76, 0.085, 0.44), oledMat);
    oled.position.set(-0.92, 0.02, -0.48);
    panelGroup.add(oled);

    for (let li = 0; li < 6; li++) {
      const ledMat = new THREE.MeshStandardMaterial({
        color: li >= 4 ? 0xf59e0b : 0x34d399,
        emissive: li >= 4 ? 0xf59e0b : 0x34d399,
        emissiveIntensity: 0.85
      });
      const led = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.09, 0.05), ledMat);
      led.position.set(-0.36 + li * 0.11, 0.025, -0.48);
      panelGroup.add(led);
    }

    const chromeMat = new THREE.MeshStandardMaterial({ color: 0xe2e8f0, metalness: 0.95, roughness: 0.12 });
    for (let r = 0; r < 3; r++) {
      for (let c = 0; c < 4; c++) {
        const jack = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.12, 20), chromeMat);
        jack.position.set(0.56 + c * 0.27, 0.065, -0.46 + r * 0.44);
        panelGroup.add(jack);
      }
    }

    // Two semi-modular braided patch cables arching between patchbay jacks
    const cableCurveA = new THREE.CatmullRomCurve3([
      new THREE.Vector3(0.56, 0.12, -0.46),
      new THREE.Vector3(0.84, 0.52, -0.12),
      new THREE.Vector3(1.10, 0.12, 0.42),
    ]);
    const cableA = new THREE.Mesh(
      new THREE.TubeGeometry(cableCurveA, 24, 0.028, 10, false),
      new THREE.MeshStandardMaterial({ color: 0xf59e0b, roughness: 0.38, metalness: 0.25 })
    );
    const cableCurveB = new THREE.CatmullRomCurve3([
      new THREE.Vector3(0.83, 0.12, -0.46),
      new THREE.Vector3(1.18, 0.44, -0.04),
      new THREE.Vector3(1.37, 0.12, -0.02),
    ]);
    const cableB = new THREE.Mesh(
      new THREE.TubeGeometry(cableCurveB, 24, 0.026, 10, false),
      new THREE.MeshStandardMaterial({ color: 0x38bdf8, roughness: 0.38, metalness: 0.25 })
    );
    panelGroup.add(cableA, cableB);
    root.add(panelGroup);

    // Layer 4: 6 Turned Solid-Brass Knurled Rotary Encoders
    const knobsGroup = new THREE.Group();
    const brassMat = new THREE.MeshStandardMaterial({
      color: 0xf59e0b,
      map: knurlTex,
      bumpMap: knurlTex,
      bumpScale: 0.022,
      metalness: 0.90,
      roughness: 0.20
    });
    const tickMat = new THREE.MeshStandardMaterial({ color: 0xfffbeb, emissive: 0xfef3c7, emissiveIntensity: 0.25, roughness: 0.25 });
    for (let row = 0; row < 2; row++) {
      for (let col = 0; col < 3; col++) {
        const kx = -1.06 + col * 0.56;
        const kz = 0.08 + row * 0.52;
        const collar = new THREE.Mesh(new THREE.CylinderGeometry(0.20, 0.21, 0.05, 28), chromeMat);
        collar.position.set(kx, 0.02, kz);
        const knob = new THREE.Mesh(new THREE.CylinderGeometry(0.165, 0.185, 0.29, 32), brassMat);
        knob.position.set(kx, 0.15, kz);
        const tick = new THREE.Mesh(new THREE.BoxGeometry(0.032, 0.31, 0.11), tickMat);
        tick.position.set(kx, 0.16, kz - 0.08);
        knobsGroup.add(collar, knob, tick);
      }
    }
    root.add(knobsGroup);

    const grid = new THREE.GridHelper(6.8, 20, 0x4b6387, 0x24344d);
    grid.position.y = -0.50;
    scene.add(grid);

    function applyExplode(amount) {
      explodeAmt = amount;
      baseGroup.position.y = -0.22 - amount * 0.26;
      pcbGroup.position.y = 0.04 + amount * 0.22;
      panelGroup.position.y = 0.24 + amount * 0.58;
      knobsGroup.position.y = 0.30 + amount * 0.90;
      const pct = Math.round(amount * 100);
      explodeSlider.value = String(pct);
      explodeVal.textContent = `${pct}% 展开`;
    }

    function updateCamReadout() {
      const degY = Math.round((yaw * 180) / Math.PI);
      const degP = Math.round((pitch * 180) / Math.PI);
      roCam.textContent = `YAW ${degY >= 0 ? "+" : ""}${degY}° · PITCH +${degP}°`;
    }

    function renderScene() {
      const w = canvas.clientWidth || 740;
      const h = canvas.clientHeight || 440;
      if (canvas.width !== w || canvas.height !== h) {
        renderer.setSize(w, h, false);
        camera.aspect = w / Math.max(1, h);
        camera.updateProjectionMatrix();
      }
      camera.position.set(
        radius * Math.cos(pitch) * Math.sin(yaw),
        radius * Math.sin(pitch) + 0.16,
        radius * Math.cos(pitch) * Math.cos(yaw)
      );
      camera.lookAt(0, 0.15 + explodeAmt * 0.24, 0);
      updateCamReadout();
      renderer.render(scene, camera);
    }

    let dragging = false, lastX = 0, lastY = 0;
    const onDown = (clientX, clientY) => {
      dragging = true;
      lastX = clientX;
      lastY = clientY;
    };
    const onMove = (clientX, clientY) => {
      if (!dragging) return;
      yaw += (clientX - lastX) * 0.014;
      pitch = Math.max(0.12, Math.min(1.28, pitch + (clientY - lastY) * 0.010));
      lastX = clientX;
      lastY = clientY;
      renderScene();
    };
    canvas.addEventListener("pointerdown", (e) => onDown(e.clientX, e.clientY));
    canvas.addEventListener("mousedown", (e) => onDown(e.clientX, e.clientY));
    window.addEventListener("pointermove", (e) => onMove(e.clientX, e.clientY));
    window.addEventListener("mousemove", (e) => onMove(e.clientX, e.clientY));
    window.addEventListener("pointerup", () => { dragging = false; });
    window.addEventListener("mouseup", () => { dragging = false; });
    window.addEventListener("resize", renderScene);

    explodeSlider.addEventListener("input", () => {
      applyExplode(Number(explodeSlider.value) / 100);
      renderScene();
    });

    const HOTSPOTS = {
      knobs: {
        yaw: -0.46, pitch: 0.62, radius: 3.65, explode: 0.35,
        title: "当前检视：热点 01 · C3604 实心滚花黄铜编码器阵列",
        desc: "6 颗 CNC 车削直纹滚花黄铜旋钮采用面板螺母独立锁固，隔离径向按压冲击，旋转阻尼扭矩恒定 18 mN·m。",
        dim: "Ø22.0 × 18.5 mm · 单颗净重 34 g",
        mat: "C3604 无铅黄铜 · 抗氧化封釉",
        tol: "同心度 ±0.03 mm · 10 万次寿命"
      },
      chassis: {
        yaw: 0.92, pitch: 0.30, radius: 4.05, explode: 0.28,
        title: "当前检视：热点 02 · 6061-T6 一体铝壳与黑胡桃木侧翼",
        desc: "五轴铣削一体铝合金底壳提供完整法拉第电磁屏蔽腔，两侧榫接北美黑胡桃木实木护翼，兼顾散热与温润触感。",
        dim: "320 × 198 × 38 mm · 底壁厚 3.5 mm",
        mat: "6061-T6 喷砂阳极铝 + FAS 级胡桃木",
        tol: "平面度 ±0.05 mm · 180 目阳极封孔"
      },
      pcb: {
        yaw: 0.32, pitch: 0.84, radius: 3.95, explode: 0.88,
        title: "当前检视：热点 03 · 四层 2oz 沉金纯模拟梯形滤波板",
        desc: "顶层面板自动抬升展开，露出内部绿色四层沉金滤波母版、配对晶体管梯形阵列与环形扼流电感，信噪比达 -104 dBu。",
        dim: "284 × 162 × 1.6 mm · 四层独立地平面",
        mat: "FR-4 TG170 基材 · ENIG 2oz 沉金",
        tol: "配对温漂 <0.02%/°C · 星型模拟供电"
      }
    };

    hsBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const key = btn.dataset.hotspot;
        const cfg = HOTSPOTS[key];
        if (!cfg) return;
        yaw = cfg.yaw; pitch = cfg.pitch; radius = cfg.radius;
        applyExplode(cfg.explode);
        hsBtns.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
        roTitle.textContent = cfg.title;
        roDesc.textContent = cfg.desc;
        roDim.textContent = cfg.dim;
        roMat.textContent = cfg.mat;
        roTol.textContent = cfg.tol;
        renderScene();
      });
    });

    resetBtn.addEventListener("click", () => {
      yaw = 0.58; pitch = 0.44; radius = 4.35;
      applyExplode(0.18);
      hsBtns.forEach((b) => b.setAttribute("aria-pressed", "false"));
      roTitle.textContent = "当前检视：MONOLITH-04 整机总览（Overview）";
      roDesc.textContent = "视角与拆解行程已一键复位至整机总览态：四层机械叠装紧凑闭合，可继续 360° 自由拖拽或点击任一热点微距检视。";
      roDim.textContent = "320 × 198 × 46 mm · 2.18 kg";
      roMat.textContent = "6061-T6 铝 + C3604 黄铜 + 胡桃木";
      roTol.textContent = "CNC ±0.05 mm · ENIG 2oz 铜";
      renderScene();
    });

    applyExplode(0.18);
    renderScene();
    document.body.dataset.threeReady = "true";
  </script>
</body>
</html>"""


def write_vibe_cases(base_dir: Path = CASES_DIR) -> List[Dict[str, Any]]:
    base_dir.mkdir(parents=True, exist_ok=True)
    html_pairs = {
        "case1_coffee_craft": (CASE1_V0_HTML, CASE1_V2_HTML),
        "case2_gpu_workbench": (CASE2_V0_HTML, CASE2_V2_HTML),
        "case3_typography_essay": (CASE3_V0_HTML, CASE3_V2_HTML),
        "case4_recorder_launch": (CASE4_V0_HTML, CASE4_V2_HTML),
        "case5_synth_space": (CASE5_V0_HTML, CASE5_V2_HTML),
    }

    records: List[Dict[str, Any]] = []
    for meta in VIBE_CASES_META:
        cid = meta["case_id"]
        cdir = base_dir / cid
        cdir.mkdir(parents=True, exist_ok=True)
        v0_html, v2_html = html_pairs[cid]
        p_v0 = cdir / "v0_naive.html"
        p_v2 = cdir / "v2_revised.html"
        p_v0.write_text(v0_html, encoding="utf-8")
        p_v2.write_text(v2_html, encoding="utf-8")
        records.append(
            {
                **meta,
                "v0_path": str(p_v0.resolve()),
                "v2_path": str(p_v2.resolve()),
                "case_dir": str(cdir.resolve()),
            }
        )
    return records


if __name__ == "__main__":
    out = write_vibe_cases()
    print(f"Wrote {len(out)} vibe-coding v0/v2 pairs across all 4 routes to {CASES_DIR}")
