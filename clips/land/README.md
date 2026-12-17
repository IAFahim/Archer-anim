# LAND · Kadamtala, right-facing

![Transparent one-shot landing preview](Land.gif)

**LAND** is a single landing in the default outfit. It has 93 standalone layered SVG frames sampled at 30 Hz. The final pose is held rather than looping. The GIF preview plays once in 3.10 seconds; the precise sample times are in `timing.json`. This clip does not include interactive wardrobe switching, a different camera angle, or another action.

The rear sandal now pulls back smoothly before it replants. Only `Land_11.svg`–`Land_16.svg` changed. The other 87 frames and the original timing are unchanged.

### Download and edit

1. Clone this repository or download its ZIP. Open `clips/land/`.
2. Run `python restore.py` with Python 3. It streams the numbered parts into the corrected `LAND-R22-Replant.tar.xz` and verifies the [SHA-256 checksum](SHA256SUMS).
3. Extract the archive. Open `Land_01.svg` through `Land_93.svg` in any SVG editor. The arms, hands, sleeves, face, garments and footwear are layered. Keep the layer transforms when replacing a drawing. Use `timing.json` to place the keys and hold the final pose.

[Preview GIF](Land.gif) · [Five independent reviews of the correction](REVIEW-RECORD.md) · [Right-facing character rig](https://github.com/IAFahim/Archer-char/tree/7d0b736efe844146385fe6528516792d2d146030/approved/right-profile/R22)

The archive contains only the 93 editable SVG frames and `timing.json`. No capture source or authoring inputs are included.
