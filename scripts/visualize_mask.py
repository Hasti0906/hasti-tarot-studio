"""Generate high-resolution visual overlay of the exact Master Frame replacement mask
currently used by restore_card_frame.py, overlaid directly on p14_king_of_pentacles_v1.jpeg.

Legend:
  - Semi-transparent MAGENTA/RED tint = Replaced by Master Frame (m01)
  - Clear / Untinted                  = Kept from the target card (p14)
  - Bright CYAN 2px line              = Exact 50% mask seam boundary
"""

import pathlib
import cv2
import numpy as np
import restore_card_frame as rcf

OUT_DIR = rcf.TEST_OUT_DIR


def make_overlay(base_bgr, replace_alpha):
    """Tint pixels where replace_alpha > 0 in translucent magenta-red and draw cyan 50% seam."""
    # Tint color (BGR): vivid magenta-red (140, 20, 255)
    tint = np.zeros_like(base_bgr, dtype=np.float32)
    tint[:, :] = (140.0, 20.0, 255.0)
    strength = (replace_alpha * 0.42)[:, :, None]
    vis = base_bgr.astype(np.float32) * (1.0 - strength) + tint * strength
    vis_u8 = np.clip(vis, 0, 255).astype(np.uint8)

    # Crisp 2px bright cyan contour on the exact 0.5 boundary
    bin_mask = (replace_alpha >= 0.5).astype(np.uint8) * 255
    cnts, _ = cv2.findContours(bin_mask, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(vis_u8, cnts, -1, (255, 255, 0), 2, cv2.LINE_AA)
    return vis_u8


def main():
    master_bgr = cv2.imread(str(rcf.CARDS_DIR / rcf.MASTER_CARD))
    median_bgr = cv2.imread(str(rcf.FRAMES_DIR / "master_frame_median_v1.png"))
    master_gray = cv2.cvtColor(master_bgr, cv2.COLOR_BGR2GRAY)
    ecc_mask = rcf.build_ecc_mask()
    masks = rcf.extract_precise_masks(master_bgr, median_bgr)

    raw_p14 = cv2.imread(str(rcf.CARDS_DIR / "p14_king_of_pentacles_v1.jpeg"))
    aligned_p14, _, _ = rcf.align_card_to_master(raw_p14, master_gray, ecc_mask)
    rib_alpha, _ = rcf.extract_card_ribbon_alpha(aligned_p14)

    # Exact effective weight of Master Frame (m01) in restore_single_card():
    # Step 1: start with master (1.0)
    # Step 2: blend aligned with art_alpha  -> master weight = 1 - art_alpha
    # Step 3: blend aligned with med_alpha  -> master weight *= (1 - med_alpha)
    # Step 4: blend aligned with rib_alpha  -> master weight *= (1 - rib_alpha)
    master_weight = (1.0 - masks["art_alpha"]) * (1.0 - masks["med_alpha"]) * (1.0 - rib_alpha)

    # 1. Full-resolution 1664x2496 overlay on the aligned ORIGINAL p14
    overlay_on_orig = make_overlay(aligned_p14, master_weight)
    # Add compact legend strip at the very top edge (y=0..46)
    cv2.rectangle(overlay_on_orig, (0, 0), (rcf.W, 48), (15, 18, 28), -1)
    cv2.putText(
        overlay_on_orig,
        "CURRENT MASK ON ORIGINAL p14  |  MAGENTA TINT = Replaced from Master Frame (m01)  |  CLEAR = Kept from Card  |  CYAN LINE = Seam",
        (24, 32),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.72,
        (245, 240, 210),
        2,
        cv2.LINE_AA,
    )
    full_path = OUT_DIR / "_mask_overlay_full_p14.png"
    cv2.imwrite(str(full_path), overlay_on_orig)
    print(f"Saved full-res mask overlay -> {full_path}")

    # 2. Also save a companion overlay on the Master Frame (m01) itself so you can see exactly
    #    where the mask sits relative to m01's gold arch line & pearls!
    overlay_on_m01 = make_overlay(master_bgr, master_weight)
    cv2.rectangle(overlay_on_m01, (0, 0), (rcf.W, 48), (15, 18, 28), -1)
    cv2.putText(
        overlay_on_m01,
        "CURRENT MASK ON MASTER FRAME (m01)  |  MAGENTA TINT = Copied to Target Cards  |  CLEAR = Cut Out  |  CYAN LINE = Seam",
        (24, 32),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.72,
        (245, 240, 210),
        2,
        cv2.LINE_AA,
    )
    m01_path = OUT_DIR / "_mask_overlay_full_m01.png"
    cv2.imwrite(str(m01_path), overlay_on_m01)
    print(f"Saved full-res mask overlay on m01 -> {m01_path}")

    # 3. High-zoom 4-panel crop sheet of the exact spots Hasti commented on
    crops = [
        ("1. Arch Apex + Top Medallion", overlay_on_orig[110:560, 560:1104]),
        ("2. Upper-Left Arch Curve", overlay_on_orig[420:870, 320:864]),
        ("3. Left Curve-to-Wall Step (y~1040)", overlay_on_orig[820:1270, 220:764]),
        ("4. Bottom Ribbon & Scrollwork", overlay_on_orig[2080:2430, 340:1324]),
    ]
    p1 = cv2.resize(crops[0][1], (640, 530), interpolation=cv2.INTER_AREA)
    p2 = cv2.resize(crops[1][1], (640, 530), interpolation=cv2.INTER_AREA)
    p3 = cv2.resize(crops[2][1], (640, 530), interpolation=cv2.INTER_AREA)
    p4 = cv2.resize(crops[3][1], (640, 530), interpolation=cv2.INTER_AREA)
    for img, lbl in [(p1, crops[0][0]), (p2, crops[1][0]), (p3, crops[2][0]), (p4, crops[3][0])]:
        cv2.rectangle(img, (0, 0), (img.shape[1], 32), (15, 18, 28), -1)
        cv2.putText(img, lbl, (12, 23), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 120), 2, cv2.LINE_AA)

    grid = np.vstack([np.hstack([p1, p2]), np.hstack([p3, p4])])
    zoom_path = OUT_DIR / "_mask_overlay_zoom_crops.jpg"
    cv2.imwrite(str(zoom_path), grid, [cv2.IMWRITE_JPEG_QUALITY, 94])
    print(f"Saved zoomed mask crop sheet -> {zoom_path}")


if __name__ == "__main__":
    main()
