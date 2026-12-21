# LAND · Kadamtala, right-facing

![Transparent one-shot landing preview](Land.gif)

[![Frames 012–023: original projected joints above the exact 2D GIF frame below](comparison/Frames-012-023.webp)](comparison/Frames-012-023.webp)

<details>
<summary>More matched comparison frames</summary>

[![Frames 000–011: original projected joints above the exact 2D GIF frame below](comparison/Frames-000-011.webp)](comparison/Frames-000-011.webp)

[![Frames 024–035: original projected joints above the exact 2D GIF frame below](comparison/Frames-024-035.webp)](comparison/Frames-024-035.webp)

[![Frames 036–047: original projected joints above the exact 2D GIF frame below](comparison/Frames-036-047.webp)](comparison/Frames-036-047.webp)

[![Frames 048–059: original projected joints above the exact 2D GIF frame below](comparison/Frames-048-059.webp)](comparison/Frames-048-059.webp)

[![Frames 060–071: original projected joints above the exact 2D GIF frame below](comparison/Frames-060-071.webp)](comparison/Frames-060-071.webp)

[![Frames 072–083: original projected joints above the exact 2D GIF frame below](comparison/Frames-072-083.webp)](comparison/Frames-072-083.webp)

[![Frames 084–092: original projected joints above the exact 2D GIF frame below](comparison/Frames-084-092.webp)](comparison/Frames-084-092.webp)

</details>

A single landing with **93 editable SVG frames** sampled at **30 Hz**. The GIF plays once for **3.10 seconds** and holds the final pose. This revision softens the near thumb crease and refines the trailing sandal roll while retaining the captured arm pose and toe anchor. It uses the default outfit and one right-facing view.

Each sheet pairs the original **projected 3D skeleton** on top with the corresponding 2D GIF frame below, at the same timestamp. The original capture is not a skinned mesh. A key labelled 000 is `Land_01.svg`.

1. Clone or download this repository, then open `clips/land/`.
2. Run `python3 restore.py` to assemble and verify `Land-V11.zip`, or add `--check` to verify without writing the ZIP. If you already have the original archive with that name, move it aside first.
3. Open the extracted SVGs in an SVG editor and use `timing.json` for playback.

[Review record](REVIEW-RECORD.md) · [Right-facing base rig](https://github.com/IAFahim/Archer-char/tree/7d0b736efe844146385fe6528516792d2d146030/approved/right-profile/R22)

The ZIP contains only the editable frames and timing. It does not include private capture files or other views.
