#!/usr/bin/env node
/**
 * Lightweight zero-dependency static HTTP preview server for Spatial-Kernaut v2
 * & Single-Blind Skill A/B/C Empirical Validation.
 * Serves PROJECT_ROOT with explicit Content-Length headers so ES module imports
 * (/node_modules/three/...) and studio media assets (/assets/generated/...) stream
 * instantaneously in desktop browsers.
 *
 * Usage:
 *   node scripts/serve_preview.mjs [port]
 */

import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..");
const PORT = Number(process.argv[2] || process.env.PORT || 4173);

const MIME_TYPES = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".mjs": "text/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".webp": "image/webp",
  ".ico": "image/x-icon",
};

function renderRootHub() {
  return `<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Skill 升级单盲四组实测与 Spatial-Kernaut v2.1 实屏预览台</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; }
    :root { color-scheme: dark; }
    body {
      margin: 0;
      min-height: 100dvh;
      display: grid;
      grid-template-rows: auto auto 1fr;
      font-family: "PingFang SC", "Microsoft YaHei", system-ui, sans-serif;
      font-size: 0.875rem;
      line-height: 1.5;
      color: #f3f0ea;
      background: #111110;
    }
    header.topbar {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 10px 16px;
      padding: 10px 18px;
      background: #181715;
      border-bottom: 1px solid #2e2b26;
    }
    .brand-cluster {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 10px 14px;
    }
    .brand { display: flex; align-items: baseline; gap: 10px; }
    .brand h1 {
      margin: 0;
      font-size: 0.9375rem;
      font-weight: 700;
      letter-spacing: -0.01em;
      color: #faf7f2;
    }
    .brand span {
      font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
      font-weight: 600;
      font-size: 0.6875rem;
      line-height: 1.2;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: #34d399;
    }
    .suite-tabs, .case-tabs, .ver-tabs, .vp-tabs {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 6px;
    }
    .suite-tabs {
      padding-left: 12px;
      border-left: 1px solid #332f29;
    }
    button.tab, button.suite-btn, a.open-ext {
      appearance: none;
      min-block-size: 32px;
      min-inline-size: 24px;
      padding: 4px 11px;
      border-radius: 8px;
      border: 1px solid #3a3630;
      background: #201e1b;
      color: #d6d0c4;
      font-family: inherit;
      font-weight: 600;
      font-size: 0.78125rem;
      line-height: 1.2;
      cursor: pointer;
      text-decoration: none;
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }
    button.suite-btn {
      border-color: #4b453c;
      background: #191815;
      color: #e7e0d3;
    }
    button.tab:hover, button.suite-btn:hover, a.open-ext:hover {
      border-color: #8a8070;
      color: #fff;
    }
    button.tab[aria-pressed="true"] {
      background: #f3ede2;
      color: #141311;
      border-color: #f3ede2;
    }
    button.suite-btn[aria-pressed="true"] {
      background: #10b981;
      color: #0b1410;
      border-color: #34d399;
    }
    button.tab[aria-disabled="true"] {
      opacity: 0.38;
      cursor: not-allowed;
    }
    :where(a:any-link, button):focus-visible {
      outline: 3px solid #fbbf24;
      outline-offset: 2px;
    }
    a.open-ext { border-radius: 999px; border-color: #b45309; color: #fbbf24; background: #241a10; }
    section.subbar {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 10px 18px;
      padding: 8px 18px;
      background: #141311;
      border-bottom: 1px solid #292621;
      font-size: 0.8125rem;
    }
    .prompt-box { color: #cbc4b8; max-width: 72ch; overflow-wrap: break-word; }
    .prompt-box b {
      color: #f59e0b;
      font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
      font-weight: 600;
      margin-right: 6px;
    }
    .controls-right { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; }
    .score-pill {
      font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
      font-weight: 700;
      font-size: 0.75rem;
      line-height: 1.2;
      padding: 5px 10px;
      border-radius: 999px;
      background: #132a1c;
      border: 1px solid #1f5c37;
      color: #86efac;
    }
    .score-pill.warn {
      background: #2b1d12;
      border: 1px solid #9a3412;
      color: #fdba74;
    }
    main.stage-wrap {
      display: flex;
      justify-content: center;
      align-items: stretch;
      background: #0b0b0a;
      overflow: auto;
      padding: 0;
    }
    iframe#preview-frame {
      border: 0;
      width: 100%;
      height: calc(100dvh - 100px);
      background: #fff;
      transition: width 0.2s ease;
    }
    main.stage-wrap.mobile-390, main.stage-wrap.mobile-320 { padding: 14px 0; }
    main.stage-wrap.mobile-390 iframe#preview-frame {
      width: 390px;
      height: 844px;
      border: 1px solid #3a3630;
    }
    main.stage-wrap.mobile-320 iframe#preview-frame {
      width: 320px;
      height: 568px;
      border: 1px solid #3a3630;
    }
  </style>
</head>
<body>
  <header class="topbar">
    <div class="brand-cluster">
      <div class="brand">
        <h1>Spatial-Kernaut v2 实屏对照台</h1>
        <span id="suite-badge">All 4 Routes · 24-D Coupled Kernel Exemplars</span>
      </div>
    </div>
    <nav class="case-tabs" aria-label="案例选择" id="case-tabs"></nav>
    <a class="open-ext" id="open-ext" href="/vibe_coding_eval/cases/case1_coffee_craft/v2_revised.html" target="_blank" rel="noopener">↗ 新标签全屏打开当前页</a>
  </header>
  <section class="subbar" aria-label="当前案例条件与视口控制">
    <div class="prompt-box" id="prompt-text"></div>
    <div class="controls-right">
      <span class="score-pill" id="score-pill"></span>
      <div class="ver-tabs" id="ver-tabs" role="group" aria-label="版本选择"></div>
      <div class="vp-tabs" id="vp-tabs" role="group" aria-label="视口尺寸切换">
        <button type="button" class="tab" data-vp="desktop" aria-pressed="true">桌面全宽</button>
        <button type="button" class="tab" data-vp="390" aria-pressed="false">手机 390×844</button>
        <button type="button" class="tab" data-vp="320" aria-pressed="false">窄屏 320×568</button>
      </div>
    </div>
  </section>
  <main class="stage-wrap" id="stage-wrap">
    <iframe id="preview-frame" title="Spatial-Kernaut v2 案例实屏预览"></iframe>
  </main>
  <script>
    const SUITES = {
      v2: {
        badge: "All 4 Routes · 24-D Coupled Kernel Exemplars",
        versions: [
          { key: "v2", label: "v2 全维度成稿" },
          { key: "v1", label: "v1 纯骨架简版" },
          { key: "v0", label: "v0 初始套壳草稿" }
        ],
        defaultVer: "v2",
        cases: [
          {
            id: "c1",
            label: "Case 1 · 手冲器物工坊 (品牌编辑)",
            route: "SCN-08 · brand-editorial",
            prompt: "帮我做一个展示独立手冲咖啡器具工坊的网页，让大家看清黄铜与胡桃木器具工艺并选购三款滤杯",
            scores: { v2: "v2: 0.934 ± 0.058 (PASS)", v1: "v1: 0.661 (仅骨架)", v0: "v0: 0.135 (93%卡片套壳)" },
            passMap: { v2: true, v1: false, v0: false },
            urls: {
              v2: "/vibe_coding_eval/cases/case1_coffee_craft/v2_revised.html",
              v1: "/vibe_coding_eval/cases/case1_coffee_craft/v1_revised.html",
              v0: "/vibe_coding_eval/cases/case1_coffee_craft/v0_naive.html"
            }
          },
          {
            id: "c2",
            label: "Case 2 · 云端GPU选型台 (功能阅读)",
            route: "SCN-04 · functional-reading",
            prompt: "帮我做一个对比不同云端 GPU 实例价格、显存和适用场景的选型小工具",
            scores: { v2: "v2: 0.935 ± 0.045 (PASS)", v1: "v1: 0.880 (朴素白表)", v0: "v0: 0.150 (100%卡片套壳)" },
            passMap: { v2: true, v1: false, v0: false },
            urls: {
              v2: "/vibe_coding_eval/cases/case2_gpu_workbench/v2_revised.html",
              v1: "/vibe_coding_eval/cases/case2_gpu_workbench/v1_revised.html",
              v0: "/vibe_coding_eval/cases/case2_gpu_workbench/v0_naive.html"
            }
          },
          {
            id: "c3",
            label: "Case 3 · 瑞士网格排版史 (功能阅读)",
            route: "SCN-02 · functional-reading",
            prompt: "帮我做一个讲解现代网格排版史与中英混排行长比例的图文科普页",
            scores: { v2: "v2: 0.970 ± 0.060 (PASS)", v1: "v1: 0.850 (缺档案媒材)", v0: "v0: 0.169 (1360px通栏串行)" },
            passMap: { v2: true, v1: false, v0: false },
            urls: {
              v2: "/vibe_coding_eval/cases/case3_typography_essay/v2_revised.html",
              v1: "/vibe_coding_eval/cases/case3_typography_essay/v1_revised.html",
              v0: "/vibe_coding_eval/cases/case3_typography_essay/v0_naive.html"
            }
          },
          {
            id: "c4",
            label: "Case 4 · 钛金属录音机分幕 (视频运动)",
            route: "SCN-09 · video-motion",
            prompt: "帮我做一个新款钛金属便携录音机的发布专题页，随着滚动分幕展示双麦克风声学结构、动态降噪波形和实录样音试听",
            scores: { v2: "v2: 0.883 ± 0.079 (滚屏+试听)", v0: "v0: 0.173 (无分幕静态套壳)" },
            passMap: { v2: true, v0: false },
            urls: {
              v2: "/vibe_coding_eval/cases/case4_recorder_launch/v2_revised.html",
              v1: null,
              v0: "/vibe_coding_eval/cases/case4_recorder_launch/v0_naive.html"
            }
          },
          {
            id: "c5",
            label: "Case 5 · 3D模块化合成器 (实时空间)",
            route: "SCN-10 · realtime-spatial",
            prompt: "帮我做一个能360度拖动查看内部结构的桌面模块化合成器展示页，点击旋钮、铝壳和电路板热点能看清尺寸材质并一键回到总览",
            scores: { v2: "v2: 0.984 ± 0.087 (WebGL2 3D)", v0: "v0: 0.179 (假3D占位卡片)" },
            passMap: { v2: true, v0: false },
            urls: {
              v2: "/vibe_coding_eval/cases/case5_synth_space/v2_revised.html",
              v1: null,
              v0: "/vibe_coding_eval/cases/case5_synth_space/v0_naive.html"
            }
          }
        ]
      }
    };

    let curSuiteKey = "v2";
    let curCaseIdx = 0;
    let curVer = "v2";
    let curVp = "desktop";

    const suiteBadgeEl = document.getElementById("suite-badge");
    const caseTabsEl = document.getElementById("case-tabs");
    const verTabsEl = document.getElementById("ver-tabs");
    const frameEl = document.getElementById("preview-frame");
    const openExtEl = document.getElementById("open-ext");
    const promptEl = document.getElementById("prompt-text");
    const scoreEl = document.getElementById("score-pill");
    const stageWrapEl = document.getElementById("stage-wrap");

    function renderSuiteControls() {
      const suite = SUITES[curSuiteKey];
      suiteBadgeEl.textContent = suite.badge;
      caseTabsEl.innerHTML = "";
      suite.cases.forEach((c, idx) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "tab";
        btn.textContent = c.label;
        btn.setAttribute("aria-pressed", idx === curCaseIdx ? "true" : "false");
        btn.addEventListener("click", () => {
          curCaseIdx = idx;
          if (!suite.cases[curCaseIdx].urls[curVer]) curVer = suite.defaultVer;
          syncUI();
        });
        caseTabsEl.appendChild(btn);
      });

      verTabsEl.innerHTML = "";
      suite.versions.forEach((v) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "tab";
        btn.dataset.ver = v.key;
        btn.textContent = v.label;
        btn.setAttribute("aria-pressed", v.key === curVer ? "true" : "false");
        btn.addEventListener("click", () => {
          if (btn.getAttribute("aria-disabled") === "true") return;
          curVer = v.key;
          syncUI();
        });
        verTabsEl.appendChild(btn);
      });
    }

    document.querySelectorAll(".suite-tabs button").forEach((btn) => {
      btn.addEventListener("click", () => {
        const nextKey = btn.dataset.suite;
        if (nextKey === curSuiteKey) return;
        curSuiteKey = nextKey;
        curCaseIdx = 0;
        curVer = SUITES[curSuiteKey].defaultVer;
        document.querySelectorAll(".suite-tabs button").forEach((b) => {
          b.setAttribute("aria-pressed", b.dataset.suite === curSuiteKey ? "true" : "false");
        });
        renderSuiteControls();
        syncUI();
      });
    });

    document.querySelectorAll("#vp-tabs button").forEach((btn) => {
      btn.addEventListener("click", () => {
        curVp = btn.dataset.vp;
        syncUI();
      });
    });

    function syncUI() {
      const suite = SUITES[curSuiteKey];
      const c = suite.cases[curCaseIdx];
      Array.from(caseTabsEl.children).forEach((b, i) => {
        b.setAttribute("aria-pressed", i === curCaseIdx ? "true" : "false");
      });
      let activeVerLabel = curVer;
      Array.from(verTabsEl.children).forEach((b) => {
        const v = b.dataset.ver;
        const unavailable = !c.urls[v];
        if (unavailable) {
          b.setAttribute("aria-disabled", "true");
        } else {
          b.removeAttribute("aria-disabled");
        }
        const isActive = v === curVer && !unavailable;
        b.setAttribute("aria-pressed", isActive ? "true" : "false");
        if (isActive) activeVerLabel = b.textContent;
      });
      document.querySelectorAll("#vp-tabs button").forEach((b) => {
        b.setAttribute("aria-pressed", b.dataset.vp === curVp ? "true" : "false");
      });
      stageWrapEl.classList.toggle("mobile-390", curVp === "390");
      stageWrapEl.classList.toggle("mobile-320", curVp === "320");
      const targetUrl = c.urls[curVer] || c.urls[suite.defaultVer];
      if (frameEl.getAttribute("data-src") !== targetUrl) {
        frameEl.setAttribute("data-src", targetUrl);
        frameEl.src = targetUrl;
      }
      const descTitle = c.label + " — " + activeVerLabel + " 实屏预览";
      frameEl.title = descTitle;
      document.title = c.label + " | Adaptive Frontend Design 对照台";
      openExtEl.href = targetUrl;
      promptEl.innerHTML = "<b>[" + c.route + "]</b>“" + c.prompt + "”";
      scoreEl.textContent = c.scores[curVer] || "";
      scoreEl.classList.toggle("warn", !(c.passMap && c.passMap[curVer]));
    }

    renderSuiteControls();
    syncUI();
  </script>
</body>
</html>`;
}

export function createStaticServer(rootDir = ROOT) {
  return http.createServer((req, res) => {
    try {
      const reqUrl = new URL(req.url || "/", "http://127.0.0.1");
      const decodedPath = decodeURIComponent(reqUrl.pathname);
      if (decodedPath === "/" || decodedPath === "") {
        const body = Buffer.from(renderRootHub(), "utf-8");
        res.writeHead(200, {
          "Content-Type": "text/html; charset=utf-8",
          "Content-Length": body.length,
          "Cache-Control": "no-cache",
        });
        res.end(body);
        return;
      }
      const safeRel = decodedPath.replace(/^\/+/, "");
      const resolvedRoot = path.resolve(rootDir);
      const absPath = path.resolve(resolvedRoot, safeRel || ".");
      const relFromRoot = path.relative(resolvedRoot, absPath);
      if (relFromRoot.startsWith("..") || path.isAbsolute(relFromRoot)) {
        res.writeHead(403, { "Content-Type": "text/plain; charset=utf-8" });
        res.end("Forbidden");
        return;
      }
      let target = absPath;
      if (fs.existsSync(target) && fs.statSync(target).isDirectory()) {
        const idx = path.join(target, "index.html");
        if (fs.existsSync(idx)) {
          target = idx;
        } else {
          res.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
          res.end("Directory index disabled");
          return;
        }
      }
      if (!fs.existsSync(target)) {
        res.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
        res.end(`Not Found: ${decodedPath}`);
      } else {
        const stat = fs.statSync(target);
        const ext = path.extname(target).toLowerCase();
        const mime = MIME_TYPES[ext] || "application/octet-stream";
        res.writeHead(200, {
          "Content-Type": mime,
          "Content-Length": stat.size,
          "Cache-Control": "no-cache",
        });
        fs.createReadStream(target).pipe(res);
      }
    } catch (err) {
      res.writeHead(500, { "Content-Type": "text/plain; charset=utf-8" });
      res.end(String(err));
    }
  });
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const server = createStaticServer(ROOT);
  server.listen(PORT, "127.0.0.1", () => {
    console.log(`Spatial-Kernaut v2 preview server listening on http://127.0.0.1:${PORT}/`);
  });
}
