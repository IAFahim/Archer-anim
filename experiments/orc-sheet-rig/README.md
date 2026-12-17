# Orc: editable SVG walk study

**Latest draft:** [Modular matte wardrobe and editable SVGs](modular/). Download the new offline player to change hair or clothes while the same walk plays. The GIF below is from the original study, not a wardrobe preview.

This experimental rig is separate from the Archer animation library. It is one right-facing, in-place walk, not a pixel-identical reconstruction or a production character rig.

![Orc SVG walk preview](orc-walk.gif)

- [Editable SVG parts](parts/): 13 body pieces and one optional prop.
- [Pivot and assembly map](pivots.json): attachment points, parents and part checksums. The shoulder-blade guide follows the torso.
- [Offline interactive preview](index.html): download, then open locally to play or scrub the 32 poses. Toggle the prop or pivots, or load an edited part for preview.
- [Assembled contact pose](orc-rig.svg): the complete editable SVG in one file. The loop above is 32 frames and 1.06 seconds.

The offline player evaluates the labeled joints between keys at the display refresh rate. The GIF above is a fixed preview. Each piece follows its attachment points and retains thickness perpendicular to its bone. The source sheet is not included. Its pose order and timing were inferred; crossing-foot silhouettes are still approximate. No FBX or audio is used.
