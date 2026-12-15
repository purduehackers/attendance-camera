# v19 — Bambu H2D Pro / ordinary PETG / 0.4 mm

Use the seven v19 Bambu Studio projects. The case and electronics carrier are revised: Pi and battery assemble outside the case, then slide in together and fasten with two rear-facing M3 × 16 screws. The case has low support runners and receivers; the carrier is one part with a flat base and Pi mounting plate. Hardware counts are unchanged. Parts 05 and 06 each have two copies. Parts 01 and 02 each contain a black host plus two aligned yellow PETG logo bodies. Preserve each logo assembly's common origin; do not arrange its yellow pieces separately.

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
| 03 Electronics carrier | Flat bottom base down | Pi plate and fastening ears grow from the base. Upper Pi standoffs have 45° roots. Keep all four strap slots clear. |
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
| M2.5 Pi insert pilot | 4.0 mm, through 9.2 mm carrier standoff |
| M2 camera insert pilot | 3.2 mm, through 7.5 mm carrier standoff |
| M5 clamp insert pilot | 6.4 mm, through 12 mm jaw |

The two case M3 inserts install from the open rear; the four Pi M2.5 inserts install from the PCB-facing side of the carrier. Remaining entries retain their opposite-side access. All pilots remain through the local mount. M3 seats assume a 5.7 mm insert length for screw engagement; its actual outside diameter/model has not been supplied or validated. Do not use the old v15 M3 product recommendation for these larger pilots. M2.5, M2 and M5 use RX-M2.5x5.7, RX-M2x4 and RX-M5x9.5 respectively. See the hardware guide for counts and entry directions. There are no printed threads, PCB keeper or locating pins.

Clearances are design allowances, not guaranteed printer accuracy. The rear lid is captured by rails and a bottom stop; retention and PETG relaxation require physical checking. No top retaining screw or snap hook was added.

## Corners, cooling and bed adhesion

The front prints as one continuous bed-facing surface, with 18 mm exterior corner radii and a 3 mm perimeter chamfer. The perimeter expands at 45° above the bed-facing front; preserve this orientation. The rear lid is flat with rounded corners; glass-facing datums are coplanar. Internal rail and mount roots have 45° growth where practical. The camera block prints on its flat filled base with its curved cavity facing up. Its rear extension is 34 mm high, with the full-height knob clearances retained.

Use 10 mm outer brims on 01, 02, 04 and 07; 5 mm on 03, 05 and 06. Brim gap is 0.15 mm and elephant-foot compensation is 0.10 mm. Main housing footprint is 168 × 250.5 mm; all reviewed paths, including brims and prime towers, fit the shared 300 × 320 mm nozzle area.

The official Generic PETG H2DP starting profile uses 255°C nozzle, 70°C textured PEI bed and a 12 mm³/s volumetric limit. Outer walls are reduced to 60 mm/s, inner walls 100 mm/s, first layer 25 mm/s, first-layer infill 40 mm/s and bridges 25 mm/s. Auxiliary side cooling and active chamber heating are off; normal part/overhang cooling remains enabled. Match temperatures to the actual spool and calibrate flow/flow dynamics. Use dry PETG, a properly prepared plate, even cooling and no drafts; let the plate cool before removing large parts. These measures reduce lifting risk but do not establish flatness or physical print viability.

Supported parts use 40° threshold, snug normal supports, 0.20 mm top/bottom separation, 0.35 mm XY clearance and three top interface layers. Black/yellow assemblies have a small prime tower; confirm actual nozzle/material assignment in Studio. Do not send stale embedded G-code without re-slicing for the operator's configuration.

## Verification

Seven H2D Pro / PETG / 0.4 mm projects report no plate warnings. Estimated total: **35.08 hours / 785.1 g**. Support extrusion: **11.806 cm³**; carrier 03 and parts 02/05/06 generate none.

Current results are in `slicer-validation.json`, `validation.json`, `tool-access-validation.json` and `motion-validation.json`. Native checks include the loaded carrier and USB lead withdrawing through the rear, straight access to its two retaining screws, bench access to four Pi screws, and the remaining camera/clamp fastening order. Eleven mesh exports and all seven printer projects are checked for geometry and logo alignment.

Physical fit, warp, load, insert pullout, optics and full camera-ribbon routing remain untested. The approximately 290 mm camera ribbon has a provisional 70 mm connected service travel. Disconnect it before moving farther, and verify the real slack/connector route during assembly. No printer job was sent. Re-slice for the actual filament/nozzle/plate before printing.

Sources: [official Bambu Studio release](https://github.com/bambulab/BambuStudio/releases/tag/v02.09.01.70). Official profile hashes are recorded in `slicer/profile-sources.json`.
