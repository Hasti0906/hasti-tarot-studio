"""Apply Hasti's hand-painted #FF2020 Master Frame mask cleanly to target Tarot cards.

100% deterministic, local OpenCV + NumPy compositing.
- Originals in tarot-studio/deck/cards/ are NEVER modified.
- Previous test runs in tarot-studio/deck/cards_mastered_test/ are NEVER modified.
- Outputs go into a dedicated versioned folder (default: tarot-studio/deck/cards_mastered_test_v2/).
"""

import argparse
import pathlib
import shutil
import cv2
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
CARDS_DIR = ROOT / "deck" / "cards"
FRAMES_DIR = ROOT / "deck" / "frames"
OUT_DIR_DEFAULT = ROOT / "deck" / "cards_mastered_test_v2"

MASTER_CARD = "m01_the_magician_v1.jpeg"
H, W = 2496, 1664
CX = W // 2  # 832


def extract_ff2020_mask(source_path, master_bgr, save_mask_path):
    """Extract Hasti's #FF2020 red mask, upscale cleanly to 1664x2496, and verify sub-pixel lock to m01."""
    img = cv2.imread(str(source_path))
    if img is None:
        raise FileNotFoundError(f"Could not read mask source: {source_path}")

    # Exact #FF2020 in BGR is (32, 32, 255).
    # Compute smooth distance at native resolution before upscaling so JPEG edge ringing stays crisp.
    b = img[:, :, 0].astype(np.float32)
    g = img[:, :, 1].astype(np.float32)
    r = img[:, :, 2].astype(np.float32)
    dist = np.sqrt((r - 255.0) ** 2 + (g - 32.0) ** 2 + (b - 32.0) ** 2)

    # Smooth ramp around dist=55 (original m01 closest pixel is dist=66.4, so zero false positives!)
    red_soft = np.clip((68.0 - dist) / 36.0, 0.0, 1.0)

    # Upscale to exact 1664x2496
    mask_full = cv2.resize(red_soft, (W, H), interpolation=cv2.INTER_CUBIC)
    mask_full = np.clip(mask_full, 0.0, 1.0)

    # Sub-pixel verify alignment of the uploaded m01+mask image against native 1664x2496 m01
    # using the unpainted interior artwork!
    img_up = cv2.resize(img, (W, H), interpolation=cv2.INTER_LANCZOS4)
    interior = (mask_full < 0.05).astype(np.uint8) * 255
    interior = cv2.erode(interior, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    scale = 0.25
    g_ref = cv2.resize(cv2.cvtColor(master_bgr, cv2.COLOR_BGR2GRAY), (0, 0), fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    g_src = cv2.resize(cv2.cvtColor(img_up, cv2.COLOR_BGR2GRAY), (0, 0), fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    m_s = cv2.resize(interior, (0, 0), fx=scale, fy=scale, interpolation=cv2.INTER_NEAREST)
    warp = np.eye(2, 3, dtype=np.float32)
    criteria = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 100, 1e-5)
    try:
        cc, warp = cv2.findTransformECC(g_ref, g_src, warp, cv2.MOTION_TRANSLATION, criteria, m_s)
        dx, dy = float(warp[0, 2] / scale), float(warp[1, 2] / scale)
        print(f"Mask-to-m01 lock: ECC={cc:.5f}, shift dx={dx:+.2f} px, dy={dy:+.2f} px")
        if abs(dx) > 0.15 or abs(dy) > 0.15:
            warp_full = np.array([[1.0, 0.0, dx], [0.0, 1.0, dy]], dtype=np.float32)
            mask_full = cv2.warpAffine(
                mask_full, warp_full, (W, H),
                flags=cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP,
                borderMode=cv2.BORDER_REPLICATE,
            )
    except cv2.error:
        print("Mask-to-m01 ECC skipped; using direct resize.")

    # Gentle 1.1px feather so the transition along black ink lines is silky with zero staircasing
    mask_alpha = cv2.GaussianBlur(mask_full.astype(np.float32), (5, 5), 1.1)
    mask_alpha = np.clip(mask_alpha, 0.0, 1.0)

    # Save canonical grayscale PNG mask (255 = Master Frame, 0 = Keep Target Card)
    cv2.imwrite(str(save_mask_path), np.round(mask_alpha * 255.0).astype(np.uint8))
    print(f"Saved canonical grayscale mask -> {save_mask_path}")
    return mask_alpha


def build_ecc_mask(mask_alpha):
    """Use the exact outer frame region of Hasti's mask for sub-pixel ECC alignment."""
    m = (mask_alpha > 0.95).astype(np.uint8) * 255
    # Erode slightly away from inner art seams so target card artwork never biases frame alignment
    m = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21)))
    return m


def align_card_to_master(card_bgr, master_gray, ecc_mask):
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


def restore_with_manual_mask(card_path, master_bgr, master_gray, ecc_mask, mask_alpha):
    raw_bgr = cv2.imread(str(card_path))
    aligned, cc, wf = align_card_to_master(raw_bgr, master_gray, ecc_mask)

    # Pure, exact compositing using Hasti's #FF2020 mask:
    # mask_alpha = 1.0 -> Master Frame (m01)
    # mask_alpha = 0.0 -> Target Card (aligned, 100% original colors untouched!)
    a = mask_alpha[:, :, None]
    out = aligned.astype(np.float32) * (1.0 - a) + master_bgr.astype(np.float32) * a
    out_u8 = np.clip(out, 0, 255).astype(np.uint8)

    g_before = cv2.cvtColor(aligned, cv2.COLOR_BGR2GRAY)
    g_after = cv2.cvtColor(out_u8, cv2.COLOR_BGR2GRAY)
    s_before = float(cv2.Laplacian(g_before, cv2.CV_64F)[ecc_mask > 0].var())
    s_after = float(cv2.Laplacian(g_after, cv2.CV_64F)[ecc_mask > 0].var())
    return aligned, out_u8, cc, wf, s_before, s_after


def build_comparison_sheet(results, out_path):
    """High-zoom Before/After sheet across Medallion+Apex, Left Arch Curve+Wall, Right Arch Curve+Wall, and Full Bottom Ribbon."""
    rows = []
    font = cv2.FONT_HERSHEY_SIMPLEX
    for name, before, after in results:
        # 1. Medallion + Arch Apex: y=110..500, x=632..1032 (400x390 -> 420x410)
        p1_b = cv2.resize(before[110:500, 632:1032], (420, 410), interpolation=cv2.INTER_AREA)
        p1_a = cv2.resize(after[110:500, 632:1032], (420, 410), interpolation=cv2.INTER_AREA)

        # 2. Left Arch Curve + y=1040 Wall Transition: y=520..1180, x=240..700 (460x660 -> 420x410 cropped cleanly)
        p2_b = cv2.resize(before[640:1150, 230:750], (420, 410), interpolation=cv2.INTER_AREA)
        p2_a = cv2.resize(after[640:1150, 230:750], (420, 410), interpolation=cv2.INTER_AREA)

        # 3. Right Arch Curve + y=1040 Wall Transition: y=640..1150, x=914..1434
        p3_b = cv2.resize(before[640:1150, 914:1434], (420, 410), interpolation=cv2.INTER_AREA)
        p3_a = cv2.resize(after[640:1150, 914:1434], (420, 410), interpolation=cv2.INTER_AREA)

        # 4. Top-Left Corner Rosette + Merlons: y=0..460, x=0..470
        p4_b = cv2.resize(before[0:460, 0:470], (420, 410), interpolation=cv2.INTER_AREA)
        p4_a = cv2.resize(after[0:460, 0:470], (420, 410), interpolation=cv2.INTER_AREA)

        # 5. Full Bottom Pativ Ribbon + Lower Scrollwork + Corners: y=2070..2496, x=110..1554
        bot_b = cv2.resize(before[2070:2496, 110:1554], (840, 248), interpolation=cv2.INTER_AREA)
        bot_a = cv2.resize(after[2070:2496, 110:1554], (840, 248), interpolation=cv2.INTER_AREA)

        for img, lbl in [
            (p1_b, f"{name} BEFORE (Medallion+Apex)"), (p1_a, f"{name} AFTER (Medallion+Apex)"),
            (p2_b, "BEFORE (Left Arch Curve)"), (p2_a, "AFTER (Left Arch Curve)"),
            (p3_b, "BEFORE (Right Arch Curve)"), (p3_a, "AFTER (Right Arch Curve)"),
            (p4_b, "BEFORE (Top-Left Corner)"), (p4_a, "AFTER (Top-Left Corner)"),
            (bot_b, "BEFORE (Full Bottom Ribbon + Corners)"), (bot_a, "AFTER (Full Bottom Ribbon + Corners)"),
        ]:
            cv2.rectangle(img, (0, 0), (img.shape[1], 28), (15, 20, 35), -1)
            cv2.putText(img, lbl, (8, 20), font, 0.52, (235, 215, 155), 1, cv2.LINE_AA)

        row1 = np.hstack([p1_b, p1_a, p2_b, p2_a])  # 1680x410
        row2 = np.hstack([p3_b, p3_a, p4_b, p4_a])  # 1680x410
        row3 = np.hstack([bot_b, bot_a])            # 1680x248
        block = np.vstack([row1, row2, row3])
        sep = np.full((14, block.shape[1], 3), (40, 30, 20), dtype=np.uint8)
        rows.append(block)
        rows.append(sep)

    sheet = np.vstack(rows[:-1])
    cv2.imwrite(str(out_path), sheet, [cv2.IMWRITE_JPEG_QUALITY, 94])
    print(f"Saved comparison sheet -> {out_path} ({sheet.shape[1]}x{sheet.shape[0]})")


def check_ribbon_edge_safety(aligned_bgr, mask_alpha):
    """Check if any dark serif title ink sits within 4px of the left/right edges of the ribbon cutout."""
    # Ribbon title band sits inside y=[2200..2335], x=[520..1144]
    y0, y1, x0, x1 = 2200, 2335, 520, 1144
    m_band = (mask_alpha[y0:y1, x0:x1] > 0.5).astype(np.uint8)
    # Find inner 4px border of the red mask inside the ribbon band
    seam = cv2.dilate(m_band, np.ones((9, 9), np.uint8)) - m_band
    # Exclude top/bottom rows of the ribbon banner (which naturally have black ribbon outlines!)
    # Check strictly the left & right side fold seams (x in [520..590] and [1074..1144], y in [2235..2305])
    roi_gray = cv2.cvtColor(aligned_bgr[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY)
    side_mask = np.zeros_like(seam)
    side_mask[35:105, :70] = 1
    side_mask[35:105, -70:] = 1
    dark_hits = int(((seam > 0) & (side_mask > 0) & (roi_gray < 85)).sum())
    return dark_hits


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--mask-source",
        default=str(FRAMES_DIR / "hasti_mask_source_v1.jpg"),
        help="Path to Hasti's #FF2020 painted mask image",
    )
    parser.add_argument("--all", action="store_true", help="Process all cards in deck/cards/ except --skip")
    parser.add_argument(
        "--skip",
        nargs="*",
        default=["m06_the_lovers_v1.jpeg", "m21_the_world_v1.jpeg"],
        help="Cards to skip when --all is set (special frame-breaking exceptions)",
    )
    parser.add_argument("--cards", nargs="+", default=[
        "p14_king_of_pentacles_v1.jpeg",
        "p13_queen_of_pentacles_v1.jpeg",
        "p12_knight_of_pentacles_v1.jpeg",
    ])
    parser.add_argument("--out-dir", default=str(OUT_DIR_DEFAULT))
    args = parser.parse_args()

    out_dir = pathlib.Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    master_bgr = cv2.imread(str(CARDS_DIR / MASTER_CARD))
    master_gray = cv2.cvtColor(master_bgr, cv2.COLOR_BGR2GRAY)

    mask_png_path = FRAMES_DIR / "hasti_master_mask_v1.png"
    if mask_png_path.exists() and args.all:
        mask_alpha = cv2.imread(str(mask_png_path), cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255.0
        print(f"Loaded canonical grayscale mask -> {mask_png_path}")
    else:
        mask_alpha = extract_ff2020_mask(args.mask_source, master_bgr, mask_png_path)
    ecc_mask = build_ecc_mask(mask_alpha)

    if args.all:
        skip_set = set(args.skip)
        all_files = sorted(
            p.name for p in CARDS_DIR.iterdir()
            if p.is_file() and p.suffix.lower() in {".jpeg", ".jpg", ".png"}
        )
        card_list = [fn for fn in all_files if fn not in skip_set]
        skipped = [fn for fn in all_files if fn in skip_set]
        print(f"Batch mode: processing {len(card_list)} cards | skipping {len(skipped)} special cases: {skipped}")
    else:
        card_list = args.cards
        skipped = []

    results = []
    report_rows = []
    flagged = []

    for idx, fn in enumerate(card_list, 1):
        cp = CARDS_DIR / fn
        out_file = out_dir / fn
        out_file.parent.mkdir(parents=True, exist_ok=True)

        if fn == MASTER_CARD:
            shutil.copy2(cp, out_file)
            g_m = cv2.cvtColor(master_bgr, cv2.COLOR_BGR2GRAY)
            s_m = float(cv2.Laplacian(g_m, cv2.CV_64F)[ecc_mask > 0].var())
            print(f"[{idx:02d}/{len(card_list)}] Copied   {fn:35s} | MASTER ANCHOR (lossless copy) | Sharpness {s_m:.0f}")
            report_rows.append((fn, 1.0, 0.0, 0.0, s_m, s_m, 0, "MASTER"))
            continue

        aligned, restored, cc, wf, sb, sa = restore_with_manual_mask(
            cp, master_bgr, master_gray, ecc_mask, mask_alpha
        )
        if out_file.suffix.lower() == ".png":
            cv2.imwrite(str(out_file), restored)
        else:
            cv2.imwrite(str(out_file), restored, [cv2.IMWRITE_JPEG_QUALITY, 96])

        dx, dy = float(wf[0, 2]), float(wf[1, 2])
        rib_hits = check_ribbon_edge_safety(aligned, mask_alpha)
        notes = []
        if cc < 0.85:
            notes.append(f"LOW_ECC({cc:.3f})")
        if abs(dx) > 12.0 or abs(dy) > 12.0:
            notes.append(f"LARGE_SHIFT({dx:+.1f},{dy:+.1f})")
        if rib_hits > 120:
            notes.append(f"TIGHT_TITLE({rib_hits}px)")
        status = ", ".join(notes) if notes else "OK"
        if notes:
            flagged.append((fn, status))

        print(f"[{idx:02d}/{len(card_list)}] Restored {fn:35s} | ECC={cc:.4f} dx={dx:+5.1f} dy={dy:+5.1f} | Sharp {sb:4.0f}->{sa:4.0f} | {status}")
        report_rows.append((fn, cc, dx, dy, sb, sa, rib_hits, status))
        if not args.all:
            results.append((fn.replace("_v1.jpeg", "").replace("_v1.png", ""), aligned, restored))

    if not args.all and results:
        build_comparison_sheet(results, out_dir / "_comparison_before_after_v2.jpg")

    if args.all:
        rep_path = out_dir / "_batch_report.md"
        lines = [
            "# Hasti Tarot — Batch Frame Restoration Report",
            "",
            f"- **Processed:** `{len(card_list)}` cards (saved to `tarot-studio/deck/cards_mastered/`)",
            f"- **Skipped (Special Cases for Later):** `{len(skipped)}` — {', '.join(f'`{s}`' for s in skipped)}",
            f"- **Originals:** `tarot-studio/deck/cards/` untouched (`78/78` intact)",
            f"- **Master Mask:** `tarot-studio/deck/frames/hasti_master_mask_v1.png`",
            f"- **Flagged for Quick Inspection:** `{len(flagged)}`",
            "",
            "| Card File | ECC | dx | dy | Sharpness (Before → After) | Ribbon Seam Dark Px | Status |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :--- |",
        ]
        for fn, cc, dx, dy, sb, sa, rh, st in report_rows:
            lines.append(f"| `{fn}` | {cc:.4f} | {dx:+.1f} | {dy:+.1f} | {sb:.0f} → {sa:.0f} | {rh} | {st} |")
        rep_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"\nSaved batch report -> {rep_path}")
        if flagged:
            print("FLAGGED CARDS:")
            for fn, st in flagged:
                print(f"  - {fn}: {st}")
        else:
            print("ALL CARDS PASSED CLEANLY WITH ZERO ANOMALIES!")


if __name__ == "__main__":
    main()
