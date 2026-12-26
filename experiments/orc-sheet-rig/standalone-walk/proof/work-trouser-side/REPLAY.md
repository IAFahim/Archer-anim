# Replay the localized native SVG comparison

This is a software SVG rendering check, not an interactive browser test. Requirements: Git, Python with NumPy and Pillow, Node.js, librsvg and Cairo. Original public inputs are pinned to commit 12be040bb2091dc09a9b75d1e0586f77bd37a211. Use the exact committed corrected standalone-walk directory as the candidate.

From a fresh temporary directory:

1. Obtain the stock directory `experiments/orc-sheet-rig/standalone-walk` at that pinned commit, preserving all file bytes, and name its root `stock`. Copy the corrected directory to `candidate`.
2. Confirm both folders independently pass `sha256sum -c SHA256SUMS` and `python build_preview.py --check`.
3. Copy this proof folder's `sample.cjs`, `rig.json`, `samples.json`, and `native.py` into the temporary directory alongside stock and candidate. Run `node sample.cjs stock rig.json > samples.recomputed.json`; compare it to `samples.json` (the exact original 69-phase Node samples).
4. Run `python native.py .`. The generated `native/` contains the diagnostic receipts and paired renders. Compare these against the committed evidence. Different native rasterizer versions may affect pixel counts; the published receipt belongs to the actual renderer used in this run, not a cross-renderer guarantee.

The marker recolors only the original near-thigh skin fill. The diagnostic count uses a >20 channel difference and the inverse-affine local target region; it is not a physical area or the historic six-key conservative mask. The code does not change the shipped motion.
