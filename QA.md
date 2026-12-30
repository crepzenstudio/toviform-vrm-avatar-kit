# Validation scope — ToviForm Base 01 v1.0

- Three actual VRM 0.x models (Base, Artist and Host); each has 21 weighted humanoid bones, 37 primitive morph targets, 13 mapped expression groups. Validation and re-import reports under qa/.
- All three: 25 expression clearance conditions and 10 sampled pose conditions passed. This is not exhaustive collision verification or live tracking.
- Artist → Host: 23 unchanged identity meshes (face/hair including morphs), 21 exact bone rest transforms.
- Release model metadata includes author, Everyone, commercial use allowed, Other license link, and sexual/violent use restrictions. The VRM binary geometry buffer was unchanged from the reviewed renders. Editable .blend files reopened in a fresh Blender process without linked files, scripts or external references.
- The public source rebuilt Host from the recipe. Counts, expression groups and the 23 identity meshes/21 rest bones agreed. Whole-file hash and raw geometry stream hash are not guaranteed byte-for-byte identical.
- The Blender add-on presents a license warning for any unrecognized custom license URL. Review LICENSE.md and confirm for this kit; the headless test used its official confirmation flag, scoped to these authored files.
- Blender 4.3.2, VRM Add-on for Blender v4.10.8. Warudo, live camera tracking and microphone-driven lip sync remain untested for these models.
