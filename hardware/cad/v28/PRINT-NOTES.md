# v28 print handoff

Use the full v28 set together. The upper hook attachment positions differ from v27.

| Plate | Contents | Printer | Orientation | Estimate | Support only |
|---|---|---|---|---|---|
| 00 | Fit coupon ×1 | A1 Mini | Flat | 0.55 h | 0.000 g |
| 01 | Chassis ×1 | H2D Pro | Upright, underside on bed | 11.33 h | 20.686 g |
| 02 | Black/yellow main cover ×1 | H2D Pro | Front/logo face down | 6.93 h | 0.619 g |
| 03 | Hooks ×2, already included | A1 Mini | Broad C-profile down | 7.74 h | 0.546 g |
| 04 | Pressure shoes ×2, already included | A1 Mini | Flat backs down | 0.36 h | 0.001 g |
| 05 | Camera cap ×1 | A1 Mini | Exterior/top face down | 0.80 h | 0.033 g |

Total generated supports: **21.885 g / 17.2398 cm³**. Total job material, excluding the optional coupon: approximately **563.6 g**. Figures are OrcaSlicer 2.5.3 estimates. Support figures exclude brims and the multicolor prime tower. Supports remain enabled. Most are under the four full-depth round magnet posts; smaller contacts serve local holes, vent ends and edge details.

## Backplate-down comparison

The integral camera housing extends 72.5 mm behind the backplate. Turning that face toward the bed puts the camera projection on the bed and suspends most of the backplate above it. The measured alternatives on the same final chassis geometry were:

| Trial | Time | Total material | Supports |
|---|---:|---:|---:|
| Upright, normal/snug | 11.35 h | 254.1 g | 20.69 g |
| Upright, organic trees | 12.93 h | 272.3 g | 39.41 g |
| Back-down, normal/snug | 13.50 h | 292.0 g | 64.77 g |

The supplied project retains upright/snug. Its re-exported estimate differs by about one minute from the comparison trial due to arrangement. The round posts requested in this revision cost more supports than the earlier angled magnet mounts. Printing directly on the backplate would require a separate camera housing and a new attachment joint; that split is not part of this revision. See `orientation-comparison.json` for the measured trial records.

## Settings

All parts: 0.4 mm nozzle, 0.20 mm layer height, 4 walls, 30% gyroid, 6 top/bottom layers. Hooks: **6 walls, 50% gyroid**. Normal/snug automatic supports, 45° threshold; 7 mm outer brim. Preserve 100% scale, millimetres and the supplied orientations.

H2D Pro: the existing Generic PETG baseline, 255 °C nozzle / 70 °C textured PEI bed / 12 mm³/s ceiling. A1 Mini: Bambu PETG Basic, 245 °C / 70 °C / 13 mm³/s, for the user's 0.4 mm E3D High Flow ObXidian hotend. This does not apply PETG-HF's higher advertised flow to PETG Basic. Choose the actual material and use the printer's calibrated flow/pressure settings; these profiles have not been physically calibrated to this spool.

## Fit and finish

M3 insert pilots remain **4.7 mm**. Pi M2.5 pilots remain **3.2 mm**, camera M2 pilots **2.9 mm**, and M5 knob pilots **6.6 mm**. The native cylindrical surfaces were measured as well as probing the clear bores. Do not scale the model or globally enlarge holes. The Pi and camera pilots remain through holes; hook M3 insert pockets are accessible before attaching the hooks.

The main magnetic cover has four pairs; the camera cap has two pairs. Both use nominal 10 × 3 mm discs in circular 10.4 mm diameter, 3.15 mm deep pockets. **Twelve discs total.** Main posts are 15 mm in diameter and run into the back wall. The coupon has 10.2 / 10.4 / 10.6 mm alternatives and a 4.7 mm bore. The supplied coupon project uses the A1 Mini; also print its STL with the H2D/material making the main pockets. A single coupon does not reproduce all horizontal holes or the full cover seam.

The front cover and camera cap print their visible faces against the plate. Keep the brim on the large parts, dry the PETG, prepare the textured PEI surface correctly, avoid drafts and let the bed cool before removal. Inspect flatness before bonding magnets. Rounded corners and chamfers help the geometry but do not guarantee freedom from warping.

The hooks still print with their C-shaped load path in the layer plane. Central frame-contact geometry is retained while exposed side edges are softened. Do not auto-orient them upright. Remove supports from hole mouths before inserting hardware, taking care to preserve the pilot diameters.

## Choosing files

The printer-specific 3MFs contain models, settings, material assignments, quantities and audited slices. Open them as projects and confirm the actual printer/material mapping before re-slicing. Do not send an H2D project to the A1 Mini.

The STL package is geometry only. For the main cover, prefer `multicolor/02-cover-black-yellow.3mf`. If importing individual cover/F1/F2 STLs, import them as parts of one object and preserve their shared coordinates; do not center the yellow pieces separately. The camera cap is a separate single-color print for the A1 Mini.

Only the seven black printed pieces and two yellow material regions are production geometry. Electronics, straps, magnets, screws, pads, doorframe/glass and the hidden USB-plug clearance reference in the CAD are not to be printed.

No print has been sent. Physical fit, magnet bonding/retention, clamp behavior, cable routing, operating temperature and live optical clearance remain bench checks.
