"""Extract a razor-clean transparent PNG of the candlelit Persian reader hand from
its #00FF00 chroma-key render, preserving 100% of the Nishapur turquoise ring stone
via exterior border connectivity + edge-only green-spill suppression.
"""

import pathlib
import cv2
import numpy as np

SRC = pathlib.Path(r"C:\Users\msp\.gemini\antigravity\brain\711cd557-46ff-463f-879c-fad2a9e0d13c\tarot_right_hand_sprite_v2_1797750889754.jpg")
OUT_PNG = pathlib.Path(r"d:\My Projects\ai-drama-studio\tarot-studio\tarot-game\assets\hand\persian_hand_flip.png")


def extract_hand(bgr):
    H, W = bgr.shape[:2]
    b = bgr[:, :, 0].astype(np.float32)
    g = bgr[:, :, 1].astype(np.float32)
    r = bgr[:, :, 2].astype(np.float32)

    rb_max = np.maximum(r, b)
    green_excess = g - rb_max

    # Definite background mask: bright neon chroma-green (never matches turquoise stone where B is high!)
    is_bg_cand = ((green_excess > 35.0) & (b < 120.0) & (r < 130.0)).astype(np.uint8)

    # Keep ONLY background pixels connected to the image edges (protects everything inside the hand contour!)
    num_l, lbls, stats, _ = cv2.connectedComponentsWithStats(is_bg_cand)
    edge_labels = set(np.unique(lbls[0, :])) | set(np.unique(lbls[-1, :])) | set(np.unique(lbls[:, 0])) | set(np.unique(lbls[:, -1]))
    edge_labels.discard(0)
    # Also include the tiny closed gap between fingers if green_excess > 70 and b < 90
    strong_green = (green_excess > 70.0) & (b < 90.0) & (r < 95.0)
    bg_mask = np.isin(lbls, list(edge_labels)) | strong_green

    # Smooth anti-aliased alpha strictly around the background boundary
    near_bg = cv2.dilate(bg_mask.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0
    alpha = np.where(bg_mask, 0.0, 1.0).astype(np.float32)
    # Soft ramp on the 3px transition ring using green_excess
    ramp = np.clip((72.0 - green_excess) / (72.0 - 10.0), 0.0, 1.0)
    alpha = np.where(near_bg, np.minimum(alpha, ramp), alpha)
    alpha = cv2.GaussianBlur(alpha, (3, 3), 0.7)
    alpha = np.where(bg_mask & (green_excess > 85.0), 0.0, alpha)

    # Edge-only green despill (STRICTLY within 4px of background so the turquoise ring is 100% untouched!)
    edge_ring = cv2.dilate(bg_mask.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))) > 0
    g_despill = np.where(edge_ring, np.minimum(g, np.maximum(r, b) + 2.0), g)

    # Gentle warm candlelight ambient tone (matches candlelit velvet table nicely!)
    r_out = np.clip(r * 0.94 + 4.0, 0, 255)
    g_out = np.clip(g_despill * 0.90, 0, 255)
    b_out = np.clip(b * 0.85, 0, 255)

    bgra = np.stack([
        b_out.astype(np.uint8),
        g_out.astype(np.uint8),
        r_out.astype(np.uint8),
        np.round(np.clip(alpha, 0.0, 1.0) * 255.0).astype(np.uint8),
    ], axis=2)

    # Trim empty side/top transparent padding while keeping the wrist flush to bottom edge
    ys, xs = np.where(bgra[:, :, 3] > 12)
    x0 = max(0, int(xs.min()) - 18)
    x1 = min(W, int(xs.max()) + 19)
    y0 = max(0, int(ys.min()) - 18)
    y1 = H  # keep wrist flush to bottom
    return bgra[y0:y1, x0:x1]


def main():
    bgr = cv2.imread(str(SRC))
    bgra = extract_hand(bgr)
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(OUT_PNG), bgra)
    print(f"Saved transparent candlelit hand PNG -> {OUT_PNG} ({bgra.shape[1]}x{bgra.shape[0]})")


if __name__ == "__main__":
    main()
