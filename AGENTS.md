# Project instructions

## Scope and source of truth

This is a mechanical CAD project for Waveshare ESP32-P4-WIFI6-Touch-LCD-7B. Work in millimetres. Communicate with the maintainer in Chinese unless asked otherwise. Read `README.md`, `output/current/README.md` and `docs/DEVELOPMENT.md` before changing geometry.

Editable source is `cad/`; `output/current/` is the sole current deliverable. Update existing files in place. Do not add numbered model generations, parallel design folders, backup models or multiple archives. Git history records past changes. Preserve local manufacturer files unchanged.

`parameters.json` records dimensions, but several features are defined directly in Python. Inspect the geometry before assuming that editing JSON changes the model. Preview images must be rendered from actual solids; concept illustrations cannot establish fit or printability.

## Accepted constraints

- Four printed pieces: one screen shell, one speaker pod, one desk stand, and one flush wall-mount backplate (`wall_mount`). Each is a single solid. Do not split the stand upright from its flat plinth. Desk stand and wall mount share the reversed lower gravity-hook row.
- Main shell: sides and rear integrated, open front, stepped flush glass seat. No separate front bezel. Keep the long dimension unchanged and use the smaller STEP glass outlines (front 164.28 × 99.17; rear 163.88 × 98.77). The maintainer has physically confirmed the current glass fit; preserve it. Retain local touch/LCD FPC seat reliefs: both must open through the screen face. Do not restore the LCD chamfer roof or a front crossbar; static installed-FPC clearance alone does not prove the ribbon can enter. Do not exclude FPC geometry from clearance checks or widen the entire shell to accommodate the loops. Non-functional rear floor areas are recessed from 3.6 mm down to 1.2 mm solid skin (keeping 3.6 mm around all four gravity-hook pads, screw bosses, mic holes, plug recess + 1.5 mm land, and wire channel), reinforced by 6.2 mm deep internal T-section ribs (Z=15.8..22.0) and corner boss gussets; side/bottom walls below the confirmed glass seat thin to 2.0 mm (top wall 2.235 mm) via a >=48° self-supporting inward chamfer.
- Screen installation: switch/USB (+X) side first at an angle, then button (-X) side. Original four M2.5 × 8 mm screws, no insert nuts or extra fastener system.
- Keep power, switch, buttons, TF access and both full microphone rays clear. Camera accommodation is a centred 10 mm wide, shallow front-open slot in the top rim with rounded rear corners, 10 mm deep, retaining 12 mm of rear wall depth. Do not derive notch depth from the old rearward ribbon hole or retain that separate hole. Keep the front entry open and the rear wall continuous. Over the slot sits a narrowed arched hood sized from physical prototype photo feedback (~8.5 × 8.5 mm camera head): 8 mm high, 14 mm wide, 2 mm uniform walls (3 mm outer / 1 mm inner top rounds; 10 × 6 × 12 mm cavity flush with the 10 mm slot). Its arch spans the front 12 mm of the top edge only and a ~51° rear flank slopes smoothly back to Z=22 mm so the hood prints support-free without floating islands. Do not shorten the hood without giving it another support-free route to the rim. No separate camera mount is included.
- Speaker nominal: 99.5 × 44.5 × 20.8 mm; maximum 100 × 45 × 21.1 mm. Open pod with outward grille, frame supports and simple internal clips, no separate lid. Optional thin tape touches the frame only.
- Speaker lead passes through the centred shell opening and is concealed by the mounted pod. No ties or unnecessary side openings.
- The speaker plug recess must end at Y=48.45, leaving a full 1.5 mm solid land before the inner wall at Y=49.95. Do not merely trim it flush to the wall. Preserve the land and full-height sidewall check.
- Retain the board-side speaker plug recess and interior channel to the centred outlet. The mating plug allowance is provisional; do not claim it was measured from the vendor model.
- Expansion interface: gravity hooks, 8 mm travel, 125 mm horizontal pitch. Upper row hangs modules downward; lower row is reversed so the screen moves downward onto a fixed base. No independent latch, sliding key, pin or anti-lift lock.
- Hooks must constrain installed axial play, not merely block a distant pull-out test. The tight trial fit uses 0.06 mm nominal total normal play and a module mating plane at Z=22.03 mm, leaving a 0.03 mm nominal face gap. Keep receiver dimensions and the 8 mm travel unchanged. Check both directions on all four real joints and rigid fore/aft rocking of each whole module at five sampled normal offsets. The sampled rocking limit is 0.30 degrees; these are CAD checks, not measured print fit or elastic simulation.
- Installed stand and wall mount must cover complete lower mounting apertures, including the existing 1 mm coverage-margin checks, and leave the full microphone rays clear.
- Stand: one-piece diamond upright with a flat rounded rectangular plinth. No large central triangle, X-shaped tabletop footprint or added waterdrop holes.
- Wall mount: one-piece 10 mm flush backplate (`wall_mount.py`, 152 × 88 mm) using the reversed lower gravity hooks + broad upper support face, four symmetric 90 × 60 mm M4 countersunk/counterbored wall screw holes, a 7.8 mm deep front-facing open cable channel with a +X (front-left USB side) transition guide for right-angle USB-C leads, and a centred 24 × 7.8 mm bottom cable pass-through exit. Prints flat on its wall face with hooks pointing straight up, support-free.
- Preserve support-free print orientations. Avoid new suspended islands, long bridges or abrupt cantilevers. Do not add parts solely to make printing possible. Disabling slicer supports alone does not prove support-free geometry.

These describe the accepted design; later explicit user instructions can change them.

## Files and coordinates

`build_design.py` builds the shell and pod and exports all models. `stand.py` defines the stand and transforms. `wall_mount.py` defines the flush wall-mount backplate and transforms. `interface.py` defines receivers, hooks and the blank adapter. `fit_reference.py` defines the vendor frame shift while retaining all original FPC geometry. `verify_design.py` checks discrete CAD assembly positions and real joint play. `check_printability.py` audits module layers. `check_slice.py` performs optional real Bambu slicing in an isolated temporary configuration. `render_design.py` renders actual CAD. `prepare_release.py` and `check_release.py` prepare checksums and validate release evidence.

Engineering coordinates use +Y up and +Z toward the rear. STEP uses assembly coordinates; STL uses printing coordinates with minimum Z at zero. `screen_geometry.py` defines the stepped glass and local FPC reliefs. Use the existing transforms; do not hand-position previews or change only one export. `render_assembly.py` renders the three illustrated installation sheets; the speaker is explicitly labelled as a nominal-size envelope. Keep wiring before screen insertion in the written and illustrated installation order.

## Verification

Use Python 3.12 in a virtual environment with `cad/requirements.txt`. Basic construction needs no manufacturer reference:

```sh
python cad/build_design.py
python cad/check_printability.py
```

Geometry changes affecting the assembled device also require the exact manufacturer reference described in `docs/DEVELOPMENT.md`, then:

```sh
python cad/analyze_board.py
python cad/verify_design.py
python cad/check_slice.py
python cad/render_design.py
python cad/render_assembly.py
python cad/prepare_release.py --manifest-only
python cad/check_release.py
```

Bambu checks require the documented macOS app/profile; never overwrite user settings. Rendering needs a CJK font and VTK/OpenGL. If an optional dependency or vendor file is unavailable, report the missing check. Do not fabricate passes, attach old success reports to new geometry or relax checks to force a release.

Require valid single solids and watertight connected meshes for all three parts. Preserve gravity seating, pull-out blocking, acoustic clearance, hidden wiring, aperture coverage and installation motions. Fit checks sample discrete positions; do not claim continuous sweep or strength simulation.

After geometry changes regenerate affected STL, STEP, previews and evidence together. Changed STL requires new slice evidence. Do not describe CAD, layer audits or slicing as physical validation. Physical prototype feedback identified an oversized short opening, FPC pressure and loose hooks; the maintainer now confirms the glass fit. Camera feedback also identified an obstructing top crossbar. The open LCD FPC entry, camera notch and other unconfirmed corrections await a physical recheck. Local work refreshes the manifest only; the GitHub release workflow builds and publishes individual model files after checks pass. See the release procedure in `docs/DEVELOPMENT.md`.

## Publication hygiene

Original code, models, X2D `.3mf` print projects and documentation use unrestricted MIT (`LICENSE` has no personal author restriction). Follow `THIRD_PARTY_NOTICES.md`: do not publish vendor STEP/DWG/PDF, BREP cache, the speaker reference image, environment files, credentials, personal absolute paths or standalone raw `.gcode` files. Respect `.gitignore` and the release allowlist. Preserve original third-party files locally.

Use relative repository links. Keep download links, archive contents and hashes consistent. Publication and messaging actions require the user's authorization; this file grants no standing permission to publish future changes.

Release filenames are `shell`, `speaker`, `stand` and `wall_mount` in STL/STEP, the four Bambu Lab X2D `.3mf` kits in `output/current/3MF/`, plus `assembly.step`, `expansion_adapter.step` and `SHA256SUMS.txt`. Do not add DLC/numeric part prefixes or a custom ZIP. Every pushed tag triggers model construction and publication; the Release title is exactly the tag name.

Open CASCADE triangulation differs across platforms. CI compares all six rebuilt STEP solids with the committed models: equal solid counts, bounds within 0.000001 mm, volume difference and each directional Boolean difference within 0.0001 mm³. Release STL must retain the exact committed bytes used for slice evidence; STEP comes from the successful rebuild.
