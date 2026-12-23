"""Step 1: Build aligned pixel-median Master Frame & measure exact arch/medallion/ribbon geometry."""

import pathlib
import cv2
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
CARDS_DIR = ROOT / "deck" / "cards"
OUT_DIR = ROOT / "deck" / "frames"

# Cleanest early high-res cards (1664x2496) including long titles (High Priestess, Wheel of Fortune)
ANCHOR_NAME = "c02_two_of_cups_v1.jpeg"
CLEAN_CARDS = [
    "c02_two_of_cups_v1.jpeg",
    "m00_the_fool_v1.jpeg",
    "m01_the_magician_v1.jpeg",
    "m02_the_high_priestess_v1.jpeg",
    "m03_the_empress_v1.jpeg",
    "m04_the_emperor_v1.jpeg",
    "m05_the_hierophant_v1.jpeg",
    "m06_the_lovers_v1.jpeg",
    "m07_the_chariot_v1.jpeg",
    "m09_the_hermit_v1.jpeg",
    "m10_wheel_of_fortune_v1.jpeg",
    "m11_justice_v1.jpeg",
]

H, W = 2496, 1664


def border_mask_for_ecc():
    """Outer frame mask (merlons + 4 corner rosettes + side pillars) used strictly for alignment."""
    m = np.zeros((H, W), dtype=np.uint8)
    m[:380, :] = 255          # top border + upper rosettes
    m[2120:, :] = 255         # bottom border + lower rosettes
    m[:, :290] = 255          # left vertical border
    m[:, W - 290:] = 255      # right vertical border
    # Exclude center top medallion interior & bottom ribbon interior from ECC
    cv2.circle(m, (W // 2, 240), 110, 0, -1)
    m[2140:2360, 420:W - 420] = 0
    return m


def align_to_anchor(img_bgr, anchor_gray, ecc_mask):
    """Sub-pixel affine alignment using OpenCV ECC on downscaled border."""
    scale = 0.25
    a_small = cv2.resize(anchor_gray, (0, 0), fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    t_gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    t_small = cv2.resize(t_gray, (0, 0), fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    m_small = cv2.resize(ecc_mask, (0, 0), fx=scale, fy=scale, interpolation=cv2.INTER_NEAREST)

    warp = np.eye(2, 3, dtype=np.float32)
    criteria = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 80, 1e-5)
    cc, warp = cv2.findTransformECC(a_small, t_small, warp, cv2.MOTION_AFFINE, criteria, m_small)

    # Rescale translation back to full resolution
    warp_full = warp.copy()
    warp_full[0, 2] /= scale
    warp_full[1, 2] /= scale
    aligned = cv2.warpAffine(
        img_bgr, warp_full, (W, H),
        flags=cv2.INTER_LANCZOS4 + cv2.WARP_INVERSE_MAP,
        borderMode=cv2.BORDER_REPLICATE,
    )
    return aligned, cc, warp_full


def main():
    anchor = cv2.imread(str(CARDS_DIR / ANCHOR_NAME))
    anchor_gray = cv2.cvtColor(anchor, cv2.COLOR_BGR2GRAY)
    ecc_mask = border_mask_for_ecc()

    stack = [anchor]
    print(f"Anchor: {ANCHOR_NAME}, shape={anchor.shape}")
    for fn in CLEAN_CARDS[1:]:
        img = cv2.imread(str(CARDS_DIR / fn))
        aligned, cc, wf = align_to_anchor(img, anchor_gray, ecc_mask)
        print(f"  Aligned {fn:35s} cc={cc:.4f} dx={wf[0,2]:+.1f} dy={wf[1,2]:+.1f}")
        stack.append(aligned)

    arr = np.stack(stack, axis=0)  # (N, H, W, 3)
    median_frame = np.median(arr, axis=0).astype(np.uint8)
    std_map = np.std(arr.astype(np.float32), axis=0).mean(axis=2)  # (H, W)

    # Save median frame & std_map heatmap for deterministic mask extraction
    cv2.imwrite(str(OUT_DIR / "master_frame_median_v1.png"), median_frame)
    np.save(str(OUT_DIR / "master_frame_std_v1.npy"), std_map)

    # Sharpness check (Laplacian variance on outer border)
    def border_sharpness(bgr):
        g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
        lap = cv2.Laplacian(g, cv2.CV_64F)
        return float(lap[ecc_mask > 0].var())

    print(f"\nBorder Sharpness (Laplacian Var):")
    print(f"  Anchor ({ANCHOR_NAME}): {border_sharpness(anchor):.1f}")
    print(f"  Median Master Frame:     {border_sharpness(median_frame):.1f}")
    for test_fn in ["p14_king_of_pentacles_v1.jpeg", "p13_queen_of_pentacles_v1.jpeg", "p12_knight_of_pentacles_v1.jpeg"]:
        ti = cv2.imread(str(CARDS_DIR / test_fn))
        print(f"  Test ({test_fn}): {border_sharpness(ti):.1f}")

    # Inspect std_map statistics to locate exact variable zones
    # 1. Top medallion variable zone (y: 120..360, x: 680..984)
    med_roi = std_map[120:360, 680:984]
    ys, xs = np.where(med_roi > 22)
    if len(ys):
        print(f"\nTop Medallion high-variance box: x=[{680+xs.min()}..{680+xs.max()}], y=[{120+ys.min()}..{120+ys.max()}]")
        print(f"  Center approx: cx={680+(xs.min()+xs.max())/2:.1f}, cy={120+(ys.min()+ys.max())/2:.1f}, rx={(xs.max()-xs.min())/2:.1f}, ry={(ys.max()-ys.min())/2:.1f}")

    # 2. Inner arch artwork zone (y: 340..2150, x: 250..1414)
    print("\nInner Arch high-variance horizontal spans (std > 22):")
    for y in [370, 400, 440, 500, 580, 680, 800, 950, 1100, 1400, 1800, 2050, 2100, 2130]:
        row = std_map[y, 260:W - 260]
        idx = np.where(row > 22)[0]
        if len(idx):
            print(f"  y={y:4d}: x=[{260+idx.min():4d} .. {260+idx.max():4d}]  width={idx.max()-idx.min():4d}")
        else:
            print(f"  y={y:4d}: (frame only)")

    # 3. Bottom ribbon text zone (y: 2120..2380, x: 400..1264)
    print("\nBottom Ribbon high-variance spans (std > 18):")
    for y in range(2140, 2360, 20):
        row = std_map[y, 400:W - 400]
        idx = np.where(row > 18)[0]
        if len(idx):
            print(f"  y={y:4d}: x=[{400+idx.min():4d} .. {400+idx.max():4d}]")


if __name__ == "__main__":
    main()
