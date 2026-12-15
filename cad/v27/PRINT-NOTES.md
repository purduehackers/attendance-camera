# v27 print handoff

Use this complete v27 set together. The previous v26 clamp attachment positions and separate camera parts do not match this chassis.

| Plate | Contents and quantity | Printer / material | Orientation | Estimated time | Support only |
|---|---|---|---|---|---|
| 00 | One optional fit coupon | A1 Mini / Bambu PETG Basic | Flat | 0.55 h | 0 g |
| 01 | One chassis | H2D Pro / Generic PETG baseline | Upright, camera floor on bed | 10.34 h | 1.47 g |
| 02 | One cover with two yellow logo regions | H2D Pro / black + yellow PETG | Logo/front face on bed | 8.48 h | 0.72 g |
| 03 | Two clamps, both already included | A1 Mini / Bambu PETG Basic | Broad C-profile on bed | 7.77 h | 0.55 g |
| 04 | Two pressure shoes, both already included | A1 Mini / Bambu PETG Basic | Flat backs on bed | 0.37 h | 0 g |

These are OrcaSlicer 2.5.3 estimates, not measured print times. Total support is **2.1584 cm³ / 2.7324 g**, excluding brims and the multicolor prime tower. Total model/job material excluding the optional coupon is about 534 g. Support is enabled; the files do not disguise unsupported features by turning it off. The small remaining supports serve local holes, vent ends, and curved corners. Remove them before installing hardware.

## Common settings

0.4 mm nozzle; 0.20 mm layers; 4 walls; 30% gyroid; 6 top and bottom layers. Clamps use **6 walls and 50% gyroid**. Normal/snug automatic supports, 45° threshold, short bridges allowed, 7 mm outer brim. Keep 100% scale, millimetres, and the supplied orientations. No global hole or contour expansion is applied.

The A1 Mini projects use the conservative Bambu PETG Basic baseline: 245 °C nozzle, 70 °C textured PEI bed, 13 mm³/s volumetric ceiling. They are intended for the user's 0.4 mm E3D High Flow ObXidian hotend; the high-flow PETG-HF advertising figure is not applied to PETG Basic. The H2D Pro baseline is 255 °C / 70 °C and 12 mm³/s for Generic PETG. Select the actual loaded PETG product and perform its flow/pressure calibration before printing. Neither profile is a measured calibration of this particular machine/spool.

## Fit and warping

Print the coupon before the large parts. Its three pockets are 10.2, 10.4, and 10.6 mm diameter, 3.15 mm deep; the separate bore is 4.7 mm. The design uses **10.4 mm magnet pockets** for nominal 10 × 3 mm discs. The supplied coupon project is for the A1 Mini. Also print the coupon STL with the H2D/material actually making the magnet pockets; an A1 coupon alone cannot establish that machine's fit. It does not reproduce every horizontal hole or the full cover perimeter.

Keep the brims on the large flat front and the chassis floor. Use a clean, correctly prepared textured PEI plate, dry PETG and stable airflow; let the bed cool before removal. Check that the cover is flat before bonding magnets. The shared rounded corners and local internal ramps reduce abrupt geometry, but PETG shrinkage and corner lift still require a real print check.

M3 heat-set pilots remain **4.7 mm**. Pi M2.5 pilots are **3.2 mm**; camera M2 pilots **2.9 mm**; existing M5 clamp pilots **6.6 mm**. Pi and camera pilots go through their supports. The clamp M3 pockets are blind, 8 mm deep, accessible before the clamp is attached. Do not drill all holes oversize or scale the model to address one fit.

## STL versus 3MF

STLs contain geometry only. The printer-specific 3MFs contain the models, quantities, orientation, material assignments, settings, and the audited slice. Open them as projects and confirm the actual printer/material mapping before re-slicing. They are not interchangeable between A1 Mini and H2D Pro.

For the cover, use `multicolor/02-cover-black-yellow.3mf` or the H2D project. If importing individual cover and F1/F2 STLs, load all three as **parts of one object while preserving their shared coordinates**. Do not auto-center the yellow parts separately. One logo should appear centered on the front. Reference electronics, magnets, screws, the doorframe and glass in the CAD assembly are not printable parts.
