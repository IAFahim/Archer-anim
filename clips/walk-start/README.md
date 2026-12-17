# WALK START · Kadamtala, right-facing

![Transparent one-shot walk-start preview](Walk-start.gif)

The character starts from rest and steps forward, alternating planted feet with a heel roll. The transparent preview plays once in 2.30 seconds.

1. Clone the repository or download its ZIP and open `clips/walk-start/`.
2. Run `python3 restore.py` to assemble and verify `Walk-start-R22.tar.xz`, or `python3 restore.py --check` to verify without writing it.
3. Extract the archive and edit `Walk-start_001.svg` through `Walk-start_069.svg` in an SVG editor.

The layered poses are sampled at 30 Hz in the default outfit. For in-place playback, show the SVGs at the sample times in `timing.json`. To reproduce the forward-moving preview, apply the corresponding `root_translation_x_svg_units` values once to the poses and hold the last sample for `final_hold_s`. Do not reapply this movement to the GIF, which already includes it.

[Five independent reviews](REVIEW-RECORD.md) · [Right-facing base rig](https://github.com/IAFahim/Archer-char/tree/7d0b736efe844146385fe6528516792d2d146030/approved/right-profile/R22)

This is a standalone clip. No capture files, other angles, cross-clip transitions, or runtime performance claims are included.
