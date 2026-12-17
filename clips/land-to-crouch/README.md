# LAND TO CROUCH · Kadamtala, right-facing

![Transparent one-shot land-to-crouch preview](Land-to-crouch.gif)

A grounded settle into a low crouch. The far foot stays in support while the near foot rolls and resets. Plays once in 3.00 seconds, then holds the final pose. There are 90 standalone layered SVGs at 1190 × 1418 with the original 30 Hz sample times and the default outfit.

### Download and edit

1. Clone the repository or download its ZIP and open `clips/land-to-crouch/`.
2. Run `python3 restore.py` to combine the numbered parts into `Land-to-crouch-R22.tar.xz`; it checks the archive against [SHA256SUMS](SHA256SUMS). Use `python3 restore.py --check` to verify the parts without writing an archive.
3. Extract the archive. Edit `Settle_01.svg` through `Settle_90.svg` in an SVG editor, keeping layer transforms, and use `timing.json` for the original sample times.

[Preview GIF](Land-to-crouch.gif) · [Five independent reviews](REVIEW-RECORD.md) · [Right-facing character rig](https://github.com/IAFahim/Archer-char/tree/7d0b736efe844146385fe6528516792d2d146030/approved/right-profile/R22)

The archive contains only the 90 SVGs and `timing.json`. No capture files, private artwork, alternate angles, or wardrobe-switching controls are included.
