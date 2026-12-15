# v18 — Bambu H2D Pro / ordinary PETG / 0.4 mm

Use the seven v18 Bambu Studio projects. This revision adds a 3 mm, 45° chamfer around the exterior front perimeter and 0.5 mm edge breaks on the side cutouts. The continuous triangular rails and filled camera base are retained. Two Pi-tray side screws are M3 × 16; the other nine M3 screws are M3 × 10. They contain nine installed assemblies: parts 05 and 06 each have two copies. Parts 01 and 02 each contain a black host plus two yellow logo bodies. There are thirteen installed material bodies from eleven unique STLs. Import each three-part logo assembly as one object, preserving its common origin; do not arrange its yellow pieces separately. Yellow is PETG as well. No coupons or reference hardware are printable parts.

## Form settings

| Field | Value |
| --- | --- |
| Material / main color | PETG / black |
| Logo color | Yellow PETG, both logo bodies on each of 01 and 02 |
| Layer height | 0.20 mm |
| Infill | 30% gyroid; 50% for clamps 05 and shoes 06 |
| Walls | 4; 6 for clamps 05 and shoes 06 |
| Top/bottom layers | 6 / 6 |
| Supports | Part-specific: automatic snug supports on 01, 04 and 07; off on 02, 03, 05 and 06 |
| Units / scale | Millimetres / 100% |
| Printer / nozzle | Bambu H2D Pro / 0.4 mm standard-volume |

Operator note: Use the supplied orientations and two-color assemblies. Keep the yellow logo bodies aligned with their black hosts; the first four 0.20 mm layers fill the logo pockets. Use 30%/4 walls by default and 50%/6 walls on both clamps and both shoes. Remove local supports and brims before assembly. Keep all insert holes through and the sliding faces clean. Calibrate actual PETG, confirm black/yellow nozzle assignment and plate, review the preview, and re-slice before printing.

## Orientation and supports

| Part | Bed face | Support treatment |
| --- | --- | --- |
| 01 Integral front case | Broad front/logo face down | Local supports remain at openings and small internal overhangs; the large rear ceiling is removed. Remove through the open rear, step openings and bottom access. |
| 02 Glass-side lid | Exterior/logo face down | No generated supports. Matching continuous 45° tongues grow from the bed-facing surface and follow the rounded top. |
| 03 Pi tray | Broad, flat rear frame down | No generated supports. PCB standoffs and side screw ears grow upward; no floating tray slab. |
| 04 Camera carrier | X side down | Snug supports under shelves/backplate details. Clear pilot bores and the ribbon groove. |
| 05 Clamps, two | Broad side down | No supports; small horizontal hole roofs bridge. The load path stays in the layer plane. |
| 06 Shoes, two | Pad face down | No supports. Clear the metal-stud seat. |
| 07 Camera block | Flat filled base down, curved cavity up | Small local supports at lens/screw access features. Remove through the open cavity, lens mouth and driver holes. |

The logos are solid yellow volumes, not unsupported empty recesses and not paint-only markings. Use both logo bodies with each host. Do not independently re-center or auto-orient their STLs. The editable source 3MFs in `multicolor/` preserve this alignment; the printer-specific projects additionally contain process settings and slicing previews.

## Fit and heat-set holes

| Interface | Nominal CAD geometry |
| --- | --- |
| Housing front / rear lid | 4 mm / 4 mm |
| Front exterior perimeter chamfer | 3 mm at 45° |
| Exposed side-cutout edge breaks | 0.5 mm at 45° |
| Rear mating rail surfaces | 45°, 0.30 mm normal clearance |
| Camera bottom flange | 0.30 mm perimeter clearance |
| M3 heat-set pilot | 4.7 mm, through; user-specified |
| M2.5 Pi insert pilot | 4.0 mm, through 9.2 mm tray standoff |
| M2 camera insert pilot | 3.2 mm, through 7.5 mm carrier standoff |
| M5 clamp insert pilot | 6.4 mm, through 12 mm jaw |

All inserts install from the side opposite the screw. M3 seats assume a 5.7 mm insert length for screw engagement; its actual outside diameter/model has not been supplied or validated. Do not use the old v15 M3 product recommendation for these larger pilots. M2.5, M2 and M5 use RX-M2.5x5.7, RX-M2x4 and RX-M5x9.5 respectively. See the hardware guide for counts and entry directions. There are no printed threads, PCB keeper or locating pins.

Clearances are design allowances, not guaranteed printer accuracy. The rear lid is captured by rails and a bottom stop; retention and PETG relaxation require physical checking. No top retaining screw or snap hook was added.

## Corners, cooling and bed adhesion

The front prints as one continuous bed-facing surface, with 18 mm exterior corner radii and a 3 mm perimeter chamfer. The perimeter expands at 45° above the bed-facing front; preserve this orientation. The rear lid is flat with rounded corners; glass-facing datums are coplanar. Internal rail and mount roots have 45° growth where practical. The camera block prints on its flat filled base with its curved cavity facing up. Its rear extension is 34 mm high, with the full-height knob clearances retained.

Use 10 mm outer brims on 01, 02, 04 and 07; 5 mm on 03, 05 and 06. Brim gap is 0.15 mm and elephant-foot compensation is 0.10 mm. Main housing footprint is 168 × 250.5 mm; all reviewed paths, including brims and prime towers, fit the shared 300 × 320 mm nozzle area.

The official Generic PETG H2DP starting profile uses 255°C nozzle, 70°C textured PEI bed and a 12 mm³/s volumetric limit. Outer walls are reduced to 60 mm/s, inner walls 100 mm/s, first layer 25 mm/s, first-layer infill 40 mm/s and bridges 25 mm/s. Auxiliary side cooling and active chamber heating are off; normal part/overhang cooling remains enabled. Match temperatures to the actual spool and calibrate flow/flow dynamics. Use dry PETG, a properly prepared plate, even cooling and no drafts; let the plate cool before removing large parts. These measures reduce lifting risk but do not establish flatness or physical print viability.

Supported parts use 40° threshold, snug normal supports, 0.20 mm top/bottom separation, 0.35 mm XY clearance and three top interface layers. Black/yellow assemblies have a small prime tower; confirm actual nozzle/material assignment in Studio. Do not send stale embedded G-code without re-slicing for the operator's configuration.

## Verification

Bambu Studio 02.09.01.70, official H2D Pro 0.4 mm / Generic PETG profiles: seven projects, nine assemblies, zero plate warnings. Estimated total **33.55 hours / 760.5 g**. Actual sliced support extrusion decreased from v15's 107.387 cm³ to **12.860 cm³ (88.0% less)**. This compares the delivered sets with their different geometry, color and infill settings; it is not a controlled material test. Toolpath previews and resolved settings are included.

Eleven CAD service motions and all insert/installation corridors pass. Printing, warping, insert installation/pullout, clamp loads, friction retention, optics and full CSI connector routing have not been physically tested. The unit must come off the glass for rear battery/Pi servicing. No print was sent.

Sources: [official Bambu Studio release](https://github.com/bambulab/BambuStudio/releases/tag/v02.09.01.70), [H2D Pro 0.4 profile](https://github.com/bambulab/BambuStudio/blob/v02.09.01.70/resources/profiles/BBL/machine/Bambu%20Lab%20H2D%20Pro%200.4%20nozzle.json), [PETG profile](https://github.com/bambulab/BambuStudio/blob/v02.09.01.70/resources/profiles/BBL/filament/Generic%20PETG%20%40BBL%20H2DP.json), [ruthex RX dimensions](https://www.igo3d.com/mediafiles/Sonstiges/Ruthex/ruthex_Datenblatt_RX-Serie.pdf). Source-profile hashes are in `slicer/profile-sources.json`.
