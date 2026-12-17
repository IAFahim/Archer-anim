# LAND · rear-foot replant review

Five fresh independent reviews passed the same correction (frame-manifest SHA-256 `4dbcb7219bfac20f1e6dfb5f8f221a8ff279d0f4520711f800b9398f65fb9afd`). Its verified archive and GIF are listed in [SHA256SUMS](SHA256SUMS). The earlier [LAND review record](https://github.com/IAFahim/Archer-anim/blob/0b4cb662a20d237d05a51abed3595b319b5d7b03/clips/land/REVIEW-RECORD.md) applies only to the previous version.

1. **PASS** (`archer_land_replant_review_1`): All 93 frames and viewport edges rendered at 300 px; high-resolution before/after and isolated foot checks at q9–20; near support held with natural far-foot occlusion.
2. **PASS** (`archer_land_replant_review_2`): All 93 rendered frames checked, zero opaque edge contact, 600 px signed support comparison, and unchanged artwork outside the far foot and lower calf.
3. **PASS** (`archer_land_replant_review_3`): All 93 frames rendered in order, 24 before/after crops at 600 px, consistent near support, connected far ankle, and matched editable layers and timing.
4. **PASS** (`archer_land_replant_review_4`): All 93 actual frames and viewport edges, then both feet isolated and composited at 600 px; confirmed smooth rear heel return and unchanged near-foot support.
5. **PASS** (`archer_land_replant_review_5`): All 93 actual frames reviewed, q9–20 compared at high resolution, both support heights and unchanged layers checked; verified editable archive contents and exact transparent one-shot playback.

In the 600 px comparison, the far sole traveled back 3 px from q14 to q16 instead of 13.5 px. Its contact heights and layer order are unchanged. Only `Land_11.svg`–`Land_16.svg` changed. The other 87 SVGs and the original 93 sample times are byte-identical.

These checks cover the default, right-facing LAND one-shot only. No capture, authoring inputs, other angle, or other motion is included.
