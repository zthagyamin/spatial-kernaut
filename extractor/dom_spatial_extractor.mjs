#!/usr/bin/env node
/**
 * Live Browser DOM High-Level Spatial Extractor (Playwright + Headless Chrome).
 *
 * Evaluates each HTML page across three real viewports (1440x900, 390x844, 320x568)
 * to extract:
 *  - g(P) in [0, 1]^12: hue- and topic-invariant spatial composition, whitespace,
 *    Gestalt grouping, reading measure, hierarchy, comparison density, and mobile reflow.
 *  - hard_checks: non-compensatory usability & accessibility floor checks.
 *  - offenders: element-level DOM selectors & bounding boxes for counterfactual attribution.
 *  - optional screenshots across viewports.
 */

import fs from "node:fs";
import http from "node:http";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright-core";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const PROJECT_ROOT = path.resolve(__dirname, "..");

const MIME_MAP = {
  ".html": "text/html; charset=utf-8",
  ".htm": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".mjs": "text/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".webp": "image/webp",
  ".avif": "image/avif",
  ".gif": "image/gif",
  ".ico": "image/x-icon",
  ".woff2": "font/woff2",
  ".woff": "font/woff",
  ".ttf": "font/ttf",
};

function isInsideRoot(absCandidate, rootDir) {
  const rel = path.relative(rootDir, absCandidate);
  return rel === "" || (!rel.startsWith("..") && !path.isAbsolute(rel));
}

function inferProjectRoot(absHtml, explicitRoot) {
  if (explicitRoot) return path.resolve(explicitRoot);
  const htmlDir = path.dirname(absHtml);
  let cur = htmlDir;
  for (let i = 0; i < 5; i++) {
    if (
      ["package.json", "node_modules", "assets", "public"].some((m) =>
        fs.existsSync(path.join(cur, m))
      )
    ) {
      return cur;
    }
    const parent = path.dirname(cur);
    if (parent === cur) break;
    cur = parent;
  }
  return isInsideRoot(absHtml, PROJECT_ROOT) ? PROJECT_ROOT : htmlDir;
}

function startLocalStaticServer(getRoots) {
  return new Promise((resolve, reject) => {
    const server = http.createServer((req, res) => {
      try {
        const rawUrl = decodeURIComponent((req.url || "/").split("?")[0].split("#")[0]);
        const relPath = rawUrl.replace(/^\/+/, "");
        const roots = getRoots();
        for (const root of roots) {
          if (!root) continue;
          const candidate = path.resolve(root, relPath);
          if (!isInsideRoot(candidate, root)) continue;
          let target = candidate;
          if (fs.existsSync(target) && fs.statSync(target).isDirectory()) {
            target = path.join(target, "index.html");
          }
          if (fs.existsSync(target) && fs.statSync(target).isFile()) {
            const ext = path.extname(target).toLowerCase();
            res.writeHead(200, {
              "Content-Type": MIME_MAP[ext] || "application/octet-stream",
              "Cache-Control": "no-store",
            });
            fs.createReadStream(target).pipe(res);
            return;
          }
        }
        res.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
        res.end("Not found");
      } catch (err) {
        res.writeHead(500, { "Content-Type": "text/plain; charset=utf-8" });
        res.end(String(err));
      }
    });
    server.on("error", reject);
    server.listen(0, "127.0.0.1", () => {
      const addr = server.address();
      resolve({ server, port: addr.port });
    });
  });
}

const CHROME_CANDIDATES = [
  process.env.CHROME_BIN,
  // Windows
  "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
  "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe",
  "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
  "C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe",
  // macOS
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
  "/Applications/Chromium.app/Contents/MacOS/Chromium",
  // Linux
  "/usr/bin/google-chrome",
  "/usr/bin/google-chrome-stable",
  "/usr/bin/chromium",
  "/usr/bin/chromium-browser",
  "/usr/bin/microsoft-edge",
].filter(Boolean);

function findBrowserExecutable() {
  for (const candidate of CHROME_CANDIDATES) {
    if (fs.existsSync(candidate)) {
      return candidate;
    }
  }
  throw new Error(
    `No local Chrome/Edge binary found. Checked: ${CHROME_CANDIDATES.join(", ")}`
  );
}

/**
 * In-page desktop evaluation at 1440x900.
 * Computes raw structural measurements, hard desktop checks, and element offenders.
 */
function evaluateDesktopDOM() {
  const VW = window.innerWidth || 1440;
  const VH = window.innerHeight || 900;

  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const median = (arr) => {
    if (!arr || arr.length === 0) return 0;
    const s = [...arr].sort((a, b) => a - b);
    const mid = Math.floor(s.length / 2);
    return s.length % 2 !== 0 ? s[mid] : 0.5 * (s[mid - 1] + s[mid]);
  };

  const parseRGBA = (str) => {
    if (!str || str === "transparent") return [0, 0, 0, 0];
    const m = str.match(/rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)(?:[,/\s]+([\d.]+))?\s*\)/i);
    if (!m) return [0, 0, 0, 0];
    return [
      parseFloat(m[1]),
      parseFloat(m[2]),
      parseFloat(m[3]),
      m[4] !== undefined ? parseFloat(m[4]) : 1,
    ];
  };

  const relLuminance = ([r, g, b]) => {
    const conv = (c) => {
      const s = c / 255;
      return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
    };
    return 0.2126 * conv(r) + 0.7152 * conv(g) + 0.0722 * conv(b);
  };

  const contrastRatio = (rgb1, rgb2) => {
    const l1 = relLuminance(rgb1);
    const l2 = relLuminance(rgb2);
    const lighter = Math.max(l1, l2);
    const darker = Math.min(l1, l2);
    return (lighter + 0.05) / (darker + 0.05);
  };

  const selectorOf = (el) => {
    if (!el || !el.tagName) return "unknown";
    const tag = el.tagName.toLowerCase();
    const id = el.id ? `#${el.id}` : "";
    let cls = "";
    if (typeof el.className === "string" && el.className.trim()) {
      cls =
        "." +
        el.className
          .trim()
          .split(/\s+/)
          .slice(0, 2)
          .join(".");
    }
    return `${tag}${id}${cls}`;
  };

  const isVisible = (el) => {
    if (!el || el.nodeType !== 1) return false;
    const style = window.getComputedStyle(el);
    if (
      style.display === "none" ||
      style.visibility === "hidden" ||
      parseFloat(style.opacity || "1") < 0.05
    ) {
      return false;
    }
    const r = el.getBoundingClientRect();
    return r.width > 1 && r.height > 1;
  };

  const effectiveBg = (el) => {
    let cur = el;
    while (cur && cur.nodeType === 1) {
      const rgba = parseRGBA(window.getComputedStyle(cur).backgroundColor);
      if (rgba[3] >= 0.15) return rgba;
      cur = cur.parentElement;
    }
    return [255, 255, 255, 1];
  };

  const TABLE_TAGS = new Set([
    "TABLE",
    "THEAD",
    "TBODY",
    "TFOOT",
    "TR",
    "TH",
    "TD",
    "CAPTION",
  ]);
  const CONTROL_TAGS = new Set([
    "INPUT",
    "SELECT",
    "TEXTAREA",
    "BUTTON",
    "SUMMARY",
    "CODE",
    "PRE",
    "KBD",
    "LABEL",
  ]);
  const LANDMARK_TAGS = new Set(["HTML", "BODY", "MAIN", "HEADER", "FOOTER", "NAV"]);

  const insideTableOrControl = (el) => {
    let cur = el;
    while (cur && cur.nodeType === 1) {
      if (TABLE_TAGS.has(cur.tagName) || CONTROL_TAGS.has(cur.tagName)) return true;
      cur = cur.parentElement;
    }
    return false;
  };

  const INTERACTIVE_ROLES = new Set([
    "toolbar",
    "tablist",
    "tabpanel",
    "radiogroup",
    "group",
    "menu",
    "menubar",
    "listbox",
    "dialog",
    "alertdialog",
    "status",
    "alert",
  ]);

  // Detect whether a container is a raw candidate for a static-prose "box card"
  // Legitimate interactive panels, toolbars, segmented controls, clickable choice cards,
  // 3D floating HUDs, semantic tables, and compact KPI readouts are 100% exempt.
  const isStaticProseBoxCandidate = (el) => {
    if (!el || el.nodeType !== 1 || !isVisible(el)) return false;
    if (
      LANDMARK_TAGS.has(el.tagName) ||
      TABLE_TAGS.has(el.tagName) ||
      CONTROL_TAGS.has(el.tagName) ||
      ["CANVAS", "VIDEO", "AUDIO", "FIGURE", "DETAILS", "DIALOG", "FIELDSET", "FORM", "OUTPUT"].includes(
        el.tagName
      )
    ) {
      return false;
    }
    const role = (el.getAttribute("role") || "").toLowerCase().trim();
    if (INTERACTIVE_ROLES.has(role) || el.hasAttribute("aria-live")) {
      return false;
    }
    if (el.matches("a[href], button, label")) return false;
    // Exempt containers that hold interactive inputs, canvases, charts, media stages, or >=2 control buttons
    if (
      el.querySelector(
        "input, select, textarea, canvas, video, output, table, meter, progress, [role='tablist'], [role='radiogroup'], [role='toolbar']"
      )
    ) {
      return false;
    }
    const largeSvg = Array.from(el.querySelectorAll("svg")).some((s) => {
      const sr = s.getBoundingClientRect();
      return sr.width >= 100 && sr.height >= 56;
    });
    if (largeSvg) return false;
    const innerButtons = Array.from(el.querySelectorAll("button")).filter((b) => isVisible(b));
    if (innerButtons.length >= 2) return false;

    const r = el.getBoundingClientRect();
    if (r.width >= 0.88 * VW || r.width < 90 || r.height < 44) return false;
    const st = window.getComputedStyle(el);
    const padV = parseFloat(st.paddingTop || "0") + parseFloat(st.paddingBottom || "0");
    const padH = parseFloat(st.paddingLeft || "0") + parseFloat(st.paddingRight || "0");
    if (padV < 12 && padH < 12) return false;

    // Require static prose substance (avoid flagging compact 2-line KPI/spec badges or dl readouts)
    const proseParas = Array.from(el.querySelectorAll("p, li")).filter(
      (p) => isVisible(p) && (p.textContent || "").trim().length >= 18
    );
    const hasHeadingAndCopy =
      Boolean(el.querySelector("h2, h3, h4")) && (el.textContent || "").trim().length >= 24;
    if (proseParas.length === 0 && !hasHeadingAndCopy) return false;

    const bt = parseFloat(st.borderTopWidth || "0") * (st.borderTopStyle !== "none" ? 1 : 0);
    const bb = parseFloat(st.borderBottomWidth || "0") * (st.borderBottomStyle !== "none" ? 1 : 0);
    const bl = parseFloat(st.borderLeftWidth || "0") * (st.borderLeftStyle !== "none" ? 1 : 0);
    const br = parseFloat(st.borderRightWidth || "0") * (st.borderRightStyle !== "none" ? 1 : 0);
    const bTopAlpha = parseRGBA(st.borderTopColor)[3];
    const bLeftAlpha = parseRGBA(st.borderLeftColor)[3];
    const closedBorder =
      bt >= 0.8 && bb >= 0.8 && bl >= 0.8 && br >= 0.8 && bTopAlpha > 0.06 && bLeftAlpha > 0.06;

    const hasCardShadow =
      Boolean(st.boxShadow && st.boxShadow !== "none") && !st.boxShadow.includes("inset");

    const ownBg = parseRGBA(st.backgroundColor);
    const parentBg = el.parentElement ? effectiveBg(el.parentElement) : [255, 255, 255, 1];
    const bgDiff =
      ownBg[3] > 0.1
        ? Math.abs(ownBg[0] - parentBg[0]) +
          Math.abs(ownBg[1] - parentBg[1]) +
          Math.abs(ownBg[2] - parentBg[2])
        : 0;
    const radius = parseFloat(st.borderTopLeftRadius || "0");
    const tintedCard = bgDiff > 20 && (radius >= 4 || (padV >= 16 && padH >= 16));

    return Boolean(closedBorder || hasCardShadow || tintedCard);
  };

  const mainRoot = document.querySelector("main") || document.body;

  // Unwrap single-child pure wrapper divs to expose structural top-level bands
  const getTopBands = (root) => {
    let cur = root;
    while (cur) {
      const kids = Array.from(cur.children).filter(
        (c) => isVisible(c) && !["SCRIPT", "STYLE", "DIALOG"].includes(c.tagName)
      );
      if (kids.length === 1 && kids[0].tagName === "DIV") {
        cur = kids[0];
      } else {
        return kids;
      }
    }
    return [];
  };

  let topBands = getTopBands(mainRoot);
  if (topBands.length <= 1 && mainRoot !== document.body) {
    const bodyBands = getTopBands(document.body);
    if (bodyBands.length > topBands.length) topBands = bodyBands;
  }

  // --- 1. Gestalt Intra/Inter Gap Ratio (g0) ---
  const hOverlapRatio = (a, b) => {
    const overlap = Math.max(0, Math.min(a.right, b.right) - Math.max(a.left, b.left));
    const minW = Math.max(1, Math.min(a.width, b.width));
    return overlap / minW;
  };
  const vOverlapRatio = (a, b) => {
    const overlap = Math.max(0, Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top));
    const minH = Math.max(1, Math.min(a.height, b.height));
    return overlap / minH;
  };

  const interGaps = [];
  const intraGaps = [];
  const spacingOffenders = [];

  // Inter-band vertical gaps
  for (let i = 0; i < topBands.length - 1; i++) {
    const rA = topBands[i].getBoundingClientRect();
    const rB = topBands[i + 1].getBoundingClientRect();
    if (hOverlapRatio(rA, rB) >= 0.3 && rB.top >= rA.bottom - 2) {
      const g = Math.max(0, rB.top - rA.bottom);
      if (g <= 260) interGaps.push(g);
    }
  }

  // Inspect composite containers (grids/lists/sections with >=2 child groups) vs leaf units
  const candidateContainers = Array.from(
    mainRoot.querySelectorAll("section, article, div, ul, ol, dl, figure")
  ).filter((el) => isVisible(el) && !insideTableOrControl(el));

  const ATOMIC_TAGS = new Set([
    "H1",
    "H2",
    "H3",
    "H4",
    "H5",
    "H6",
    "P",
    "FIGCAPTION",
    "BLOCKQUOTE",
    "IMG",
    "SVG",
    "PRE",
    "TABLE",
    "DT",
    "DD",
  ]);

  for (const container of candidateContainers) {
    const kids = Array.from(container.children).filter(
      (c) => isVisible(c) && !["SCRIPT", "STYLE"].includes(c.tagName)
    );
    if (kids.length < 2 || kids.length > 24) continue;

    // Classify whether kids are composite peer groups (each holding >=2 visible descendants or atomic elements)
    const compositeKids = kids.filter(
      (k) => !ATOMIC_TAGS.has(k.tagName) && k.querySelectorAll("h1,h2,h3,h4,p,li,img,svg,dd,span").length >= 2
    );
    const atomicKids = kids.filter(
      (k) => ATOMIC_TAGS.has(k.tagName) || k.children.length === 0
    );

    if (compositeKids.length >= 2 && compositeKids.length >= 0.6 * kids.length) {
      // Peer composite groups: measure inter-group gaps (vertical or horizontal row neighbors)
      for (let i = 0; i < compositeKids.length - 1; i++) {
        const a = compositeKids[i].getBoundingClientRect();
        const b = compositeKids[i + 1].getBoundingClientRect();
        if (hOverlapRatio(a, b) >= 0.35 && b.top >= a.bottom - 2) {
          const g = Math.max(0, b.top - a.bottom);
          if (g <= 200) interGaps.push(g);
        } else if (vOverlapRatio(a, b) >= 0.45 && b.left >= a.right - 2) {
          const g = Math.max(0, b.left - a.right);
          if (g <= 160) interGaps.push(g);
        }
      }
    } else if (atomicKids.length >= 2) {
      // Leaf unit: measure intra-unit vertical gaps between stacked atomic children
      const unitIntra = [];
      for (let i = 0; i < kids.length - 1; i++) {
        const a = kids[i].getBoundingClientRect();
        const b = kids[i + 1].getBoundingClientRect();
        if (hOverlapRatio(a, b) >= 0.3 && b.top >= a.bottom - 2) {
          const g = Math.max(0, b.top - a.bottom);
          if (g <= 90) {
            intraGaps.push(g);
            unitIntra.push(g);
          }
        }
      }
      if (unitIntra.length >= 2 && median(unitIntra) >= 18) {
        spacingOffenders.push({
          selector: selectorOf(container),
          median_intra_px: Math.round(median(unitIntra)),
          bbox: {
            top: Math.round(container.getBoundingClientRect().top),
            height: Math.round(container.getBoundingClientRect().height),
          },
        });
      }
    }
  }

  const medIntra = intraGaps.length ? median(intraGaps) : 12;
  const medInter = interGaps.length ? median(interGaps) : 28;
  const g0_intra_inter_gap_ratio = clamp(
    medIntra / Math.max(1, medIntra + medInter),
    0,
    1
  );
  const filteredSpacingOffenders = spacingOffenders.filter(
    (o) => o.median_intra_px >= 0.8 * medInter
  );

  // --- 2. Homogenized Static-Prose Box-Card Grid Rate (g1) ---
  // Keep only innermost static-prose box candidates (avoid double-counting outer wrapper + inner cards)
  const rawStaticBoxes = Array.from(mainRoot.querySelectorAll("*")).filter((el) =>
    isStaticProseBoxCandidate(el)
  );
  const leafStaticBoxes = rawStaticBoxes.filter(
    (el) => !rawStaticBoxes.some((other) => other !== el && el.contains(other))
  );

  // Classify a static prose box as homogenized card-wall slop ONLY when it belongs to a
  // multi-card peer grid (>=3 similar-sized boxed siblings in the same grid/list container with
  // at least one horizontal row neighbor, or >=5 row-paired static prose cards across mainRoot).
  const gridContainerOf = (node) => {
    let p = node.parentElement;
    while (p && p !== mainRoot && p.children.length === 1 && p.parentElement) {
      p = p.parentElement;
    }
    return p || mainRoot;
  };
  const boxCardSet = new Set();
  const rowPairedCandidates = [];
  for (const el of leafStaticBoxes) {
    const rA = el.getBoundingClientRect();
    const containerEl = gridContainerOf(el);
    let similarPeers = 0;
    let hasRowPeer = false;
    for (const other of leafStaticBoxes) {
      if (other === el || gridContainerOf(other) !== containerEl) continue;
      const rB = other.getBoundingClientRect();
      const wDiff = Math.abs(rA.width - rB.width) / Math.max(1, Math.max(rA.width, rB.width));
      const hDiff = Math.abs(rA.height - rB.height) / Math.max(1, Math.max(rA.height, rB.height));
      if (wDiff <= 0.36 && hDiff <= 0.48) {
        similarPeers++;
        if (Math.abs(rA.top - rB.top) <= 0.45 * Math.min(rA.height, rB.height)) {
          hasRowPeer = true;
        }
      }
    }
    if (hasRowPeer) rowPairedCandidates.push(el);
    if (similarPeers >= 2 && hasRowPeer) {
      boxCardSet.add(el);
    }
  }
  if (rowPairedCandidates.length >= 5) {
    for (const el of rowPairedCandidates) boxCardSet.add(el);
  }

  const boxCardOffenders = Array.from(boxCardSet)
    .slice(0, 10)
    .map((el) => {
      const r = el.getBoundingClientRect();
      return {
        selector: selectorOf(el),
        width: Math.round(r.width),
        height: Math.round(r.height),
        top: Math.round(r.top),
      };
    });

  const contentLeaves = Array.from(
    mainRoot.querySelectorAll("h1, h2, h3, h4, p, li, figure, blockquote, dd")
  ).filter((el) => {
    if (!isVisible(el) || insideTableOrControl(el)) return false;
    if (el.closest("nav")) return false;
    const txt = (el.textContent || "").trim();
    if (el.tagName !== "FIGURE" && txt.length < 4) return false;
    return true;
  });

  let enclosedCount = 0;
  for (const leaf of contentLeaves) {
    let cur = leaf.parentElement;
    let boxed = false;
    while (cur && cur !== mainRoot && cur !== document.body) {
      if (boxCardSet.has(cur)) {
        boxed = true;
        break;
      }
      cur = cur.parentElement;
    }
    if (boxed) enclosedCount++;
  }
  const g1_box_card_enclosure_rate =
    contentLeaves.length > 0 ? clamp(enclosedCount / contentLeaves.length, 0, 1) : 0;

  // --- 3. First-Fold Unit Integrity (g2) ---
  const h1 = document.querySelector("main h1, h1");
  const headerEl = document.querySelector("body > header, header");
  const headerH = headerEl && isVisible(headerEl) ? headerEl.getBoundingClientRect().height : 0;
  const chromeScore = headerH <= 96 ? 1.0 : clamp(1.0 - (headerH - 96) / 220, 0.2, 1.0);

  let h1Score = 0.25;
  if (h1 && isVisible(h1)) {
    const hr = h1.getBoundingClientRect();
    if (hr.bottom <= 440 && hr.top >= 0) h1Score = 1.0;
    else if (hr.bottom <= VH) h1Score = clamp(1.0 - ((hr.bottom - 440) / (VH - 440)) * 0.65, 0.3, 1.0);
    else h1Score = 0.1;
  }

  const firstFoldSevered = [];
  let severPenalty = 0;
  // Check hero figures/stages/tables near top fold
  const topVisuals = Array.from(
    mainRoot.querySelectorAll("figure, img, svg, video, table, .hero-stage, .hero-visual, .workbench")
  ).filter((el) => {
    if (!isVisible(el)) return false;
    const r = el.getBoundingClientRect();
    return r.top < 780 && r.height >= 160 && r.width >= 220;
  });

  for (const vis of topVisuals) {
    const r = vis.getBoundingClientRect();
    // Avoid penalizing long multi-row tables whose top 3+ rows ARE visible; penalize single visual/hero blocks that sever across 900px or push caption below fold
    if (vis.tagName !== "TABLE" && r.top < 720 && r.bottom > VH + 18) {
      severPenalty = Math.max(severPenalty, clamp((r.bottom - VH) / 320, 0.22, 0.55));
      firstFoldSevered.push({
        selector: selectorOf(vis),
        top: Math.round(r.top),
        bottom: Math.round(r.bottom),
        reason: "visual_block_crosses_900px_fold",
      });
    }
    if (vis.tagName === "FIGURE") {
      const cap = vis.querySelector("figcaption");
      if (cap && isVisible(cap) && cap.getBoundingClientRect().bottom > VH + 12 && r.top < 650) {
        severPenalty = Math.max(severPenalty, 0.42);
        firstFoldSevered.push({
          selector: selectorOf(cap),
          top: Math.round(cap.getBoundingClientRect().top),
          bottom: Math.round(cap.getBoundingClientRect().bottom),
          reason: "caption_pushed_below_900px_fold",
        });
      }
    }
  }

  // Also check if primary task body below H1 starts before 740px
  let taskArrival = 0.4;
  const meaningfulAfterH1 = Array.from(
    mainRoot.querySelectorAll("table, form, article p, section p, figure, .spec-matrix, button, select")
  ).filter((el) => isVisible(el) && el.getBoundingClientRect().top >= 80);
  if (meaningfulAfterH1.length > 0) {
    const firstTop = Math.min(...meaningfulAfterH1.map((e) => e.getBoundingClientRect().top));
    if (firstTop <= 560) taskArrival = 1.0;
    else if (firstTop <= 820) taskArrival = clamp(1.0 - ((firstTop - 560) / 260) * 0.6, 0.35, 1.0);
    else {
      taskArrival = 0.15;
      firstFoldSevered.push({
        selector: selectorOf(meaningfulAfterH1[0]),
        top: Math.round(firstTop),
        bottom: Math.round(meaningfulAfterH1[0].getBoundingClientRect().bottom),
        reason: "primary_task_content_pushed_near_or_below_fold",
      });
    }
  }
  const g2_first_fold_unit_integrity = clamp(
    0.35 * h1Score + 0.45 * taskArrival + 0.2 * chromeScore - severPenalty,
    0,
    1
  );

  // --- 4. Figure-Ground Openness (g3) via 10px Tight Occupancy Grid over Active Page Band ---
  let maxVisibleBottom = 360;
  for (const el of document.body.querySelectorAll("*")) {
    if (!isVisible(el)) continue;
    const b = el.getBoundingClientRect().bottom;
    if (b > maxVisibleBottom && b < 6000) maxVisibleBottom = b;
  }
  const docH = clamp(Math.ceil(maxVisibleBottom + 24), 320, 2700);
  const CELL = 10;
  const gw = Math.ceil(VW / CELL);
  const gh = Math.ceil(docH / CELL);
  const grid = new Float32Array(gw * gh);

  const paintRect = (left, top, right, bottom, weight) => {
    const x0 = clamp(Math.floor(left / CELL), 0, gw - 1);
    const x1 = clamp(Math.ceil(right / CELL), 0, gw);
    const y0 = clamp(Math.floor(top / CELL), 0, gh - 1);
    const y1 = clamp(Math.ceil(bottom / CELL), 0, gh);
    for (let y = y0; y < y1; y++) {
      const row = y * gw;
      for (let x = x0; x < x1; x++) {
        if (weight > grid[row + x]) grid[row + x] = weight;
      }
    }
  };

  // Tight text line rects via Range.getClientRects()
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const range = document.createRange();
  let tNode;
  while ((tNode = walker.nextNode())) {
    if (!tNode.nodeValue || !tNode.nodeValue.trim()) continue;
    const pEl = tNode.parentElement;
    if (!pEl || !isVisible(pEl) || ["SCRIPT", "STYLE", "TITLE"].includes(pEl.tagName)) continue;
    range.selectNodeContents(tNode);
    const rects = range.getClientRects();
    for (const rc of rects) {
      if (rc.width > 1 && rc.height > 1 && rc.top < docH && rc.bottom > 0) {
        paintRect(rc.left, rc.top, rc.right, rc.bottom, 1.0);
      }
    }
  }

  // Media, controls, and structured data tables visually claim layout ground
  for (const el of document.querySelectorAll("img, svg, video, canvas, button, input, select, textarea")) {
    if (!isVisible(el)) continue;
    const rc = el.getBoundingClientRect();
    if (rc.top < docH && rc.bottom > 0 && rc.width < 0.95 * VW) {
      paintRect(rc.left, rc.top, rc.right, rc.bottom, 0.92);
    }
  }
  for (const tbl of document.querySelectorAll("table")) {
    if (!isVisible(tbl)) continue;
    const rc = tbl.getBoundingClientRect();
    if (rc.top < docH && rc.bottom > 0) {
      paintRect(rc.left, rc.top, rc.right, rc.bottom, 0.58);
    }
  }

  // Box cards visually claim ground enclosure
  for (const card of boxCardSet) {
    const rc = card.getBoundingClientRect();
    if (rc.top < docH && rc.bottom > 0) {
      paintRect(rc.left, rc.top, rc.right, rc.bottom, 0.62);
    }
  }

  let occupiedSum = 0;
  for (let i = 0; i < grid.length; i++) occupiedSum += grid[i];
  const occRatio = occupiedSum / Math.max(1, grid.length);
  const g3_figure_ground_openness = clamp(1.0 - occRatio, 0, 1);

  // --- 5. Prose Measure Ratio (g4) & 6. Multi-Width Differentiation (g5) ---
  const proseCandidates = Array.from(
    mainRoot.querySelectorAll("p, blockquote, dd, article li, section li")
  ).filter((el) => {
    if (!isVisible(el) || el.closest("table") || el.closest("nav")) return false;
    const txt = (el.textContent || "").trim();
    return txt.length >= 28;
  });

  const overwideProseOffenders = [];
  const proseWidths = [];
  for (const p of proseCandidates) {
    const st = window.getComputedStyle(p);
    const r = p.getBoundingClientRect();
    const contentW = Math.max(40, r.width - parseFloat(st.paddingLeft || "0") - parseFloat(st.paddingRight || "0"));
    const weightCopies = Math.max(1, Math.min(6, Math.round((p.textContent || "").trim().length / 60)));
    for (let k = 0; k < weightCopies; k++) proseWidths.push(contentW);
    if (contentW > 860) {
      overwideProseOffenders.push({
        selector: selectorOf(p),
        width_px: Math.round(contentW),
        chars: (p.textContent || "").trim().length,
      });
    }
  }
  const medProseW = proseWidths.length > 0 ? median(proseWidths) : 640;
  const g4_prose_measure_ratio = clamp(medProseW / VW, 0, 1);

  // Multi-width role differentiation across prose, wide stages/tables/grids, and compact notes/asides
  const roleWidths = [];
  if (proseWidths.length > 0) roleWidths.push(medProseW);
  for (const el of mainRoot.querySelectorAll("table, figure, aside, dl, pre, .wide-stage, .comparison-grid")) {
    if (!isVisible(el)) continue;
    const w = el.getBoundingClientRect().width;
    if (w >= 160 && w <= VW) roleWidths.push(w);
  }
  for (const band of topBands) {
    const kids = Array.from(band.children).filter((c) => isVisible(c));
    for (const k of kids) {
      const w = k.getBoundingClientRect().width;
      if (w >= 180 && w <= VW) roleWidths.push(w);
    }
  }
  let g5_multi_width_differentiation = 0.12;
  if (roleWidths.length >= 2) {
    const sortedW = [...roleWidths].sort((a, b) => a - b);
    const p15 = sortedW[Math.floor(0.15 * (sortedW.length - 1))];
    const p88 = sortedW[Math.floor(0.88 * (sortedW.length - 1))];
    g5_multi_width_differentiation = clamp((p88 - p15) / Math.max(400, p88), 0, 1);
  }

  // --- 7. Typographic Hierarchy Span (g6) ---
  const bodyEls = Array.from(mainRoot.querySelectorAll("p, td, li, dd")).filter((e) => isVisible(e));
  const bodySizes = bodyEls.map((e) => parseFloat(window.getComputedStyle(e).fontSize || "16"));
  const bodyWeights = bodyEls.map((e) => parseFloat(window.getComputedStyle(e).fontWeight || "400") || 400);
  const fsBody = bodySizes.length > 0 ? median(bodySizes) : 16;
  const fwBody = bodyWeights.length > 0 ? median(bodyWeights) : 400;

  const h1Fs =
    h1 && isVisible(h1) ? parseFloat(window.getComputedStyle(h1).fontSize || String(fsBody)) : fsBody;
  const h1Fw =
    h1 && isVisible(h1) ? parseFloat(window.getComputedStyle(h1).fontWeight || "700") || 700 : fwBody;

  const h2Els = Array.from(mainRoot.querySelectorAll("h2")).filter((e) => isVisible(e));
  const fsH2 =
    h2Els.length > 0
      ? median(h2Els.map((e) => parseFloat(window.getComputedStyle(e).fontSize || String(fsBody))))
      : 0.5 * (h1Fs + fsBody);

  const scaleLog = Math.log(Math.max(1, h1Fs / Math.max(10, fsBody))) / Math.log(4.2);
  const hasTier = fsH2 >= 1.18 * fsBody && fsH2 <= 0.88 * Math.max(h1Fs, fsBody + 4) ? 0.1 : 0.0;
  const hasWeightContrast = Math.abs(h1Fw - fwBody) >= 180 ? 0.08 : 0.0;
  const g6_typographic_hierarchy_span = clamp(0.82 * scaleLog + hasTier + hasWeightContrast, 0, 1);

  // --- 8. Section Rhythm Diversity (g7) ---
  let g7_section_rhythm_diversity = 0.18;
  if (topBands.length >= 2) {
    const heights = [];
    const colCounts = [];
    for (const band of topBands) {
      const br = band.getBoundingClientRect();
      heights.push(br.height);
      const kids = Array.from(band.querySelectorAll(":scope > *")).filter((c) => isVisible(c));
      // Count distinct horizontal column slots on the first visual row of children
      const leftSlots = [];
      for (const k of kids) {
        const kr = k.getBoundingClientRect();
        if (kr.top <= br.top + Math.min(260, 0.65 * br.height)) {
          if (!leftSlots.some((x) => Math.abs(x - kr.left) < 36)) {
            leftSlots.push(kr.left);
          }
        }
      }
      colCounts.push(Math.max(1, leftSlots.length));
    }
    const meanH = heights.reduce((a, b) => a + b, 0) / heights.length;
    const stdH = Math.sqrt(
      heights.reduce((s, h) => s + Math.pow(h - meanH, 2), 0) / heights.length
    );
    const cvH = clamp(stdH / Math.max(80, meanH), 0, 1);

    let transitions = 0;
    for (let i = 0; i < colCounts.length - 1; i++) {
      if (colCounts[i] !== colCounts[i + 1] || Math.abs(heights[i] - heights[i + 1]) > 0.35 * meanH) {
        transitions++;
      }
    }
    const transRate = transitions / Math.max(1, colCounts.length - 1);
    g7_section_rhythm_diversity = clamp(0.55 * cvH + 0.45 * transRate, 0, 1);
  }

  // --- 9. Axis Alignment Coherence (g8) ---
  const alignEls = Array.from(
    document.querySelectorAll("header > *, main h1, main h2, main h3, main p, main table, main figure, main section > *, main article > *")
  ).filter((el) => {
    if (!isVisible(el)) return false;
    const r = el.getBoundingClientRect();
    return r.width >= 90 && r.top < 2600;
  });

  let g8_axis_alignment_coherence = 0.8;
  if (alignEls.length >= 4) {
    const xCoords = [];
    for (const el of alignEls) {
      const r = el.getBoundingClientRect();
      const centerDist = Math.abs(r.left + 0.5 * r.width - 0.5 * VW);
      // Treat intentional centered axis as rail X = -100, otherwise left edge X
      xCoords.push(centerDist <= 10 ? -100 : Math.round(r.left));
    }
    const remaining = [...xCoords];
    let covered = 0;
    for (let railIdx = 0; railIdx < 3 && remaining.length > 0; railIdx++) {
      let bestCenter = remaining[0];
      let bestHits = [];
      for (const candidate of remaining) {
        const hits = remaining.filter((x) => Math.abs(x - candidate) <= 10);
        if (hits.length > bestHits.length) {
          bestHits = hits;
          bestCenter = candidate;
        }
      }
      covered += bestHits.length;
      for (let j = remaining.length - 1; j >= 0; j--) {
        if (Math.abs(remaining[j] - bestCenter) <= 10) remaining.splice(j, 1);
      }
    }
    g8_axis_alignment_coherence = clamp(covered / xCoords.length, 0, 1);
  }

  // --- 10. Media & Table Caption/Control Coupling (g9) ---
  const mediaUnits = Array.from(mainRoot.querySelectorAll("figure, table")).filter((el) =>
    isVisible(el)
  );
  let g9_media_caption_coupling = 0.86;
  if (mediaUnits.length > 0) {
    const scores = [];
    for (const u of mediaUnits) {
      const ur = u.getBoundingClientRect();
      if (u.tagName === "FIGURE") {
        const cap = u.querySelector("figcaption");
        if (!cap || !isVisible(cap)) {
          scores.push(0.45);
        } else {
          const cr = cap.getBoundingClientRect();
          const coVisible = ur.height <= 0.88 * VH ? 1.0 : 0.35;
          const tight = cr.height < 140 ? 1.0 : 0.7;
          scores.push(0.65 * coVisible + 0.35 * tight);
        }
      } else if (u.tagName === "TABLE") {
        const hasCapOrHead = Boolean(u.querySelector("caption, thead th"));
        scores.push(hasCapOrHead ? 0.94 : 0.45);
      }
    }
    g9_media_caption_coupling = clamp(
      scores.reduce((a, b) => a + b, 0) / scores.length,
      0,
      1
    );
  } else {
    // Fallback check on raw standalone images lacking <figure>/<figcaption>
    const rawImgs = Array.from(mainRoot.querySelectorAll("img")).filter(
      (im) => isVisible(im) && im.getBoundingClientRect().height > 140
    );
    if (rawImgs.length > 0) {
      const oversized = rawImgs.some((im) => im.getBoundingClientRect().height > 0.85 * VH);
      g9_media_caption_coupling = oversized ? 0.32 : 0.65;
    }
  }

  // --- 11. Parallel Comparison Density (g10) ---
  let compPoints = 0;
  for (const tbl of mainRoot.querySelectorAll("table")) {
    if (!isVisible(tbl)) continue;
    const rows = Array.from(tbl.querySelectorAll("tbody tr")).filter((tr) => isVisible(tr));
    const cols = Math.max(
      tbl.querySelectorAll("thead th").length,
      rows[0] ? rows[0].querySelectorAll("th, td").length : 0
    );
    if (rows.length >= 2 && cols >= 3) {
      compPoints += Math.min(32, rows.length * cols);
    }
  }
  // Also count aligned dl / spec-grid rows (`dt` + `dd` pairs or explicit data-spec rows)
  const dts = Array.from(mainRoot.querySelectorAll("dl dt")).filter((e) => isVisible(e));
  if (dts.length >= 3) {
    compPoints += Math.min(18, dts.length * 1.8);
  }
  // Synchronized interactive workbench controls + live metrics panel
  const formControls = Array.from(
    mainRoot.querySelectorAll("select, input[type='range'], input[type='checkbox'], input[type='radio'], input[type='search']")
  ).filter((e) => isVisible(e));
  if (formControls.length >= 2) {
    compPoints += Math.min(10, formControls.length * 2.2);
  }
  const g10_parallel_comparison_density = clamp(compPoints / 30.0, 0, 1);

  // --- Hard Usability Checks on Desktop ---
  const docScrollW = Math.max(
    document.documentElement.scrollWidth,
    document.body ? document.body.scrollWidth : 0
  );
  const noOverflowDesktop = docScrollW <= VW + 2;

  // Contrast check on visible text samples
  let lowContrastCount = 0;
  let checkedContrast = 0;
  for (const el of Array.from(mainRoot.querySelectorAll("h1, h2, h3, p, td, th, label, button, a")).slice(0, 60)) {
    if (!isVisible(el) || !(el.textContent || "").trim()) continue;
    const fg = parseRGBA(window.getComputedStyle(el).color);
    const bg = effectiveBg(el);
    const ratio = contrastRatio(fg, bg);
    const fs = parseFloat(window.getComputedStyle(el).fontSize || "16");
    const minReq = fs >= 22 ? 3.0 : 4.2;
    checkedContrast++;
    if (ratio < minReq) lowContrastCount++;
  }
  const textContrastPass = checkedContrast === 0 || lowContrastCount / checkedContrast <= 0.08;

  // Interactive control size & unclipped check
  const controls = Array.from(document.querySelectorAll("button, input, select, textarea")).filter(
    (c) => isVisible(c)
  );
  let clippedControls = 0;
  for (const c of controls) {
    const r = c.getBoundingClientRect();
    if (r.height < 24 || r.width < 24 || r.right > VW + 4 || r.left < -4) {
      clippedControls++;
    }
  }

  // =========================================================================
  // v2 Craft, Tonal/Chromatic Tension, Typography & Stage Candidate Probes
  // =========================================================================
  const rgbToHsv = ([r, g, b]) => {
    const rn = r / 255;
    const gn = g / 255;
    const bn = b / 255;
    const mx = Math.max(rn, gn, bn);
    const mn = Math.min(rn, gn, bn);
    const d = mx - mn;
    let h = 0;
    if (d > 1e-6) {
      if (mx === rn) h = ((gn - bn) / d + (gn < bn ? 6 : 0)) * 60;
      else if (mx === gn) h = ((bn - rn) / d + 2) * 60;
      else h = ((rn - gn) / d + 4) * 60;
    }
    const s = mx <= 1e-6 ? 0 : d / mx;
    return [h, s, mx];
  };

  // Primary visual media bounding rects inside 1440x900 screenshot for pixel entropy & texture analysis
  const mediaBoxes = [];
  const mediaCandidates = Array.from(
    document.querySelectorAll("img, canvas, video, svg, [data-visual-anchor]")
  );
  for (const mEl of mediaCandidates) {
    if (!isVisible(mEl)) continue;
    if (mEl.tagName === "SVG" && mEl.closest("[data-visual-anchor]")) continue;
    const r = mEl.getBoundingClientRect();
    if (r.width < 80 || r.height < 60) continue;
    const x0 = Math.max(0, Math.round(r.left));
    const y0 = Math.max(0, Math.round(r.top));
    const x1 = Math.min(VW, Math.round(r.right));
    const y1 = Math.min(VH, Math.round(r.bottom));
    if (x1 - x0 >= 48 && y1 - y0 >= 40) {
      mediaBoxes.push({
        selector: selectorOf(mEl),
        tag: mEl.tagName.toLowerCase(),
        x: x0,
        y: y0,
        width: x1 - x0,
        height: y1 - y0,
        area: (x1 - x0) * (y1 - y0),
      });
    }
  }
  mediaBoxes.sort((a, b) => b.area - a.area);

  // p1_dom: Tonal & Chromatic Tension (multi-tier contrast + intentional ground + focal accent - purple slop)
  const bodyBg = effectiveBg(document.body);
  const bodyLum = relLuminance(bodyBg);
  const contrastSamples = [];
  let focalAccentHits = 0;
  for (const el of Array.from(
    mainRoot.querySelectorAll("h1, h2, h3, p, span, a, button, th, td, label, strong")
  ).slice(0, 90)) {
    if (!isVisible(el) || !(el.textContent || "").trim()) continue;
    const st = window.getComputedStyle(el);
    const fg = parseRGBA(st.color);
    const bg = effectiveBg(el);
    contrastSamples.push(contrastRatio(fg, bg));
    const [fh, fs, fv] = rgbToHsv(fg);
    const [bh, bs, bv] = rgbToHsv(bg);
    if ((fs >= 0.34 && fv >= 0.32 && !(fh >= 252 && fh <= 302)) || (bs >= 0.34 && bv >= 0.28 && !(bh >= 252 && bh <= 302))) {
      const r = el.getBoundingClientRect();
      if (r.width * r.height <= VW * VH * 0.16) focalAccentHits++;
    }
  }
  contrastSamples.sort((a, b) => a - b);
  const p90Contrast = contrastSamples.length
    ? contrastSamples[Math.min(contrastSamples.length - 1, Math.floor(contrastSamples.length * 0.9))]
    : 7.0;
  const hasSecondaryTier = contrastSamples.some((c) => c >= 4.3 && c <= 8.8);
  const intentionalGround =
    bodyLum <= 0.065 || // deep obsidian / studio dark ground
    (bodyLum >= 0.78 && bodyLum <= 0.97 && (Math.abs(bodyBg[0] - bodyBg[2]) >= 5 || bodyBg[0] < 252)); // warm editorial paper or tinted cool slate

  let cssPurpleGradientArea = 0;
  for (const el of Array.from(document.querySelectorAll("body, header, main, section, div")).slice(0, 80)) {
    if (!isVisible(el)) continue;
    const bgImg = window.getComputedStyle(el).backgroundImage || "";
    if (bgImg.includes("gradient")) {
      const rgbMatches = bgImg.match(/rgba?\(\s*[\d.]+[,\s]+[\d.]+[,\s]+[\d.]+/gi) || [];
      let purpleStops = 0;
      for (const m of rgbMatches) {
        const c = parseRGBA(m + ")");
        const [h, s, v] = rgbToHsv(c);
        if (h >= 246 && h <= 308 && s >= 0.35 && v >= 0.3) purpleStops++;
      }
      if (purpleStops >= 1) {
        const r = el.getBoundingClientRect();
        cssPurpleGradientArea += Math.min(VW * VH, r.width * r.height);
      }
    }
  }
  const cssPurplePenalty = clamp(cssPurpleGradientArea / (VW * VH * 0.22), 0, 0.55);
  const primaryContrastScore = clamp((p90Contrast - 6.0) / 7.5, 0, 1);
  const tierScore = hasSecondaryTier ? 1.0 : 0.25;
  const groundScore = intentionalGround ? 1.0 : 0.30;
  const accentScore = focalAccentHits >= 1 ? 1.0 : 0.32;
  const p1_dom_tension = clamp(
    0.34 * primaryContrastScore +
      0.22 * tierScore +
      0.24 * groundScore +
      0.20 * accentScore -
      cssPurplePenalty,
    0,
    1
  );

  // p2: Display Typographic Confidence (CJK- & warmth-aware scale, natural/intentional tracking, flexible eyebrow cues, voice pairing)
  const h1El = document.querySelector("main h1, header h1, h1");
  let h1ScaleScore = 0.2;
  let h1TrackingScore = 0.28;
  let h1LeadingScore = 0.35;
  let h1Family = "";
  let h1HasCJK = false;
  if (h1El && isVisible(h1El)) {
    const h1St = window.getComputedStyle(h1El);
    const fs = parseFloat(h1St.fontSize || "24");
    const lsRaw = h1St.letterSpacing;
    const lsPx = lsRaw === "normal" ? 0 : parseFloat(lsRaw || "0");
    const lhRaw = h1St.lineHeight;
    const lhPx = lhRaw === "normal" ? fs * 1.28 : parseFloat(lhRaw || String(fs * 1.25));
    h1Family = (h1St.fontFamily || "").toLowerCase();
    h1HasCJK = /[\u4e00-\u9fff]/.test(h1El.textContent || "");
    h1ScaleScore = clamp((fs / Math.max(13, fsBody) - 1.32) / 1.45, 0, 1);
    const lsEm = lsPx / Math.max(16, fs);
    if (h1HasCJK) {
      if ((lsEm >= -0.035 && lsEm <= -0.004) || (lsEm >= 0.006 && lsEm <= 0.08)) {
        h1TrackingScore = 1.0;
      } else if (Math.abs(lsEm) < 0.006 && h1ScaleScore >= 0.42) {
        h1TrackingScore = 0.92;
      } else {
        h1TrackingScore = 0.32;
      }
      const lhRatio = lhPx / Math.max(16, fs);
      if (lhRatio >= 0.96 && lhRatio <= 1.32) h1LeadingScore = 1.0;
      else if (lhRatio <= 1.42) h1LeadingScore = 0.72;
      else h1LeadingScore = 0.30;
    } else {
      if (lsEm <= -0.012) h1TrackingScore = 1.0;
      else if (lsEm <= 0.01 && h1ScaleScore >= 0.52) h1TrackingScore = 0.80;
      else h1TrackingScore = 0.24;
      const lhRatio = lhPx / Math.max(16, fs);
      if (lhRatio >= 0.95 && lhRatio <= 1.24) h1LeadingScore = 1.0;
      else if (lhRatio <= 1.34) h1LeadingScore = 0.65;
      else h1LeadingScore = 0.28;
    }
  }

  let trackedKickers = 0;
  let eyebrowCueHits = 0;
  let hasTabularOrMono = false;
  const fontFamiliesSeen = new Set();
  if (h1Family) fontFamiliesSeen.add(h1Family.split(",")[0].replace(/['"]/g, "").trim());
  for (const el of Array.from(
    document.querySelectorAll("p, span, small, h2, h3, th, td, code, kbd, output, label, [data-kicker]")
  ).slice(0, 130)) {
    if (!isVisible(el)) continue;
    const st = window.getComputedStyle(el);
    const fs = parseFloat(st.fontSize || "16");
    const lsPx = st.letterSpacing === "normal" ? 0 : parseFloat(st.letterSpacing || "0");
    const fam = (st.fontFamily || "").toLowerCase();
    if (fam) fontFamiliesSeen.add(fam.split(",")[0].replace(/['"]/g, "").trim());
    const txtLen = (el.textContent || "").trim().length;
    if (fs <= 15 && lsPx / Math.max(10, fs) >= 0.04 && txtLen >= 2 && txtLen <= 48) {
      trackedKickers++;
      eyebrowCueHits++;
    } else if (fs <= 14.5 && txtLen >= 2 && txtLen <= 36) {
      const rad = parseFloat(st.borderTopLeftRadius || "0");
      const bgAlpha = parseRGBA(st.backgroundColor)[3];
      const nextSib = el.nextElementSibling;
      const precedesHeading = Boolean(nextSib && /^H[1-3]$/.test(nextSib.tagName));
      if (
        el.tagName === "SMALL" ||
        el.hasAttribute("data-kicker") ||
        precedesHeading ||
        (rad >= 6 && bgAlpha >= 0.08)
      ) {
        eyebrowCueHits++;
      }
    }
    if (
      (st.fontVariantNumeric || "").includes("tabular-nums") ||
      fam.includes("mono") ||
      fam.includes("consolas") ||
      fam.includes("jetbrains")
    ) {
      hasTabularOrMono = true;
    }
  }
  const eyebrowScore = eyebrowCueHits >= 1 ? 1.0 : 0.14;
  let voicePairingScore = 0.18;
  if (fontFamiliesSeen.size >= 2 && hasTabularOrMono) {
    voicePairingScore = 1.0;
  } else if (fontFamiliesSeen.size >= 2 && g10_parallel_comparison_density < 0.45) {
    voicePairingScore = 0.96;
  } else if (fontFamiliesSeen.size >= 2 || hasTabularOrMono) {
    voicePairingScore = 0.78;
  }
  // Dense technical workbenches with crisp compact h1 (>=25px) + tabular-nums + eyebrow cues get compact-precision credit
  const compactWorkbenchBonus =
    hasTabularOrMono && eyebrowCueHits >= 1 && h1ScaleScore >= 0.25 && g10_parallel_comparison_density >= 0.55
      ? 0.22
      : 0.0;
  const p2_display_typographic_confidence = clamp(
    0.30 * Math.min(1.0, h1ScaleScore + compactWorkbenchBonus) +
      0.20 * h1TrackingScore +
      0.16 * h1LeadingScore +
      0.17 * eyebrowScore +
      0.17 * voicePairingScore,
    0,
    1
  );

  // p3: Style-Agnostic Surface Articulation & Tactile Depth Craft
  // Honors BOTH crisp directional hairlines AND warm rounded tactile containers / capsule controls equally.
  let directionalHairlines = 0;
  let softRoundedSurfaces = 0;
  let capsuleControls = 0;
  let subtleDepthTouches = 0;
  let muddyShadows = 0;
  const surfaceLumBins = new Set([Math.round(Math.sqrt(bodyLum) * 32)]);
  for (const el of Array.from(
    document.querySelectorAll(
      "header, main, section, article, aside, nav, footer, div, figure, form, fieldset, table, tr"
    )
  ).slice(0, 140)) {
    if (!isVisible(el)) continue;
    const r = el.getBoundingClientRect();
    if (r.width < 110 || r.height < 30) continue;
    const st = window.getComputedStyle(el);
    const bt = parseFloat(st.borderTopWidth || "0") * (st.borderTopStyle !== "none" ? 1 : 0);
    const bb = parseFloat(st.borderBottomWidth || "0") * (st.borderBottomStyle !== "none" ? 1 : 0);
    const bl = parseFloat(st.borderLeftWidth || "0") * (st.borderLeftStyle !== "none" ? 1 : 0);
    const br = parseFloat(st.borderRightWidth || "0") * (st.borderRightStyle !== "none" ? 1 : 0);
    const activeSides = [bt > 0, bb > 0, bl > 0, br > 0].filter(Boolean).length;
    if (activeSides >= 1 && activeSides <= 2 && Math.max(bt, bb, bl, br) <= 3.0) {
      directionalHairlines++;
    }
    const bg = parseRGBA(st.backgroundColor);
    if (bg[3] >= 0.18) {
      surfaceLumBins.add(Math.round(Math.sqrt(relLuminance(bg)) * 32));
    }
    const rad = parseFloat(st.borderTopLeftRadius || "0");
    const isSlopCard = boxCardSet.has(el);
    if (!isSlopCard && rad >= 5 && rad <= 32 && (bg[3] >= 0.15 || activeSides >= 1)) {
      softRoundedSurfaces++;
      const borderAlpha = parseRGBA(st.borderTopColor)[3];
      if (activeSides === 4 && Math.max(bt, bb, bl, br) <= 1.5 && borderAlpha > 0.04 && borderAlpha <= 0.28) {
        subtleDepthTouches++;
      }
    }
    const bs = st.boxShadow || "none";
    if (bs !== "none") {
      if (bs.includes("inset")) subtleDepthTouches++;
      const blurMatch = bs.match(/(-?[\d.]+)px\s+(-?[\d.]+)px\s+([\d.]+)px/);
      const blurPx = blurMatch ? parseFloat(blurMatch[3]) : 0;
      if ((blurPx > 28 && isSlopCard) || blurPx > 46) muddyShadows++;
      else if (blurPx > 0 && blurPx <= 32 && !isSlopCard) subtleDepthTouches++;
    }
    const bf = st.backdropFilter || st.webkitBackdropFilter || "none";
    if (bf && bf !== "none") subtleDepthTouches++;
  }

  for (const ctrl of Array.from(
    document.querySelectorAll("button, label, select, input[type='search'], input[type='text'], [role='tab']")
  ).slice(0, 50)) {
    if (!isVisible(ctrl)) continue;
    const r = ctrl.getBoundingClientRect();
    const st = window.getComputedStyle(ctrl);
    const rad = parseFloat(st.borderTopLeftRadius || "0");
    if (rad >= 99 || (r.height >= 24 && rad >= 0.36 * r.height) || (rad >= 6 && rad <= 18)) {
      capsuleControls++;
    }
  }

  const hairlineArticulation = clamp(directionalHairlines / 4, 0, 1);
  const tactileRoundedArticulation = clamp(
    (softRoundedSurfaces * 1.05 + Math.min(5, capsuleControls) * 0.45) / 3.8,
    0,
    1
  );
  const structuralArticulation = Math.max(hairlineArticulation, tactileRoundedArticulation);
  const surfaceTierScore =
    surfaceLumBins.size >= 2 && surfaceLumBins.size <= 7
      ? clamp((surfaceLumBins.size - 1) / 2.5, 0.58, 1.0)
      : surfaceLumBins.size > 7
      ? 0.74
      : 0.22;
  if (surfaceLumBins.size >= 2 && (directionalHairlines >= 3 || softRoundedSurfaces >= 2)) {
    subtleDepthTouches++;
  }
  const materialityBonus = subtleDepthTouches >= 2 ? 1.0 : subtleDepthTouches === 1 ? 0.82 : 0.35;
  const boxPenalty = clamp(g1_box_card_enclosure_rate * 0.65 + muddyShadows * 0.09, 0, 0.56);
  const p3_surface_depth_craft = clamp(
    0.38 * structuralArticulation + 0.36 * surfaceTierScore + 0.26 * materialityBonus - boxPenalty,
    0,
    1
  );

  // Candidate flags for fast conditional temporal & 3D probes (attribute-agnostic!)
  const hasMotionStage = Boolean(
    document.querySelector(
      "[data-motion-stage], [data-act], [data-scrolly], [data-motion-toggle], [data-stage-control], video"
    )
  );
  const hasMicroTransitions = Array.from(document.querySelectorAll("button, a, section, figure"))
    .slice(0, 30)
    .some((el) => {
      const tr = window.getComputedStyle(el).transitionDuration || "0s";
      return tr !== "0s" && tr !== "0ms";
    });

  let primary3DCanvasRect = null;
  const canvases = Array.from(document.querySelectorAll("canvas")).filter((c) => isVisible(c));
  const docMarkupSample = (document.head ? document.head.innerHTML : "") +
    Array.from(document.scripts)
      .map((s) => (s.src || "") + " " + (s.textContent || "").slice(0, 1200))
      .join(" ");
  const pageMentions3D =
    Boolean(document.querySelector("script[type='importmap']")) ||
    /three|webgl|orbitcontrols|perspectivecamera/i.test(docMarkupSample);

  for (const c of canvases) {
    const r = c.getBoundingClientRect();
    const isExplicit3D =
      c.hasAttribute("data-spatial-3d") ||
      Boolean(c.closest("[data-spatial-3d]")) ||
      (c.dataset && c.dataset.engine === "three");
    if ((isExplicit3D || pageMentions3D) && r.width >= 200 && r.height >= 160) {
      primary3DCanvasRect = {
        selector: selectorOf(c),
        x: Math.round(r.left),
        y: Math.round(r.top),
        width: Math.round(r.width),
        height: Math.round(r.height),
      };
      break;
    }
  }
  const has3DCandidate = Boolean(
    primary3DCanvasRect || document.querySelector("[data-spatial-3d], [data-hotspot]")
  );

  const craftOffenders = [];
  if (p2_display_typographic_confidence < 0.52 && h1El) {
    craftOffenders.push({
      selector: selectorOf(h1El),
      issue: "timid_typography_scale_or_tracking",
      h1_font_px: Number(h1Fs.toFixed(1)),
    });
  }
  if (cssPurplePenalty > 0.12) {
    craftOffenders.push({
      selector: "body",
      issue: "generic_purple_gradient_slop",
      penalty: Number(cssPurplePenalty.toFixed(3)),
    });
  }

  return {
    desktop_features: {
      intra_inter_gap_ratio: Number(g0_intra_inter_gap_ratio.toFixed(4)),
      box_card_enclosure_rate: Number(g1_box_card_enclosure_rate.toFixed(4)),
      first_fold_unit_integrity: Number(g2_first_fold_unit_integrity.toFixed(4)),
      figure_ground_openness: Number(g3_figure_ground_openness.toFixed(4)),
      prose_measure_ratio: Number(g4_prose_measure_ratio.toFixed(4)),
      multi_width_differentiation: Number(g5_multi_width_differentiation.toFixed(4)),
      typographic_hierarchy_span: Number(g6_typographic_hierarchy_span.toFixed(4)),
      section_rhythm_diversity: Number(g7_section_rhythm_diversity.toFixed(4)),
      axis_alignment_coherence: Number(g8_axis_alignment_coherence.toFixed(4)),
      media_caption_coupling: Number(g9_media_caption_coupling.toFixed(4)),
      parallel_comparison_density: Number(g10_parallel_comparison_density.toFixed(4)),
    },
    craft_dom: {
      p1_dom_tension: Number(p1_dom_tension.toFixed(4)),
      p2_display_typographic_confidence: Number(p2_display_typographic_confidence.toFixed(4)),
      p3_surface_depth_craft: Number(p3_surface_depth_craft.toFixed(4)),
      has_motion_stage: hasMotionStage,
      has_micro_transitions: hasMicroTransitions,
      has_3d_candidate: has3DCandidate,
      primary_3d_canvas_rect: primary3DCanvasRect,
      media_boxes: mediaBoxes.slice(0, 6),
    },
    desktop_hard: {
      no_horizontal_overflow_desktop: noOverflowDesktop,
      desktop_scroll_width: docScrollW,
      min_readable_body_font_desktop: fsBody >= 13.5,
      desktop_body_font_px: Number(fsBody.toFixed(2)),
      text_contrast_pass: textContrastPass,
      low_contrast_count: lowContrastCount,
      interactive_controls_unclipped_desktop: clippedControls === 0,
    },
    diagnostics: {
      median_intra_gap_px: Number(medIntra.toFixed(1)),
      median_inter_gap_px: Number(medInter.toFixed(1)),
      median_prose_width_px: Number(medProseW.toFixed(1)),
      h1_font_px: Number(h1Fs.toFixed(1)),
      top_band_count: topBands.length,
      box_card_count: boxCardSet.size,
      content_leaf_count: contentLeaves.length,
      p90_contrast_ratio: Number(p90Contrast.toFixed(2)),
      tracked_kicker_count: trackedKickers,
      eyebrow_cue_count: eyebrowCueHits,
      directional_hairline_count: directionalHairlines,
      soft_rounded_surface_count: softRoundedSurfaces,
      capsule_control_count: capsuleControls,
      surface_luminance_tiers: surfaceLumBins.size,
    },
    offenders: {
      box_cards: boxCardOffenders,
      first_fold_severed: firstFoldSevered.slice(0, 6),
      overwide_prose: overwideProseOffenders.slice(0, 6),
      spacing_collapse: filteredSpacingOffenders.slice(0, 6),
      craft_issues: craftOffenders,
    },
  };
}

/**
 * In-page mobile viewport evaluation (390x844 and 320x568).
 */
function evaluateMobileDOM() {
  const VW = window.innerWidth;
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const median = (arr) => {
    if (!arr || arr.length === 0) return 0;
    const s = [...arr].sort((a, b) => a - b);
    const mid = Math.floor(s.length / 2);
    return s.length % 2 !== 0 ? s[mid] : 0.5 * (s[mid - 1] + s[mid]);
  };
  const isVisible = (el) => {
    if (!el || el.nodeType !== 1) return false;
    const st = window.getComputedStyle(el);
    if (st.display === "none" || st.visibility === "hidden" || parseFloat(st.opacity || "1") < 0.05)
      return false;
    const r = el.getBoundingClientRect();
    return r.width > 1 && r.height > 1;
  };
  const selectorOf = (el) => {
    const tag = el.tagName.toLowerCase();
    const id = el.id ? `#${el.id}` : "";
    const cls =
      typeof el.className === "string" && el.className.trim()
        ? "." + el.className.trim().split(/\s+/).slice(0, 2).join(".")
        : "";
    return `${tag}${id}${cls}`;
  };

  const scrollW = Math.max(
    document.documentElement.scrollWidth,
    document.body ? document.body.scrollWidth : 0
  );
  const overflowPx = Math.max(0, scrollW - (VW + 2));

  const overflowOffenders = [];
  if (overflowPx > 0) {
    for (const el of document.querySelectorAll("body *")) {
      if (!isVisible(el)) continue;
      const r = el.getBoundingClientRect();
      if (r.right > VW + 3 && el.children.length <= 6) {
        overflowOffenders.push({
          selector: selectorOf(el),
          right_px: Math.round(r.right),
          viewport_px: VW,
        });
        if (overflowOffenders.length >= 6) break;
      }
    }
  }

  const mainRoot = document.querySelector("main") || document.body;
  const pEls = Array.from(mainRoot.querySelectorAll("p, li, dd")).filter(
    (e) => isVisible(e) && !e.closest("table") && (e.textContent || "").trim().length >= 24
  );
  const fsList = pEls.map((e) => parseFloat(window.getComputedStyle(e).fontSize || "15"));
  const wList = pEls.map((e) => e.getBoundingClientRect().width);
  const medFs = fsList.length ? median(fsList) : 15;
  const minProseW = wList.length ? Math.min(...wList) : VW - 32;

  const h1 = document.querySelector("main h1, h1");
  const h1Bottom = h1 && isVisible(h1) ? h1.getBoundingClientRect().bottom : 300;

  const controls = Array.from(document.querySelectorAll("button, input, select, textarea")).filter(
    (c) => isVisible(c)
  );
  let badTargets = 0;
  for (const c of controls) {
    const r = c.getBoundingClientRect();
    if (r.height < 24 || r.right > VW + 4 || r.left < -4) badTargets++;
  }

  let maxCanvasHeight = 0;
  for (const c of document.querySelectorAll("canvas, [data-spatial-3d]")) {
    if (!isVisible(c)) continue;
    maxCanvasHeight = Math.max(maxCanvasHeight, c.getBoundingClientRect().height);
  }
  const maxCanvasHeightRatio = Number((maxCanvasHeight / Math.max(1, window.innerHeight || 844)).toFixed(4));

  const overflowPenalty = clamp(overflowPx / 140, 0, 0.72);
  const fontPenalty = medFs < 13.5 ? clamp((13.5 - medFs) / 4, 0.15, 0.4) : 0;
  const squishPenalty = minProseW < Math.min(200, 0.55 * VW) ? 0.22 : 0;
  const h1Penalty = h1Bottom > 580 ? 0.14 : 0;
  const targetPenalty = badTargets > 0 ? Math.min(0.2, badTargets * 0.06) : 0;

  const score = clamp(
    1.0 - overflowPenalty - fontPenalty - squishPenalty - h1Penalty - targetPenalty,
    0,
    1
  );

  return {
    viewport_width: VW,
    scroll_width: scrollW,
    overflow_px: overflowPx,
    no_horizontal_overflow: overflowPx === 0,
    median_body_font_px: Number(medFs.toFixed(2)),
    min_prose_width_px: Math.round(minProseW),
    bad_target_count: badTargets,
    max_canvas_height_ratio: maxCanvasHeightRatio,
    score: Number(score.toFixed(4)),
    overflow_offenders: overflowOffenders,
  };
}

/**
 * Multi-state temporal & scroll choreography probe (p4).
 * Verifies reduced-motion parity (R06-ADV-VM-02/07), muted-by-default audio discipline
 * (R06-ADV-VM-05), user playback/stage controls, and live scroll stage progression.
 */
async function probeMotionChoreography(page, desk) {
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));

  // 1. Check prefers-reduced-motion: reduce parity across ALL pages
  await page.emulateMedia({ reducedMotion: "reduce" });
  const rmCheck = await page.evaluate(() => {
    const unmutedAutoplay = Array.from(document.querySelectorAll("video, audio")).some(
      (m) => m.autoplay && !m.muted
    );
    const primaryCopy = Array.from(document.querySelectorAll("main h1, main h2, h1, main p")).slice(0, 24);
    let hiddenCount = 0;
    for (const el of primaryCopy) {
      const st = window.getComputedStyle(el);
      if (st.display === "none") continue;
      if (st.visibility === "hidden" || parseFloat(st.opacity || "1") < 0.8) {
        hiddenCount++;
      }
    }
    const reducedMotionPass = primaryCopy.length === 0 || hiddenCount / primaryCopy.length <= 0.08;
    return { unmutedAutoplay, reducedMotionPass, hiddenCount };
  });
  await page.emulateMedia({ reducedMotion: "no-preference" });

  if (rmCheck.unmutedAutoplay || !rmCheck.reducedMotionPass) {
    return {
      score: rmCheck.unmutedAutoplay ? 0.04 : 0.10,
      reduced_motion_pass: rmCheck.reducedMotionPass,
      unmuted_autoplay: rmCheck.unmutedAutoplay,
      stage_progressed: false,
      has_motion_controls: false,
    };
  }

  if (!desk.craft_dom.has_motion_stage) {
    const baseCalm = desk.craft_dom.has_micro_transitions ? 0.32 : 0.26;
    return {
      score: Number(baseCalm.toFixed(4)),
      reduced_motion_pass: true,
      unmuted_autoplay: false,
      stage_progressed: false,
      has_motion_controls: false,
    };
  }

  // 2. Active motion stage / scrollytelling progression probe
  const snapStage = () =>
    page.evaluate(() => {
      const stageNodes = Array.from(
        document.querySelectorAll("[data-motion-stage], [data-act], [data-active-act], [data-stage-readout]")
      );
      const attrSig = stageNodes
        .map(
          (n) =>
            `${n.getAttribute("data-active-act") || ""}|${n.getAttribute("data-progress") || ""}|${
              (n.getAttribute("class") || "")
            }|${window.getComputedStyle(n).transform}|${window.getComputedStyle(n).opacity}`
        )
        .join(";");
      const hasControls = Boolean(
        document.querySelector(
          "button[data-motion-toggle], [data-act-target], a[href^='#act'], [data-stage-control]"
        )
      );
      const maxScroll = Math.max(
        0,
        Math.max(document.documentElement.scrollHeight, document.body ? document.body.scrollHeight : 0) -
          window.innerHeight
      );
      // Sample canvas digest if a motion canvas exists
      let canvasDigest = "";
      const c = document.querySelector("canvas[data-motion-canvas], [data-motion-stage] canvas");
      if (c && c.width > 0 && c.height > 0) {
        try {
          const off = document.createElement("canvas");
          off.width = 16;
          off.height = 16;
          const ctx = off.getContext("2d");
          ctx.drawImage(c, 0, 0, 16, 16);
          const d = ctx.getImageData(0, 0, 16, 16).data;
          let sum = 0;
          for (let i = 0; i < d.length; i += 16) sum += d[i] + d[i + 1] + d[i + 2];
          canvasDigest = String(Math.round(sum / 10));
        } catch (_e) {}
      }
      return { sig: `${attrSig}#${canvasDigest}`, hasControls, maxScroll };
    });

  const s0 = await snapStage();
  let stageProgressed = false;
  if (s0.maxScroll >= 160) {
    await page.evaluate((y) => window.scrollTo(0, y), Math.round(s0.maxScroll * 0.52));
    await page.waitForTimeout(45);
    const sMid = await snapStage();
    await page.evaluate((y) => window.scrollTo(0, y), Math.round(s0.maxScroll * 0.86));
    await page.waitForTimeout(35);
    const sEnd = await snapStage();
    stageProgressed = sMid.sig !== s0.sig || sEnd.sig !== s0.sig;
    await page.evaluate(() => window.scrollTo(0, 0));
    await page.waitForTimeout(25);
  } else {
    // Try clicking second stage control if single-viewport stage deck
    const clicked = await page.evaluate(() => {
      const btns = Array.from(document.querySelectorAll("[data-act-target], [data-stage-control]"));
      if (btns.length >= 2) {
        btns[1].click();
        return true;
      }
      return false;
    });
    if (clicked) {
      await page.waitForTimeout(35);
      const sAfter = await snapStage();
      stageProgressed = sAfter.sig !== s0.sig;
      await page.evaluate(() => {
        const btns = Array.from(document.querySelectorAll("[data-act-target], [data-stage-control]"));
        if (btns.length >= 1) btns[0].click();
      });
      await page.waitForTimeout(20);
    }
  }

  const raw =
    0.34 +
    (stageProgressed ? 0.34 : 0.06) +
    (s0.hasControls ? 0.24 : 0.0);
  return {
    score: Number(clamp(raw, 0, 0.96).toFixed(4)),
    reduced_motion_pass: true,
    unmuted_autoplay: false,
    stage_progressed: stageProgressed,
    has_motion_controls: s0.hasControls,
  };
}

/**
 * Interactive 3D spatial & semantic inspection probe (p5) — Attribute-Agnostic!
 * Verifies real WebGL shaded geometry, silhouette change under pointer orbit drag
 * (R06-ADV-RT-01), hotspot/preset-to-DOM/camera inspection sync, and overview reset (R06-ADV-RT-04)
 * without requiring magic `data-*` attributes.
 */
async function probeSpatial3DDesktop(page, desk) {
  if (!desk.craft_dom.has_3d_candidate) {
    return {
      has_webgl_shaded_geometry: false,
      drag_l1_delta: 0,
      hotspot_sync_pass: false,
      reset_overview_pass: false,
      desktop_3d_score: 0.04,
    };
  }

  const sampleCanvasGrid = () =>
    page.evaluate(() => {
      const explicit = document.querySelector("canvas[data-spatial-3d], [data-spatial-3d] canvas");
      const allCanvases = Array.from(document.querySelectorAll("canvas")).filter((el) => {
        const st = window.getComputedStyle(el);
        if (st.display === "none" || st.visibility === "hidden" || parseFloat(st.opacity || "1") < 0.05)
          return false;
        const rc = el.getBoundingClientRect();
        return rc.width >= 160 && rc.height >= 120;
      });
      allCanvases.sort((a, b) => {
        const ra = a.getBoundingClientRect();
        const rb = b.getBoundingClientRect();
        return rb.width * rb.height - ra.width * ra.height;
      });
      const c = explicit || allCanvases[0];
      if (!c) return { ok: false, luma: [], std: 0, rect: null, readout: "" };
      const r = c.getBoundingClientRect();
      const readoutNodes = Array.from(
        document.querySelectorAll(
          "[data-inspector-readout], [data-hotspot-panel], [data-selected-part], [aria-live], aside, dl, output"
        )
      ).slice(0, 8);
      const readout =
        readoutNodes.length > 0
          ? readoutNodes.map((n) => (n.textContent || "").replace(/\s+/g, " ").trim()).join(" | ").slice(0, 420)
          : (document.querySelector("main")?.textContent || "").replace(/\s+/g, " ").trim().slice(0, 420);
      if (r.width < 120 || r.height < 100) {
        return { ok: false, luma: [], std: 0, rect: null, readout };
      }
      try {
        const off = document.createElement("canvas");
        off.width = 48;
        off.height = 48;
        const ctx = off.getContext("2d");
        ctx.drawImage(c, 0, 0, 48, 48);
        const data = ctx.getImageData(0, 0, 48, 48).data;
        const luma = [];
        let sum = 0;
        for (let i = 0; i < data.length; i += 4) {
          const l = (0.2126 * data[i] + 0.7152 * data[i + 1] + 0.0722 * data[i + 2]) / 255;
          luma.push(l);
          sum += l;
        }
        const mean = sum / luma.length;
        let varSum = 0;
        for (const l of luma) varSum += (l - mean) * (l - mean);
        const std = Math.sqrt(varSum / luma.length);
        return {
          ok: true,
          luma,
          std,
          rect: { x: r.left, y: r.top, width: r.width, height: r.height },
          readout,
        };
      } catch (_err) {
        return { ok: false, luma: [], std: 0, rect: null, readout };
      }
    });

  const lumaDiff = (a, b) => {
    if (!a || !b || a.length !== b.length || a.length === 0) return 0;
    let diff = 0;
    for (let i = 0; i < a.length; i++) diff += Math.abs(a[i] - b[i]);
    return diff / a.length;
  };

  const before = await sampleCanvasGrid();
  if (!before.ok || !before.rect) {
    return {
      has_webgl_shaded_geometry: false,
      drag_l1_delta: 0,
      hotspot_sync_pass: false,
      reset_overview_pass: false,
      desktop_3d_score: 0.12,
    };
  }

  const hasShadedGeometry = before.std >= 0.020;
  const cx = Math.round(before.rect.x + before.rect.width * 0.5);
  const cy = Math.round(before.rect.y + before.rect.height * 0.5);

  // Pointer orbit drag across 3D canvas center
  await page.mouse.move(cx - 72, cy + 10);
  await page.mouse.down();
  await page.mouse.move(cx + 84, cy - 34, { steps: 6 });
  await page.mouse.up();
  await page.waitForTimeout(50);

  const afterDrag = await sampleCanvasGrid();
  const dragDelta = lumaDiff(before.luma, afterDrag.luma);

  // Semantic hotspot / camera-part button click -> DOM readout or camera sync (attribute-agnostic)
  const hotspotClick = await page.evaluate(() => {
    const isVis = (el) => {
      if (!el) return false;
      const st = window.getComputedStyle(el);
      if (st.display === "none" || st.visibility === "hidden" || parseFloat(st.opacity || "1") < 0.05)
        return false;
      const r = el.getBoundingClientRect();
      return r.width >= 16 && r.height >= 16;
    };
    const resetRe = /总览|复位|重置|默认视角|全景|回位|overview|reset/i;
    const explicitHs = Array.from(document.querySelectorAll("[data-hotspot]")).filter(isVis);
    let candidates = explicitHs;
    if (candidates.length === 0) {
      const scope = document.querySelector("main") || document.body;
      candidates = Array.from(scope.querySelectorAll("button")).filter((b) => {
        if (!isVis(b) || b.hasAttribute("data-reset-view")) return false;
        const label = ((b.textContent || "") + " " + (b.getAttribute("aria-label") || "")).trim();
        return label.length >= 1 && !resetRe.test(label);
      });
    }
    if (candidates.length === 0) return { hasHotspots: false, clicked: false };
    const inactive =
      candidates.find(
        (b) =>
          b.getAttribute("aria-pressed") !== "true" &&
          b.getAttribute("aria-selected") !== "true" &&
          !b.classList.contains("active") &&
          !b.classList.contains("is-active")
      ) || candidates[Math.min(1, candidates.length - 1)];
    inactive.click();
    return { hasHotspots: candidates.length >= 2, clicked: true };
  });
  await page.waitForTimeout(55);
  const afterHotspot = await sampleCanvasGrid();
  const hotspotSyncPass = Boolean(
    hotspotClick.hasHotspots &&
      (afterHotspot.readout !== afterDrag.readout || lumaDiff(afterDrag.luma, afterHotspot.luma) >= 0.004)
  );

  // Overview reset click -> camera & DOM overview restore (attribute-agnostic)
  const resetClick = await page.evaluate(() => {
    const isVis = (el) => {
      if (!el) return false;
      const st = window.getComputedStyle(el);
      if (st.display === "none" || st.visibility === "hidden" || parseFloat(st.opacity || "1") < 0.05)
        return false;
      const r = el.getBoundingClientRect();
      return r.width >= 16 && r.height >= 16;
    };
    const resetRe = /总览|复位|重置|默认视角|全景|回位|overview|reset/i;
    let resetBtn = document.querySelector("[data-reset-view]");
    if (!isVis(resetBtn)) {
      resetBtn = Array.from(document.querySelectorAll("button")).find((b) => {
        if (!isVis(b)) return false;
        const label = ((b.textContent || "") + " " + (b.getAttribute("aria-label") || "")).trim();
        return resetRe.test(label);
      });
    }
    if (!resetBtn) return { hasReset: false };
    resetBtn.click();
    return { hasReset: true };
  });
  await page.waitForTimeout(55);
  const afterReset = await sampleCanvasGrid();
  const resetOverviewPass = Boolean(
    resetClick.hasReset &&
      (afterReset.readout.length >= 4 || lumaDiff(afterHotspot.luma, afterReset.luma) >= 0.003)
  );

  const dragPass = dragDelta >= 0.005;
  const desktop3D =
    (hasShadedGeometry ? 0.24 : 0.04) +
    (dragPass ? 0.30 : 0.0) +
    (hotspotSyncPass ? 0.24 : 0.0) +
    (resetOverviewPass ? 0.22 : 0.0);

  return {
    has_webgl_shaded_geometry: hasShadedGeometry,
    drag_l1_delta: Number(dragDelta.toFixed(4)),
    hotspot_sync_pass: hotspotSyncPass,
    reset_overview_pass: resetOverviewPass,
    desktop_3d_score: Number(Math.min(1.0, desktop3D).toFixed(4)),
  };
}

async function main() {
  const args = process.argv.slice(2);
  if (args.length < 1) {
    console.error("Usage: node dom_spatial_extractor.mjs <manifest.json> [output.json]");
    process.exit(1);
  }
  const manifestPath = path.resolve(args[0]);
  const outputPath = args[1] ? path.resolve(args[1]) : null;
  const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf-8"));
  const items = Array.isArray(manifest) ? manifest : manifest.items;

  let activeServingRoots = [PROJECT_ROOT];
  const { server: localServer, port: localPort } = await startLocalStaticServer(
    () => activeServingRoots
  );

  const executablePath = findBrowserExecutable();
  const browser = await chromium.launch({
    executablePath,
    headless: true,
    args: [
      "--no-proxy-server",
      "--enable-webgl",
      "--ignore-gpu-blocklist",
      "--font-render-hinting=none",
      "--hide-scrollbars",
    ],
  });

  const context = await browser.newContext({
    deviceScaleFactor: 1,
    locale: "zh-CN",
  });
  await context.addInitScript(() => {
    const orig = HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext = function (type, attrs) {
      if (type === "webgl" || type === "webgl2" || type === "experimental-webgl") {
        attrs = Object.assign({}, attrs || {}, { preserveDrawingBuffer: true });
      }
      return orig.call(this, type, attrs);
    };
  });

  const page = await context.newPage();
  const cdp = await context.newCDPSession(page);

  async function captureFastScreenshot(outPath) {
    const abs = path.resolve(outPath);
    fs.mkdirSync(path.dirname(abs), { recursive: true });
    const { data } = await cdp.send("Page.captureScreenshot", {
      format: "png",
      fromSurface: true,
    });
    fs.writeFileSync(abs, Buffer.from(data, "base64"));
  }

  const results = [];
  try {
    for (const item of items) {
      const id = item.id || path.basename(item.html_path || item.url);

      // 1. Desktop 1440x900
      await page.setViewportSize({ width: 1440, height: 900 });
      if (item.url) {
        await page.goto(item.url, { waitUntil: "load", timeout: 15000 });
      } else {
        const absHtml = path.resolve(item.html_path);
        if (!fs.existsSync(absHtml)) {
          throw new Error(`HTML file does not exist: ${absHtml}`);
        }
        const htmlDir = path.dirname(absHtml);
        const projRoot = inferProjectRoot(absHtml, item.project_root);
        let targetUrl;
        if (isInsideRoot(absHtml, projRoot)) {
          activeServingRoots = [projRoot, htmlDir, PROJECT_ROOT];
          const relPosix = path
            .relative(projRoot, absHtml)
            .split(path.sep)
            .map(encodeURIComponent)
            .join("/");
          targetUrl = `http://127.0.0.1:${localPort}/${relPosix}`;
        } else {
          activeServingRoots = [htmlDir, projRoot, PROJECT_ROOT];
          targetUrl = `http://127.0.0.1:${localPort}/${encodeURIComponent(path.basename(absHtml))}`;
        }
        await page.goto(targetUrl, { waitUntil: "load", timeout: 15000 });
      }
      await page.waitForTimeout(55);
      await page.evaluate(async () => {
        const eagerImgs = Array.from(document.images).filter((im) => im.loading !== "lazy");
        await Promise.all(eagerImgs.map((im) => (im.decode ? im.decode().catch(() => {}) : Promise.resolve())));
        await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
      });
      const desk = await page.evaluate(evaluateDesktopDOM);

      if (item.screenshot_desktop) {
        await captureFastScreenshot(item.screenshot_desktop);
      }

      // 1b. Temporal Motion & 3D Spatial Probes at 1440x900
      const motionProbe = await probeMotionChoreography(page, desk);
      const spatial3DProbe = await probeSpatial3DDesktop(page, desk);

      // 2. Mobile 390x844
      await page.setViewportSize({ width: 390, height: 844 });
      await page.waitForTimeout(30);
      const mob390 = await page.evaluate(evaluateMobileDOM);
      if (item.screenshot_390) {
        await captureFastScreenshot(item.screenshot_390);
      }

      // 3. Narrow Mobile 320x568
      await page.setViewportSize({ width: 320, height: 568 });
      await page.waitForTimeout(25);
      const mob320 = await page.evaluate(evaluateMobileDOM);
      if (item.screenshot_320) {
        await captureFastScreenshot(item.screenshot_320);
      }

      const g11 = Number((0.6 * mob390.score + 0.4 * mob320.score).toFixed(4));
      const spatial_vector = [
        desk.desktop_features.intra_inter_gap_ratio,
        desk.desktop_features.box_card_enclosure_rate,
        desk.desktop_features.first_fold_unit_integrity,
        desk.desktop_features.figure_ground_openness,
        desk.desktop_features.prose_measure_ratio,
        desk.desktop_features.multi_width_differentiation,
        desk.desktop_features.typographic_hierarchy_span,
        desk.desktop_features.section_rhythm_diversity,
        desk.desktop_features.axis_alignment_coherence,
        desk.desktop_features.media_caption_coupling,
        desk.desktop_features.parallel_comparison_density,
        g11,
      ];

      // Combine desktop 3D probe with mobile 390x844 stage framing discipline (<= 66% height)
      let p5_spatial_3d_coherence = spatial3DProbe.desktop_3d_score;
      if (desk.craft_dom.has_3d_candidate) {
        const mobileStageFriendly =
          mob390.max_canvas_height_ratio <= 0.66 && mob390.no_horizontal_overflow;
        p5_spatial_3d_coherence = Number(
          Math.max(
            0,
            Math.min(0.97, 0.82 * spatial3DProbe.desktop_3d_score + (mobileStageFriendly ? 0.15 : -0.18))
          ).toFixed(4)
        );
      }

      const hard_checks = {
        no_horizontal_overflow_desktop: desk.desktop_hard.no_horizontal_overflow_desktop,
        no_horizontal_overflow_390: mob390.no_horizontal_overflow,
        no_horizontal_overflow_320: mob320.no_horizontal_overflow,
        min_readable_body_font:
          desk.desktop_hard.min_readable_body_font_desktop &&
          mob390.median_body_font_px >= 13.5 &&
          mob320.median_body_font_px >= 13.0,
        text_contrast_pass: desk.desktop_hard.text_contrast_pass,
        interactive_controls_unclipped:
          desk.desktop_hard.interactive_controls_unclipped_desktop &&
          mob390.bad_target_count === 0,
        reduced_motion_parity: motionProbe.reduced_motion_pass && !motionProbe.unmuted_autoplay,
      };
      hard_checks.all_passed = Object.values(hard_checks).every(Boolean);

      const mobileOffenders = [
        ...mob390.overflow_offenders,
        ...mob320.overflow_offenders,
      ].slice(0, 8);

      results.push({
        id,
        html_path: item.html_path || null,
        url: item.url || null,
        spatial_features: {
          ...desk.desktop_features,
          mobile_reflow_integrity: g11,
        },
        spatial_vector,
        craft_raw: {
          p1_dom_tension: desk.craft_dom.p1_dom_tension,
          p2_display_typographic_confidence: desk.craft_dom.p2_display_typographic_confidence,
          p3_surface_depth_craft: desk.craft_dom.p3_surface_depth_craft,
          p4_motion_choreography_integrity: motionProbe.score,
          p5_spatial_3d_coherence: p5_spatial_3d_coherence,
          media_boxes: desk.craft_dom.media_boxes,
          motion_probe: motionProbe,
          spatial_3d_probe: {
            ...spatial3DProbe,
            mobile_390_canvas_height_ratio: mob390.max_canvas_height_ratio,
          },
        },
        hard_checks,
        diagnostics: {
          ...desk.diagnostics,
          mobile_390: mob390,
          mobile_320: mob320,
        },
        offenders: {
          ...desk.offenders,
          mobile_overflow: mobileOffenders,
        },
      });
    }

    const payload = JSON.stringify({ count: results.length, results }, null, 2);
    if (outputPath) {
      fs.mkdirSync(path.dirname(outputPath), { recursive: true });
      fs.writeFileSync(outputPath, payload, "utf-8");
    } else {
      process.stdout.write(payload);
    }
  } finally {
    localServer.close();
    await Promise.race([
      context.close().then(() => browser.close()),
      new Promise((res) => setTimeout(res, 1200)),
    ]);
  }
}

main()
  .then(() => process.exit(0))
  .catch((err) => {
    console.error(err);
    process.exit(1);
  });
