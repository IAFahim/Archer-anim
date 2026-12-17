# LANDING V11 · Kadamtala, right-facing

![Transparent one-shot landing preview](Land.gif)

[![Frames 000-011: original projected joints above, V11 SVG render below](comparison/Frames-000-011.webp)](comparison/Frames-000-011.webp)

<details>
<summary>More matching capture / 2D frames (012–092)</summary>

[![Frames 012-023: original projected joints above, V11 SVG render below](comparison/Frames-012-023.webp)](comparison/Frames-012-023.webp)

[![Frames 024-035: original projected joints above, V11 SVG render below](comparison/Frames-024-035.webp)](comparison/Frames-024-035.webp)

[![Frames 036-047: original projected joints above, V11 SVG render below](comparison/Frames-036-047.webp)](comparison/Frames-036-047.webp)

[![Frames 048-059: original projected joints above, V11 SVG render below](comparison/Frames-048-059.webp)](comparison/Frames-048-059.webp)

[![Frames 060-071: original projected joints above, V11 SVG render below](comparison/Frames-060-071.webp)](comparison/Frames-060-071.webp)

[![Frames 072-083: original projected joints above, V11 SVG render below](comparison/Frames-072-083.webp)](comparison/Frames-072-083.webp)

[![Frames 084-092: original projected joints above, V11 SVG render below](comparison/Frames-084-092.webp)](comparison/Frames-084-092.webp)

</details>

A single landing that plays once for **3.10 seconds**, with **93 editable SVG keys** sampled at **30 Hz**. The second foot settles without sliding back at the end. The preview uses the default outfit and one camera angle.

In each comparison, the top is the original **projected GLB capture skeleton**, not a skinned character. The bottom is the exact V11 GIF frame, displayed on a light matte. Both use the same source key and timestamp; each row uses its own fixed scale. A key labelled 000 is `Land_01.svg`.

1. Clone or download this repository, then open `clips/land/`.
2. Run `python3 restore.py` to assemble and verify `Land-V11.zip`. Use `python3 restore.py --check` to verify the parts without writing the ZIP.
3. Extract the ZIP and open `Land_01.svg` through `Land_93.svg` in an SVG editor. Use `timing.json` for sample times and hold the final pose.

[Review record](REVIEW-RECORD.md) · [Right-facing base rig](https://github.com/IAFahim/Archer-char/tree/7d0b736efe844146385fe6528516792d2d146030/approved/right-profile/R22)

The ZIP contains the editable frames and timing only. Raw motion capture, authoring inputs, and other 2D views are not included.
