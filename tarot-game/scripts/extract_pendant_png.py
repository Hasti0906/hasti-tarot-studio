"""Extract a cinema-grade transparent PNG of Hasti's black Yin pendant necklace from
the #00FF00 chroma-key render with clean green despill, soft anti-aliased alpha,
and a quick preview mockup resting on the mystical candlelit Persian table.
"""

import pathlib
import cv2
import numpy as np

SRC = pathlib.Path(r"C:\Users\msp\.gemini\antigravity\brain\711cd557-46ff-463f-879c-fad2a9e0d13c\yin_pendant_necklace_chromakey_v2_1797712474206.jpg")
TABLE_IMG = pathlib.Path(r"d:\My Projects\ai-drama-studio\tarot-studio\tarot-game\assets\table\tarot_table_mystical_v2.jpg")
OUT_PNG = pathlib.Path(r"d:\My Projects\ai-drama-studio\tarot-studio\tarot-game\assets\table\personal_yin_pendant_v1.png")
POM_PNG = pathlib.Path(r"d:\My Projects\ai-drama-studio\tarot-studio\tarot-game\assets\table\pomegranate_overlay.png")
ART_PREVIEW = pathlib.Path(r"C:\Users\msp\.gemini\antigravity\brain\711cd557-46ff-463f-879c-fad2a9e0d13c\personal_yin_pendant_preview.jpg")


def extract_pomegranate_overlay(table_bgr):
    """Extract exact full-frame-aligned transparent PNG of the bottom-left ruby pomegranate
    so the silver necklace chain can rest naturally UNDERNEATH it!"""
    H, W = table_bgr.shape[:2]
    x0, x1 = int(W * 0.06), int(W * 0.22)
    y0, y1 = int(H * 0.68), int(H * 0.93)
    roi = table_bgr[y0:y1, x0:x1]
    b, g, r = roi[:, :, 0].astype(np.int32), roi[:, :, 1].astype(np.int32), roi[:, :, 2].astype(np.int32)

    pom = ((r - b > 14) & (r > 32)).astype(np.uint8) * 255
    pom = cv2.morphologyEx(pom, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    pom = cv2.morphologyEx(pom, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    num_l, lbls, stats, _ = cv2.connectedComponentsWithStats(pom)
    best = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    mask_roi = (lbls == best).astype(np.uint8) * 255
    cnts, _ = cv2.findContours(mask_roi, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(mask_roi, cnts, -1, 255, -1)

    # Full-frame alpha mask (1344x756) with soft 1.1px edge feather for invisible seam
    full_alpha = np.zeros((H, W), dtype=np.float32)
    full_alpha[y0:y1, x0:x1] = mask_roi.astype(np.float32) / 255.0
    full_alpha = cv2.GaussianBlur(full_alpha, (5, 5), 1.1)

    pom_bgra = np.dstack([table_bgr, np.round(full_alpha * 255.0).astype(np.uint8)])
    return pom_bgra, full_alpha


def chroma_key_extract(bgr):
    """Smooth green-screen alpha extraction + complete green-spill suppression."""
    b = bgr[:, :, 0].astype(np.float32)
    g = bgr[:, :, 1].astype(np.float32)
    r = bgr[:, :, 2].astype(np.float32)

    # Greenness excess over red & blue (pure neutral silver/black/white has excess <= ~5)
    rb_max = np.maximum(r, b)
    green_excess = g - rb_max

    # Smooth alpha ramp:
    # green_excess <= 18 -> fully opaque object (alpha = 1.0)
    # green_excess >= 95 -> fully transparent background (alpha = 0.0)
    alpha = np.clip((95.0 - green_excess) / (95.0 - 18.0), 0.0, 1.0)

    # Remove tiny isolated specks in background if any
    mask_bin = (alpha > 0.05).astype(np.uint8)
    num_l, lbls, stats, _ = cv2.connectedComponentsWithStats(mask_bin)
    if num_l > 1:
        best_id = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        keep = (lbls == best_id).astype(np.float32)
        keep = cv2.dilate(keep, np.ones((3, 3), np.uint8))
        alpha *= keep

    # Despill: clamp green cleanly to neutral R/B average so zero green tint survives
    g_despill = np.minimum(g, 0.50 * r + 0.50 * b)

    # Convert metallic areas (silver chain, clasp, bail, bezel, white dot) to crisp, luminous sterling silver!
    # Keep deep glossy black obsidian (lum < 40) untouched jet-black, and pull brighter metal pixels
    # cleanly toward true cool-bright sterling silver (desaturate any warm/brass cast + boost silver sheen).
    lum = 0.299 * r + 0.587 * g_despill + 0.114 * b
    metal_w = np.clip((lum - 38.0) / 85.0, 0.0, 1.0)
    # Brighten silver slightly (+16% contrast lift) with pure cool-neutral sterling silver tone
    silver_lum = np.clip((lum - 25.0) * 1.18 + 30.0, 0.0, 255.0)
    # Cool sterling tint: slightly crisp blue-white highlight, zero yellow/brass cast
    sr = np.clip(silver_lum * 0.985, 0, 255)
    sg = np.clip(silver_lum * 0.995, 0, 255)
    sb = np.clip(silver_lum * 1.035, 0, 255)

    r_out = np.clip(r * (1.0 - metal_w) + sr * metal_w, 0, 255)
    g_out = np.clip(g_despill * (1.0 - metal_w) + sg * metal_w, 0, 255)
    b_out = np.clip(b * (1.0 - metal_w) + sb * metal_w, 0, 255)

    bgra = np.stack([
        b_out.astype(np.uint8),
        g_out.astype(np.uint8),
        r_out.astype(np.uint8),
        np.round(alpha * 255.0).astype(np.uint8),
    ], axis=2)

    # Tight crop around the necklace with 28px transparent padding
    ys, xs = np.where(bgra[:, :, 3] > 10)
    pad = 28
    y0 = max(0, int(ys.min()) - pad)
    y1 = min(bgra.shape[0], int(ys.max()) + pad + 1)
    x0 = max(0, int(xs.min()) - pad)
    x1 = min(bgra.shape[1], int(xs.max()) + pad + 1)
    return bgra[y0:y1, x0:x1]


def composite_on_table(table_bgr, obj_bgra, cx_pct, cy_pct, target_h_pct=0.27, angle_deg=-14.0):
    """Composite transparent pendant onto the candlelit table with soft realistic cast shadow."""
    H, W = table_bgr.shape[:2]
    oh, ow = obj_bgra.shape[:2]
    new_h = int(round(H * target_h_pct))
    new_w = int(round(ow * (new_h / oh)))
    scaled = cv2.resize(obj_bgra, (new_w, new_h), interpolation=cv2.INTER_AREA)

    # Rotate gently for an organic resting-on-velvet pose
    diag = int(np.ceil(np.hypot(new_w, new_h))) + 24
    canvas = np.zeros((diag, diag, 4), dtype=np.uint8)
    oy = (diag - new_h) // 2
    ox = (diag - new_w) // 2
    canvas[oy : oy + new_h, ox : ox + new_w] = scaled
    M = cv2.getRotationMatrix2D((diag / 2.0, diag / 2.0), angle_deg, 1.0)
    rot = cv2.warpAffine(canvas, M, (diag, diag), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))

    # Build soft dark velvet drop shadow slightly offset downward-right
    a = rot[:, :, 3].astype(np.float32) / 255.0
    sh_a = cv2.GaussianBlur(a, (17, 17), 5.0) * 0.62

    out = table_bgr.astype(np.float32)
    cx = int(round(W * cx_pct))
    cy = int(round(H * cy_pct))
    y0 = cy - diag // 2
    x0 = cx - diag // 2

    def blend_layer(dst, src_rgb, src_a, dy=0, dx=0):
        sy0, sx0 = y0 + dy, x0 + dx
        sy1, sx1 = sy0 + diag, sx0 + diag
        iy0, ix0 = max(0, sy0), max(0, sx0)
        iy1, ix1 = min(H, sy1), min(W, sx1)
        if iy1 <= iy0 or ix1 <= ix0:
            return
        oy0, ox0 = iy0 - sy0, ix0 - sx0
        oy1, ox1 = oy0 + (iy1 - iy0), ox0 + (ix1 - ix0)
        aa = src_a[oy0:oy1, ox0:ox1, None]
        dst[iy0:iy1, ix0:ix1] = dst[iy0:iy1, ix0:ix1] * (1.0 - aa) + src_rgb[oy0:oy1, ox0:ox1] * aa

    # 1. Shadow pass
    blend_layer(out, np.zeros((diag, diag, 3), dtype=np.float32), sh_a, dy=7, dx=5)
    # 2. Pendant pass (keep crisp bright sterling silver clearly gleaming on the dark velvet!)
    fg = rot[:, :, :3].astype(np.float32) * 0.95
    blend_layer(out, fg, a, dy=0, dx=0)
    return np.clip(out, 0, 255).astype(np.uint8)


def main():
    bgr = cv2.imread(str(SRC))
    bgra = chroma_key_extract(bgr)
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(OUT_PNG), bgra)
    print(f"Saved transparent PNG -> {OUT_PNG} ({bgra.shape[1]}x{bgra.shape[0]})")

    table = cv2.imread(str(TABLE_IMG))
    pom_bgra, pom_alpha = extract_pomegranate_overlay(table)
    cv2.imwrite(str(POM_PNG), pom_bgra)
    print(f"Saved pomegranate overlay PNG -> {POM_PNG}")

    # Layer 2: Positive CCW rotation (+52 deg) swings the upper silver chain LEFT directly UNDERNEATH
    # the ruby pomegranate while presenting the entire gleaming black Yin pendant cleanly to the lower-right!
    on_table = composite_on_table(table, bgra, cx_pct=0.168, cy_pct=0.805, target_h_pct=0.220, angle_deg=52.0)

    # Layer 3: Soft contact shadow from the pomegranate onto the chain links + the ruby pomegranate on top!
    pom_shadow = cv2.GaussianBlur(pom_alpha, (21, 21), 6.0) * 0.58
    pom_shadow = np.roll(pom_shadow, 5, axis=0)
    pom_shadow = np.roll(pom_shadow, 5, axis=1)
    comp = on_table.astype(np.float32) * (1.0 - pom_shadow[:, :, None])
    pa = pom_alpha[:, :, None]
    comp = comp * (1.0 - pa) + table.astype(np.float32) * pa
    on_table_final = np.clip(comp, 0, 255).astype(np.uint8)

    # Build clean side-by-side showcase: Left = High-zoom crop of pomegranate resting on silver chain, Right = Full 16:9 table!
    panel_h = 560
    # Zoom crop on bottom-left corner (y=460..756, x=40..420 -> 380x296 -> scaled to 500x560 padded nicely)
    H, W = table.shape[:2]
    crop = on_table_final[int(H * 0.60) : int(H * 0.96), int(W * 0.06) : int(W * 0.31)]
    ch, cw = crop.shape[:2]
    left_w = int(round(cw * (panel_h / ch)))
    left = cv2.resize(crop, (left_w, panel_h), interpolation=cv2.INTER_LANCZOS4)

    right_w = int(round(W * (panel_h / H)))
    right = cv2.resize(on_table_final, (right_w, panel_h), interpolation=cv2.INTER_AREA)

    font = cv2.FONT_HERSHEY_SIMPLEX
    for img, lbl in [
        (left, "1. Close-Up: Pomegranate Resting on Silver Chain"),
        (right, "2. Full Table View (Chain Tucked Under Pomegranate)"),
    ]:
        cv2.rectangle(img, (0, 0), (img.shape[1], 36), (14, 18, 30), -1)
        cv2.putText(img, lbl, (14, 24), font, 0.58, (238, 218, 162), 1, cv2.LINE_AA)

    sep = np.full((panel_h, 6, 3), (84, 142, 178), dtype=np.uint8)
    showcase = np.hstack([left, sep, right])
    cv2.imwrite(str(ART_PREVIEW), showcase, [cv2.IMWRITE_JPEG_QUALITY, 95])
    print(f"Saved preview showcase -> {ART_PREVIEW} ({showcase.shape[1]}x{showcase.shape[0]})")


if __name__ == "__main__":
    main()
