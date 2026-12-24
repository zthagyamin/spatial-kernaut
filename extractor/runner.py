"""
Python interface to the Playwright/Chrome DOM + WebGL + Multi-State Extractor (`v2`)
plus rendered-pixel media surface richness (`p0`), pixel purple-slop check (`p1`),
and low-level screenshot visual baseline extraction.
"""

from __future__ import annotations

import json
import math
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image

from extractor.schema import (
    CRAFT_MOTION_FEATURE_NAMES,
    PERCEPTUAL_FEATURE_NAMES,
    SPATIAL_FEATURE_NAMES,
)

EXTRACTOR_MJS = Path(__file__).resolve().parent / "dom_spatial_extractor.mjs"
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def compute_media_and_chromatic_pixel_metrics(
    image_path: Path,
    media_boxes: List[Dict[str, Any]],
) -> Tuple[float, float]:
    """
    Inspect actual rendered 1440x900 viewport pixels (covering <img>, <picture>,
    WebGL <canvas>, <video>, and <svg> identically) to compute:
      1. p0_media_surface_richness in [0, 1]:
         - 32-bin normalized luminance Shannon entropy (continuous tonal gradation)
         - 12x12 patch micro-texture activity fraction (separates real photography,
           lit 3D meshes, and dense multi-harmonic waveforms from flat 2-color SVGs
           AND from smooth CSS 2-stop linear gradients!)
         - p95 - p5 tonal dynamic span
      2. purple_slop_penalty in [0, 0.55]:
         - Wide-area high-saturation purple/violet/indigo gradient share on viewport.
    """
    img = Image.open(image_path).convert("RGB")
    w_img, h_img = img.size
    arr = np.asarray(img, dtype=np.float64) / 255.0  # (H, W, 3)

    # 1. Wide-area purple/violet gradient slop share across viewport
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    diff = mx - mn
    sat = np.where(mx > 1e-5, diff / np.maximum(mx, 1e-5), 0.0)
    # Hue calculation where diff > 0.04
    hue = np.zeros_like(mx)
    mask_d = diff > 0.04
    mask_r = mask_d & (mx == r)
    mask_g = mask_d & (mx == g) & (~mask_r)
    mask_b = mask_d & (~mask_r) & (~mask_g)
    hue[mask_r] = ((g[mask_r] - b[mask_r]) / diff[mask_r]) % 6.0 * 60.0
    hue[mask_g] = ((b[mask_g] - r[mask_g]) / diff[mask_g] + 2.0) * 60.0
    hue[mask_b] = ((r[mask_b] - g[mask_b]) / diff[mask_b] + 4.0) * 60.0

    purple_mask = (hue >= 248.0) & (hue <= 306.0) & (sat >= 0.36) & (mx >= 0.28)
    purple_share = float(np.mean(purple_mask))
    purple_penalty = float(np.clip((purple_share - 0.08) / 0.24, 0.0, 0.55))

    # 2. Primary media surface richness (p0)
    if not media_boxes:
        return 0.12, purple_penalty

    lum_full = 0.2126 * r + 0.7152 * g + 0.0722 * b
    weighted_scores: List[float] = []
    weights: List[float] = []
    total_media_area = 0.0

    for box in media_boxes[:4]:
        x0 = int(np.clip(box.get("x", 0), 0, w_img - 1))
        y0 = int(np.clip(box.get("y", 0), 0, h_img - 1))
        x1 = int(np.clip(x0 + box.get("width", 0), x0 + 1, w_img))
        y1 = int(np.clip(y0 + box.get("height", 0), y0 + 1, h_img))
        if (x1 - x0) < 40 or (y1 - y0) < 32:
            continue

        patch = lum_full[y0:y1, x0:x1]
        area = float((x1 - x0) * (y1 - y0))
        total_media_area += area

        # (a) 32-bin normalized Shannon entropy
        hist, _ = np.histogram(patch, bins=32, range=(0.0, 1.0))
        probs = hist.astype(np.float64) / max(1.0, float(patch.size))
        nz = probs[probs > 1e-9]
        entropy_norm = float(-np.sum(nz * np.log(nz)) / math.log(32.0))

        # (b) Local 12x12 block micro-detail activity (rejects both flat fills & smooth CSS linear gradients)
        ph, pw = patch.shape
        bh, bw = ph // 12, pw // 12
        if bh >= 2 and bw >= 2:
            cropped = patch[: bh * 12, : bw * 12].reshape(bh, 12, bw, 12)
            # High-pass local residual relative to smooth bilinear trend inside each 12x12 tile
            gx = np.diff(cropped, axis=3)
            gy = np.diff(cropped, axis=1)
            # Smooth linear gradients have nearly constant gx/gy (2nd difference ~ 0)
            lap_x = np.std(gx, axis=(1, 3))
            lap_y = np.std(gy, axis=(1, 3))
            micro_energy = np.hypot(lap_x, lap_y)
            active_tile_frac = float(np.mean(micro_energy > 0.011))
        else:
            active_tile_frac = float(np.std(patch) > 0.04)

        # (c) Tonal dynamic span (p95 - p5)
        p5, p95 = np.percentile(patch, [5.0, 95.0])
        tonal_span = float(np.clip((p95 - p5) / 0.62, 0.0, 1.0))

        # If a box has virtually zero local micro-detail (e.g. pure smooth CSS gradient), cap entropy contribution
        effective_entropy = entropy_norm * (0.35 + 0.65 * min(1.0, active_tile_frac / 0.18))
        box_richness = (
            0.42 * effective_entropy
            + 0.36 * float(np.clip(active_tile_frac / 0.68, 0.0, 1.0))
            + 0.22 * tonal_span
        )
        weighted_scores.append(box_richness)
        weights.append(area)

    if not weighted_scores:
        return 0.12, purple_penalty

    raw_richness = float(np.average(weighted_scores, weights=weights))
    # Scale gently by media presence (full credit once media occupies >= 5.5% of 1440x900 viewport)
    presence = float(np.clip(total_media_area / (1440.0 * 900.0 * 0.055), 0.28, 1.0))
    p0 = float(np.clip(raw_richness * presence, 0.0, 0.98))
    return round(p0, 4), round(purple_penalty, 4)


def compute_screenshot_visual_features(image_path: Path) -> np.ndarray:
    """
    Extract a 32-D normalized low-level visual feature vector from a 1440x900 screenshot
    to serve as a fair pixel/color/edge kernel baseline:
      - 8-bin R, 8-bin G, 8-bin B histograms (24 dims)
      - 2x2 spatial grid of mean luminance (4 dims) and gradient/edge density (4 dims)
    """
    img = Image.open(image_path).convert("RGB").resize((360, 225), Image.Resampling.BILINEAR)
    arr = np.asarray(img, dtype=np.float64) / 255.0

    feats: List[float] = []
    for ch in range(3):
        hist, _ = np.histogram(arr[:, :, ch], bins=8, range=(0.0, 1.0))
        feats.extend((hist / max(1, arr.shape[0] * arr.shape[1])).tolist())

    lum = 0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]
    gx = np.abs(np.diff(lum, axis=1, prepend=lum[:, :1]))
    gy = np.abs(np.diff(lum, axis=0, prepend=lum[:1, :]))
    edge = np.clip(np.hypot(gx, gy) * 3.0, 0.0, 1.0)

    h_mid, w_mid = lum.shape[0] // 2, lum.shape[1] // 2
    quads = [
        (slice(0, h_mid), slice(0, w_mid)),
        (slice(0, h_mid), slice(w_mid, None)),
        (slice(h_mid, None), slice(0, w_mid)),
        (slice(h_mid, None), slice(w_mid, None)),
    ]
    for ys, xs in quads:
        feats.append(float(np.mean(lum[ys, xs])))
    for ys, xs in quads:
        feats.append(float(np.mean(edge[ys, xs])))

    return np.asarray(feats, dtype=np.float64)


def extract_pages(
    items: List[Dict[str, Any]],
    compute_visual_baseline: bool = False,
    screenshot_cache_dir: Optional[Path] = None,
) -> List[Dict[str, Any]]:
    """
    Batch-extract:
      - spatial_vector g(P) in [0, 1]^12
      - craft_vector p(P) in [0, 1]^6
      - perceptual_vector [g(P), p(P)] in [0, 1]^18
      - hard usability + reduced-motion checks
      - optional screenshot low-level baseline features
    across all items in one hardware-accelerated Headless Chrome session.
    """
    prepared_items: List[Dict[str, Any]] = []
    temp_shot_dir_obj = None
    if screenshot_cache_dir is None:
        temp_shot_dir_obj = tempfile.TemporaryDirectory()
        shot_dir = Path(temp_shot_dir_obj.name)
    else:
        shot_dir = screenshot_cache_dir

    for idx, it in enumerate(items):
        entry = dict(it)
        if entry.get("html_path"):
            hp = Path(entry["html_path"])
            if not hp.is_absolute():
                entry["html_path"] = str((PROJECT_ROOT / hp).resolve())
        if not entry.get("screenshot_desktop"):
            shot_dir.mkdir(parents=True, exist_ok=True)
            safe_id = str(entry.get("id", f"page_{idx}")).replace("/", "_").replace("\\", "_")
            entry["screenshot_desktop"] = str((shot_dir / f"{safe_id}_1440.png").resolve())
        prepared_items.append(entry)

    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        manifest_path = td_path / "manifest.json"
        out_path = td_path / "extracted.json"
        manifest_path.write_text(
            json.dumps({"items": prepared_items}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        proc = subprocess.run(
            ["node", str(EXTRACTOR_MJS), str(manifest_path), str(out_path)],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        if proc.returncode != 0:
            if temp_shot_dir_obj is not None:
                temp_shot_dir_obj.cleanup()
            raise RuntimeError(
                f"DOM extractor failed (code {proc.returncode}):\nSTDOUT: {proc.stdout}\nSTDERR: {proc.stderr}"
            )
        payload = json.loads(out_path.read_text(encoding="utf-8"))

    results: List[Dict[str, Any]] = payload["results"]
    for item_cfg, res in zip(prepared_items, results):
        spatial_vec = res["spatial_vector"]
        assert len(spatial_vec) == len(SPATIAL_FEATURE_NAMES), "Spatial vector dimension mismatch"

        shot_path = Path(item_cfg["screenshot_desktop"])
        craft_raw = res.get("craft_raw", {})
        media_boxes = craft_raw.get("media_boxes", [])
        p0_media, purple_pen = compute_media_and_chromatic_pixel_metrics(shot_path, media_boxes)

        p1_tension = round(
            float(np.clip(float(craft_raw.get("p1_dom_tension", 0.5)) - purple_pen, 0.0, 1.0)),
            4,
        )
        p2_typo = round(float(craft_raw.get("p2_display_typographic_confidence", 0.5)), 4)
        p3_depth = round(float(craft_raw.get("p3_surface_depth_craft", 0.5)), 4)
        p4_motion = round(float(craft_raw.get("p4_motion_choreography_integrity", 0.26)), 4)
        p5_3d = round(float(craft_raw.get("p5_spatial_3d_coherence", 0.04)), 4)

        craft_features = {
            "media_surface_richness": p0_media,
            "tonal_chromatic_tension": p1_tension,
            "display_typographic_confidence": p2_typo,
            "surface_depth_craft": p3_depth,
            "motion_choreography_integrity": p4_motion,
            "spatial_3d_coherence": p5_3d,
        }
        craft_vec = [craft_features[k] for k in CRAFT_MOTION_FEATURE_NAMES]
        assert len(craft_vec) == len(CRAFT_MOTION_FEATURE_NAMES)

        perceptual_features = {**res["spatial_features"], **craft_features}
        perceptual_vec = spatial_vec + craft_vec
        assert len(perceptual_vec) == len(PERCEPTUAL_FEATURE_NAMES)

        res["craft_features"] = craft_features
        res["craft_vector"] = craft_vec
        res["perceptual_features"] = perceptual_features
        res["perceptual_vector"] = perceptual_vec
        res["diagnostics"]["pixel_purple_slop_penalty"] = purple_pen

        if compute_visual_baseline:
            res["visual_baseline_vector"] = compute_screenshot_visual_features(shot_path).tolist()

    if temp_shot_dir_obj is not None:
        temp_shot_dir_obj.cleanup()

    return results
