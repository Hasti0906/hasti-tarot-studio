# Hasti Tarot — Frame Restoration Notes & Card Exceptions

> **Rule:** Never overwrite original images in `tarot-studio/deck/cards/`. Always output mastered tests and batches to separate reversible folders.

## 1. Frame-Breaking Artwork Exceptions (Inner Art Extends Outside the Arch)
These cards have inner illustration elements that intentionally break out past the Sasanian pearl arch frame — **do NOT blindly apply the standard arch cutout mask to them** (either keep their original frame if already sharp, or carve a custom exception mask to preserve the overlapping artwork):

| Card ID | File Name | Arcana | Notes |
| :--- | :--- | :--- | :--- |
| `m06` | `m06_the_lovers_v1.jpeg` | Major Arcana (VI — The Lovers) | Inner artwork extends out of the frame. Untouched original copied into `cards_mastered/` (`78/78` complete); saved mask & script for optional custom masking later. |
| `m21` | `m21_the_world_v1.jpeg` | Major Arcana (XXI — The World) | Inner artwork extends out of the frame. Untouched original copied into `cards_mastered/` (`78/78` complete); saved mask & script for optional custom masking later. |

*(Add any additional cards spotted during review here.)*

## 2. Manual Master Mask Checklist (In Progress with Hasti)
- **Arch Curve & Apex:** Hug the exact inner black ink hairline continuously from the pointed apex down to the vertical walls (no inward sky bleed and no `y = 1040` stair-step).
- **Top Medallion Inner Gold Rim:** Include the full inner metallic gold rim in the Master Frame mask so the inner cutout sits strictly inside the dark-lapis disc (`cy ≈ 258`).
- **Bottom *Pativ* Ribbon & Scrollwork (Lower Priority):** Keep the lower ribbon boundary tight (no jagged drips onto the lower blue scrollwork or gold bar), and handle ribbon green tint / fold cleanliness carefully.
