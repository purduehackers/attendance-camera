# v29 print handoff

**Latest A1 handoff:** use [the grouped A1 Mini Speed project](slicer/A1-Speed/README.md) for Ray's tuned Bambu PETG Basic / ObXidian settings and two combined plates. Its estimates supersede the individual A1 baseline entries below. The H2D projects below remain unchanged.

The case now prints flat on its back with the camera pod removed. The magnet posts connect to the backplate and side walls and rise vertically from the bed. The pod prints separately, then attaches with two concealed M3 × 10 screws. Keep the supplied orientations.

| Plate | Contents | Printer | Orientation | Estimate | Support only |
|---|---|---|---|---|---|
| 00 | Fit coupon ×1 | A1 Mini | Flat | 0.55 h | 0.000 g |
| 01 | Chassis ×1 | H2D Pro | Backplate directly on bed | 8.94 h | 0.216 g |
| 02 | Black/yellow main cover ×1 | H2D Pro | Exterior/logo face down | 6.93 h | 0.619 g |
| 03 | Hooks ×2, already included | A1 Mini | Broad C-profile down | 7.74 h | 0.546 g |
| 04 | Pressure shoes ×2, already included | A1 Mini | Flat backs down | 0.36 h | 0.001 g |
| 05 | Camera cap ×1 | A1 Mini | Exterior/top face down | 0.77 h | 0.032 g |
| 06 | Camera pod ×1 | A1 Mini | Flat base down, open side up | 2.32 h | 0.258 g |

Total generated supports: **1.672 g / 1.3272 cm³**, down **92.4%** from v28's 21.885 g. Total job material excluding the optional coupon is approximately **547.9 g**. Figures are OrcaSlicer 2.5.3 estimates; support amounts exclude brims and the multicolor prime tower. Supports remain enabled in all seven projects, with no support blockers.

The case alone uses **0.216 g** of supports, versus **20.686 g** for the former integral upright case. Adding the new pod gives **0.474 g**, a **97.7%** reduction for the equivalent case-and-camera housing. Actual support extrusion was checked around all four case magnet posts: **zero segments**. The backplate has about **31,514 mm²** of direct bed contact, 96.8% of its bounding rectangle, and the case prints only **42 mm** high. The small remaining supports serve local openings and edge details; round screw/insert bores have not been changed into teardrops or enlarged.

## Settings

All parts: **0.4 mm nozzle, 0.20 mm layers, 4 walls, 30% gyroid, 6 top/bottom layers**. Hooks: **6 walls, 50% gyroid**. Automatic normal/snug supports, 45° threshold, short bridges up to 8 mm exempted, 7 mm outer brim. Preserve 100% scale and millimetres.

H2D Pro: the existing Generic PETG baseline, **255 °C nozzle / 70 °C textured PEI bed / 12 mm³/s ceiling**. A1 Mini: Bambu PETG Basic, **245 °C / 70 °C / 13 mm³/s**, for the user's 0.4 mm E3D High Flow ObXidian. The higher PETG-HF flow figure is not applied to PETG Basic. Confirm the actual material and calibrated flow/pressure settings; the supplied settings have not been physically calibrated to this spool.

## Part-specific fit and finish

The chassis and main cover are wider than the A1 Mini bed, so use the H2D Pro for plates 01 and 02. Plate 02 contains the aligned black cover and both yellow logo regions. Use the A1 Mini for plates 00 and 03–06. Two hooks and two shoes are already included on their respective plates; do not duplicate them.

The chassis must stay backplate-down. Its former raised rear mounting pads are now part of a continuous 3.5 mm backplate, and the camera pod is separate, so neither suspends the case above the bed. The camera pod goes base-down, not on its protruding locating register. Its cap prints exterior-down. The pod's entire mating end is flat and square against the case, with no rounded corner gap. Clear local support from the two horizontal M3 pilot entrances and the register without changing their dimensions.

M3 insert pilots remain **4.7 mm**, Pi M2.5 pilots **3.2 mm**, camera M2 pilots **2.9 mm**, and M5 knob pilots **6.6 mm**. Native cylindrical surfaces and clear bores were checked. Do not scale the model or globally enlarge holes. Pi/camera pilots remain through holes; hook and pod M3 pockets are accessible before assembly. The two new pod screws use M3 L6 D5 inserts. Total M3 × 10 screws and M3 inserts: **six each**.

Main-cover magnets use four pairs; the camera cap uses two pairs. Both use nominal **10 × 3 mm** discs in **10.4 mm diameter × 3.15 mm deep** pockets, **twelve discs total**. Main posts are 15 mm in diameter with full-depth solid connections to the side walls. The coupon has 10.2 / 10.4 / 10.6 mm alternatives and a 4.7 mm bore. Its supplied project is for the A1 Mini; print the coupon STL on the H2D/material making the main pockets as well. A coupon does not reproduce all horizontal holes or the full-size cover seam.

Keep the brim on the large plates, dry the PETG, prepare the textured PEI surface, avoid drafts and let the plate cool before removal. Inspect flatness before bonding magnets. The large flat back gives direct bed support but still needs good adhesion; rounded corners and chamfers do not guarantee a warp-free print. Both cover exteriors receive the build plate's surface texture.

The hooks retain their C-shaped load path in the layer plane. The central frame-contact profile is unchanged; exposed side edges remain softened. Do not auto-orient the hooks upright. Use the v29 chassis, camera pod and shorter cap together. The v28 main cover, hooks and shoes are geometrically unchanged and reusable.

## Choosing files

The printer-specific 3MFs contain models, settings, material assignments, quantities and audited slices. Open them as projects and confirm the actual printer/material mapping before re-slicing. These are isolated CLI-generated projects; no print was submitted and the user's open calibration project was not modified.

The STL ZIP contains geometry only: eight installed black pieces, two yellow material regions and one optional coupon. For the main cover, prefer `multicolor/02-cover-black-yellow.3mf`. If importing the cover/F1/F2 STLs separately, import them as parts of one object and preserve shared coordinates; do not independently center the yellow regions. The camera cap and pod are separate single-color parts.

Electronics, straps, magnets, screws, pads, frame/glass and the hidden USB plug clearance reference in the editable CAD are not print geometry. Physical fit, magnet bonding/retention, loaded clamp behavior, cable routing, operating temperature and the installed camera image remain bench checks. See `ASSEMBLY.md` in the ZIP for the build sequence.
