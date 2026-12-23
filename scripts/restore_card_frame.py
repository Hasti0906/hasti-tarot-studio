"""Non-destructive, deterministic Python frame restoration for Hasti Tarot (Option A).

Replaces smudged outer border, Persepolis merlons, 4 turquoise corner rosettes,
side scrollwork, spandrels, curved Sasanian pearl arch, top medallion outer ring,
and bottom Pativ ribbon outer borders/curled tails using ONE razor-sharp pristine
Master Frame, while preserving each card's:
  1. Central arched artwork window (with curved Sasanian arch seam)
  2. Top medallion inner dark-lapis disc (Roman numeral / Court crest)
  3. Bottom Pativ ribbon curved inner title strip (with local ivory tint matching)

All originals in deck/cards/ remain 100% untouched.
"""

import argparse
import pathlib
import cv2
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
CARDS_DIR = ROOT / "deck" / "cards"
FRAMES_DIR = ROOT / "deck" / "frames"
TEST_OUT_DIR = ROOT / "deck" / "cards_mastered_test"

# Sharpest verified early 1664x2496 card (Laplacian border sharpness = 2471.3)
MASTER_CARD = "m01_the_magician_v1.jpeg"
H, W = 2496, 1664
CX = W // 2  # 832


def build_ecc_mask():
    """Outer border mask used strictly for sub-pixel OpenCV ECC alignment."""
    m = np.zeros((H, W), dtype=np.uint8)
    m[:380, :] = 255
    m[2120:, :] = 255
    m[:, :290] = 255
    m[:, W - 290:] = 255
    cv2.circle(m, (CX, 244), 115, 0, -1)
    m[2130:2365, 420:W - 420] = 0
    return m


def align_card_to_master(card_bgr, master_gray, ecc_mask):
    """Align target card to Master Frame geometry (handles both 1664x2496 & 832x1248)."""
    if card_bgr.shape[:2] != (H, W):
        card_bgr = cv2.resize(card_bgr, (W, H), interpolation=cv2.INTER_LANCZOS4)

    scale = 0.25
    a_s = cv2.resize(master_gray, (0, 0), fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    t_g = cv2.cvtColor(card_bgr, cv2.COLOR_BGR2GRAY)
    t_s = cv2.resize(t_g, (0, 0), fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    m_s = cv2.resize(ecc_mask, (0, 0), fx=scale, fy=scale, interpolation=cv2.INTER_NEAREST)

    warp = np.eye(2, 3, dtype=np.float32)
    criteria = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 100, 1e-5)
    try:
        cc, warp = cv2.findTransformECC(a_s, t_s, warp, cv2.MOTION_AFFINE, criteria, m_s)
    except cv2.error:
        cc = 0.0
        warp = np.eye(2, 3, dtype=np.float32)

    warp_full = warp.copy()
    warp_full[0, 2] /= scale
    warp_full[1, 2] /= scale
    aligned = cv2.warpAffine(
        card_bgr,
        warp_full,
        (W, H),
        flags=cv2.INTER_LANCZOS4 + cv2.WARP_INVERSE_MAP,
        borderMode=cv2.BORDER_REPLICATE,
    )
    return aligned, cc, warp_full


def extract_precise_masks(master_bgr, median_bgr):
    """Derive exact symmetric curved arch, top medallion disc, and bottom ribbon text masks.

    Returns dict of float32 alpha masks in [0, 1] where 1.0 = keep TARGET CARD pixel,
    0.0 = use MASTER FRAME pixel.
    """
    # --- 1. CURVED INNER ARCH WINDOW ---
    # Detect bright pearls on the clean median frame (ivory pearls have high V, low S)
    hsv_med = cv2.cvtColor(median_bgr, cv2.COLOR_BGR2HSV)
    V, S = hsv_med[:, :, 2], hsv_med[:, :, 1]
    pearl_cand = ((V > 160) & (S < 105)).astype(np.uint8)

    # Trace pearl centers from y=340 down to y=2115 along left & right halves
    # Restrict search band around the arch path so central art or outer rosettes aren't picked up
    y_samples = []
    half_widths = []
    # For each row y, look for the bright pearl band inside x in [285..832] on left and [832..1379] on right
    # Above y=1020 it curves inward toward (832, 352); below y=1020 it is vertical around x_left=305, x_right=1358
    for y in range(365, 2115, 4):
        # Expected approximate distance from center for search window
        if y >= 1020:
            # Straight vertical pearl columns around dist ~ 525 px (x ~ 307 and 1357)
            lo_d, hi_d = 495, 550
        else:
            # Pointed Persian arch: smooth curve from dist=0 at y=355 to dist=525 at y=1020
            t = (y - 355) / (1020 - 355)
            est_d = 525.0 * (1.0 - (1.0 - t) ** 1.85)
            lo_d = max(5, int(est_d - 65))
            hi_d = min(555, int(est_d + 65))

        left_xs = np.where(pearl_cand[y, CX - hi_d : CX - lo_d] > 0)[0]
        right_xs = np.where(pearl_cand[y, CX + lo_d : CX + hi_d] > 0)[0]
        dists = []
        if len(left_xs):
            # Innermost pearl pixel on left is the rightmost hit in left slice
            d_l = hi_d - left_xs.max()
            dists.append(d_l)
        if len(right_xs):
            # Innermost pearl pixel on right is the leftmost hit in right slice
            d_r = lo_d + right_xs.min()
            dists.append(d_r)
        if dists:
            y_samples.append(y)
            half_widths.append(float(np.median(dists)))

    y_arr = np.array(y_samples, dtype=np.float64)
    d_arr = np.array(half_widths, dtype=np.float64)

    # Smooth the curved arch upper profile (y < 1060) with a robust polynomial fit,
    # and lock the straight vertical walls cleanly below y = 1040.
    vert_mask = (y_arr >= 1060) & (y_arr <= 2000)
    pearl_inner_vert = float(np.median(d_arr[vert_mask]))
    # The thin gold inner arch line + black ink hairline sits ~19 px inward from the inner pearl rim!
    # At y=1400 on m01: pearl inner rim ~315 (dist=517), black ink line ~335 (dist=497) -> offset ~ 20 px
    inward_offset = 20.0
    wall_hw = pearl_inner_vert - inward_offset  # ~497 px

    # Build smooth symmetric inner-arch half-width for every y from apex to bottom of art
    # Fit upper curve to inner pearl boundary minus inward_offset
    upper_sel = (y_arr >= 375) & (y_arr <= 1060)
    uy = y_arr[upper_sel]
    ud = d_arr[upper_sel]
    # Remove outliers via rolling median before polynomial fit
    ud_med = np.array([
        np.median(ud[max(0, i - 5) : min(len(ud), i + 6)])
        for i in range(len(ud))
    ])
    # Fit smooth 4th-degree polynomial to pearl inner edge on upper arch
    poly = np.poly1d(np.polyfit(uy, ud_med, 4))

    # Find exact apex y where inner curve reaches 0 after inward offset along normal
    arch_pts_left = []
    arch_pts_right = []
    # Bottom cutoff of inner artwork sits right above the top curve of the bottom Pativ ribbon (~y=2112..2175)
    # Wait: the top of the bottom ribbon dips down in the center (y~2208 at x=832) and rises at the corners (y~2125 at x=470),
    # and the left/right lower rosettes sit below y=2115 outside x<465 / x>1200!
    # Let's trace the exact upper contour of the bottom ribbon + lower frame cleanly!
    y_bottom_art = 2195

    for y in range(365, y_bottom_art + 1):
        if y < 1040:
            # Compute curve slope to offset cleanly along the curve normal (not just horizontally!)
            d_pearl = float(poly(y))
            dd_dy = float(poly.deriv()(y))
            # Normal horizontal factor: offset_x = inward_offset * sqrt(1 + (dd/dy)^2)
            # Cap slope amplification near apex so tip stays gracefully pointed
            norm_factor = min(2.0, np.sqrt(1.0 + dd_dy * dd_dy))
            hw = d_pearl - inward_offset * norm_factor
            hw = min(hw, wall_hw)
        else:
            hw = wall_hw

        if hw > 2.0:
            arch_pts_left.append([int(round(CX - hw)), y])
            arch_pts_right.append([int(round(CX + hw)), y])

    arch_poly = np.array(arch_pts_left + arch_pts_right[::-1], dtype=np.int32)
    art_mask = np.zeros((H, W), dtype=np.uint8)
    cv2.fillPoly(art_mask, [arch_poly], 255)

    # Keep arch_mask extending cleanly down to y = 2195 inside x in [332..1332],
    # only carving out the lower corner rosette boxes outside x < 485 and x > 1179 below y = 2116,
    # and the lower horizontal lapis border below the bottom of the central artwork (~y = 2215)!
    art_mask[2116:, :485] = 0
    art_mask[2116:, W - 485:] = 0
    art_mask[2215:, :] = 0

    # --- 2. TOP MEDALLION INNER DARK-LAPIS DISC ---
    # Radius (92, 90) preserves 100% of both Roman numerals AND wide golden Court Crests (e.g. Daric rosette)
    # while replacing 100% of the smudged outer gold medallion ring and floral scrollwork!
    med_mask = np.zeros((H, W), dtype=np.uint8)
    cv2.ellipse(med_mask, (CX, 244), (92, 90), 0, 0, 360, 255, -1)

    art_alpha = cv2.GaussianBlur(art_mask.astype(np.float32) / 255.0, (7, 7), 1.8)
    med_alpha = cv2.GaussianBlur(med_mask.astype(np.float32) / 255.0, (11, 11), 3.0)

    print(f"Geometry Lock -> Arch vertical wall half-width: {wall_hw:.1f} px (x={CX-wall_hw:.1f}..{CX+wall_hw:.1f})")
    print(f"Geometry Lock -> Arch apex y: {arch_pts_left[0][1]}")

    return {
        "art_alpha": art_alpha,
        "med_alpha": med_alpha,
        "art_bin": art_mask,
        "med_bin": med_mask,
    }


def extract_card_ribbon_alpha(aligned_bgr):
    """Per-card exact Pativ ribbon silhouette mask (preserves full card title + curled ribbon cleanly
    regardless of title width, while letting Master Frame replace 100% of smudged outer rosettes,
    merlons, and dark lapis scrollwork right up to the ribbon's crisp dark ink edge!)."""
    # Search strictly inside the ribbon zone y=[2105..2385], x=[415..1249]
    y0, y1 = 2105, 2385
    x0, x1 = 415, W - 415
    roi = aligned_bgr[y0:y1, x0:x1]
    b, g, r = roi[:, :, 0], roi[:, :, 1], roi[:, :, 2]

    # Warm ivory parchment pixels of the Pativ ribbon (bright, warm, clearly separated from dark lapis & gold scrollwork)
    ivory = (
        (r > 135) & (g > 120) & (b > 75)
        & ((r.astype(int) - b.astype(int)) < 110)
        & ((r.astype(int) + g.astype(int) + b.astype(int)) > 360)
    ).astype(np.uint8) * 255

    # Close interior letter strokes + vertical ribbon fold shadows into one solid connected ribbon mask
    closed = cv2.morphologyEx(ivory, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (33, 33)))
    # Remove tiny isolated bright specs outside the ribbon
    opened = cv2.morphologyEx(closed, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))

    num_l, lbls, stats, _ = cv2.connectedComponentsWithStats(opened)
    if num_l <= 1:
        return np.zeros((H, W), dtype=np.float32), np.zeros((H, W), dtype=np.uint8)

    # Keep the largest connected component (the Pativ ribbon itself)
    best_id = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    rib_roi = (lbls == best_id).astype(np.uint8) * 255
    # Fill any internal holes inside the ribbon completely
    cnts, _ = cv2.findContours(rib_roi, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(rib_roi, cnts, -1, 255, -1)
    # Dilate by 5 px so the ribbon's own crisp dark ink outline sits cleanly on the seam
    rib_roi = cv2.dilate(rib_roi, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))

    rib_full = np.zeros((H, W), dtype=np.uint8)
    rib_full[y0:y1, x0:x1] = rib_roi
    rib_alpha = cv2.GaussianBlur(rib_full.astype(np.float32) / 255.0, (7, 7), 1.8)
    return rib_alpha, rib_full


def color_match_region(target_bgr, master_bgr, binary_mask, bright_only=False):
    """Subtle additive mean-tint match inside uniform background (ivory ribbon / dark lapis disc)."""
    sel = binary_mask > 0
    if bright_only:
        # Match strictly on parchment pixels (ignore dark text ink!)
        tg = cv2.cvtColor(target_bgr, cv2.COLOR_BGR2GRAY)
        mg = cv2.cvtColor(master_bgr, cv2.COLOR_BGR2GRAY)
        t_sel = sel & (tg > 150)
        m_sel = sel & (mg > 150)
    else:
        # Match strictly on dark lapis disc pixels (ignore gold numeral/crest!)
        tg = cv2.cvtColor(target_bgr, cv2.COLOR_BGR2GRAY)
        mg = cv2.cvtColor(master_bgr, cv2.COLOR_BGR2GRAY)
        t_sel = sel & (tg < 75)
        m_sel = sel & (mg < 75)

    if t_sel.sum() < 100 or m_sel.sum() < 100:
        return target_bgr

    t_med = np.median(target_bgr[t_sel].astype(np.float32), axis=0)
    m_med = np.median(master_bgr[m_sel].astype(np.float32), axis=0)
    delta = np.clip(m_med - t_med, -25.0, 25.0)
    shifted = np.clip(target_bgr.astype(np.float32) + delta, 0, 255).astype(np.uint8)
    return shifted


def restore_single_card(card_path, master_bgr, master_gray, ecc_mask, masks):
    raw_bgr = cv2.imread(str(card_path))
    aligned, cc, wf = align_card_to_master(raw_bgr, master_gray, ecc_mask)

    # Start from the razor-sharp Master Frame
    out = master_bgr.astype(np.float32)

    # 1. Composite central arched artwork (exact original colors untouched!)
    a_art = masks["art_alpha"][:, :, None]
    out = out * (1.0 - a_art) + aligned.astype(np.float32) * a_art

    # 2. Composite top medallion numeral/crest (subtle dark-lapis tint match for invisible ring seam)
    med_matched = color_match_region(aligned, master_bgr, masks["med_bin"], bright_only=False)
    a_med = masks["med_alpha"][:, :, None]
    out = out * (1.0 - a_med) + med_matched.astype(np.float32) * a_med

    # 3. Composite this card's own exact Pativ ribbon silhouette (0 letter clipping, 0 crease ghosts!)
    rib_alpha, _ = extract_card_ribbon_alpha(aligned)
    a_rib = rib_alpha[:, :, None]
    out = out * (1.0 - a_rib) + aligned.astype(np.float32) * a_rib

    out_u8 = np.clip(out, 0, 255).astype(np.uint8)

    # Sharpness metric before vs after on outer frame
    g_before = cv2.cvtColor(aligned, cv2.COLOR_BGR2GRAY)
    g_after = cv2.cvtColor(out_u8, cv2.COLOR_BGR2GRAY)
    s_before = float(cv2.Laplacian(g_before, cv2.CV_64F)[ecc_mask > 0].var())
    s_after = float(cv2.Laplacian(g_after, cv2.CV_64F)[ecc_mask > 0].var())
    return aligned, out_u8, cc, wf, s_before, s_after


def build_comparison_sheet(results, out_path):
    """Build a crisp zoomed Before/After sheet for top rosette, arch+medallion, and ribbon corners."""
    rows = []
    font = cv2.FONT_HERSHEY_SIMPLEX
    for name, before, after in results:
        # 3 high-detail crop zones:
        # (A) Top-left rosette + merlons + upper pearl arch: y=0..520, x=0..600
        # (B) Top medallion + arch apex: y=80..540, x=532..1132
        # (C) Full bottom Pativ ribbon + lower rosettes: y=2060..2496, x=0..1664 (scaled to match)
        c1_b = cv2.resize(before[0:520, 0:600], (420, 364), interpolation=cv2.INTER_AREA)
        c1_a = cv2.resize(after[0:520, 0:600], (420, 364), interpolation=cv2.INTER_AREA)

        c2_b = cv2.resize(before[90:550, 532:1132], (420, 364), interpolation=cv2.INTER_AREA)
        c2_a = cv2.resize(after[90:550, 532:1132], (420, 364), interpolation=cv2.INTER_AREA)

        c3_b = cv2.resize(before[2060:2496, 120:1544], (840, 258), interpolation=cv2.INTER_AREA)
        c3_a = cv2.resize(after[2060:2496, 120:1544], (840, 258), interpolation=cv2.INTER_AREA)

        for img, lbl in [
            (c1_b, f"{name} BEFORE (Corner)"), (c1_a, f"{name} AFTER (Corner)"),
            (c2_b, "BEFORE (Medallion+Apex)"), (c2_a, "AFTER (Medallion+Apex)"),
            (c3_b, "BEFORE (Ribbon + Lower Corners)"), (c3_a, "AFTER (Ribbon + Lower Corners)"),
        ]:
            cv2.rectangle(img, (0, 0), (img.shape[1], 30), (15, 20, 35), -1)
            cv2.putText(img, lbl, (10, 21), font, 0.58, (230, 210, 150), 1, cv2.LINE_AA)

        top_strip = np.hstack([c1_b, c1_a, c2_b, c2_a])  # width 1680, height 364
        bot_strip = np.hstack([c3_b, c3_a])              # width 1680, height 258
        block = np.vstack([top_strip, bot_strip])
        sep = np.full((12, block.shape[1], 3), (40, 30, 20), dtype=np.uint8)
        rows.append(block)
        rows.append(sep)

    sheet = np.vstack(rows[:-1])
    cv2.imwrite(str(out_path), sheet)
    print(f"Saved comparison sheet -> {out_path} ({sheet.shape[1]}x{sheet.shape[0]})")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cards", nargs="+", default=[
        "p14_king_of_pentacles_v1.jpeg",
        "p13_queen_of_pentacles_v1.jpeg",
        "p12_knight_of_pentacles_v1.jpeg",
    ])
    parser.add_argument("--out-dir", default=str(TEST_OUT_DIR))
    args = parser.parse_args()

    out_dir = pathlib.Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    master_bgr = cv2.imread(str(CARDS_DIR / MASTER_CARD))
    median_bgr = cv2.imread(str(FRAMES_DIR / "master_frame_median_v1.png"))
    master_gray = cv2.cvtColor(master_bgr, cv2.COLOR_BGR2GRAY)
    ecc_mask = build_ecc_mask()
    cv2.imwrite(str(FRAMES_DIR / "master_frame_v1.png"), master_bgr)

    masks = extract_precise_masks(master_bgr, median_bgr)

    # Save debug mask visualization overlay on master_bgr
    vis = master_bgr.copy()
    for key, color in [("art_bin", (0, 255, 0)), ("med_bin", (255, 255, 0))]:
        cnts, _ = cv2.findContours(masks[key], cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(vis, cnts, -1, color, 4)
    cv2.imwrite(str(out_dir / "_mask_contours_debug.jpg"), cv2.resize(vis, (832, 1248)), [cv2.IMWRITE_JPEG_QUALITY, 90])

    results = []
    for fn in args.cards:
        cp = CARDS_DIR / fn
        aligned, restored, cc, wf, sb, sa = restore_single_card(cp, master_bgr, master_gray, ecc_mask, masks)
        out_file = out_dir / fn
        cv2.imwrite(str(out_file), restored, [cv2.IMWRITE_JPEG_QUALITY, 96])
        print(f"Restored {fn:35s} | ECC={cc:.4f} dx={wf[0,2]:+.1f} dy={wf[1,2]:+.1f} | Sharpness {sb:.0f} -> {sa:.0f}")
        results.append((fn.replace("_v1.jpeg", ""), aligned, restored))

    build_comparison_sheet(results, out_dir / "_comparison_before_after.jpg")


if __name__ == "__main__":
    main()
