# WALK START V5 · Kadamtala, right-facing

![Transparent one-shot walk-start preview](Walk-start.gif)

[![Frames 000–015: original capture above, exact V5 below](comparison/Frames-000-015.webp)](comparison/Frames-000-015.webp)

<details>
<summary>More comparison frames (016–068)</summary>

[![Frames 016–031](comparison/Frames-016-031.webp)](comparison/Frames-016-031.webp)

[![Frames 032–047](comparison/Frames-032-047.webp)](comparison/Frames-032-047.webp)

[![Frames 048–063](comparison/Frames-048-063.webp)](comparison/Frames-048-063.webp)

[![Frames 064–068](comparison/Frames-064-068.webp)](comparison/Frames-064-068.webp)

</details>

The character starts from rest and steps forward. V5 refines arm follow-through and keeps the stride and heel roll tied to the capture. The transparent preview plays once in 2.30 seconds. The top row in each comparison is the original projected capture skeleton, not a skinned 3D character.

1. Clone the repository or download its ZIP and open `clips/walk-start/`.
2. Run `python3 restore.py` to assemble and verify `Walk-start-V5.tar.xz`, or `python3 restore.py --check` to verify without writing it.
3. Extract the archive and edit `Walk-start_001.svg` through `Walk-start_069.svg` in an SVG editor.

For in-place playback, use the sample times in `timing.json`. To reproduce the forward-moving preview, apply its `root_translation_x_svg_units` values once and hold the last sample for `final_hold_s`. The GIF already includes that movement.

[Review record](REVIEW-RECORD.md) · [Right-facing base rig](https://github.com/IAFahim/Archer-char/tree/7d0b736efe844146385fe6528516792d2d146030/approved/right-profile/R22)

This is one standalone right-facing clip. Raw capture files and other 2D angles are not included.
