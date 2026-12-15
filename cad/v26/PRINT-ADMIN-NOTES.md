# v26 print instructions

## A1 Mini: all small black parts

Open the six `attendance-v26-…-A1-Mini.3mf` files **as projects**, keeping their orientations and settings. Plates 05 and 06 already contain two copies each. Use 100% scale and millimeters. The STL package is also included, but STL files cannot carry the camera-block support policy.

Material is **Bambu PETG Basic**, not PETG HF. Printer is **Bambu Lab A1 mini**, with **0.4 mm E3D High Flow ObXidian A1 hotend**. On the printer select **Hardened Steel / 0.4 mm** under nozzle maintenance settings, as E3D instructs. This physical nozzle selection is not set by importing a project.

| Setting | Prepared value |
|---|---|
| Layer height / first layer | 0.20 / 0.20 mm |
| Nozzle / textured PEI bed | 245 / 70 °C |
| Maximum volumetric speed | 13 mm³/s |
| Flow ratio | 0.94, official Bambu Basic starting value |
| Walls | 4; clamps and pressure shoes 6 |
| Infill | 30% gyroid; clamps and pressure shoes 50% |
| Top / bottom layers | 6 / 6 |
| Outer / inner wall speed | 60 / 100 mm/s |
| First layer / bridges | 25 / 25 mm/s |
| Outer brim | 5 mm, 0.15 mm gap |
| Supports | Normal automatic, snug; critical-only off |
| Support separation | 0.20 mm top/bottom; 0.35 mm XY |
| Elephant-foot compensation | 0.10 mm |

The conservative flow limit is Bambu's A1 Mini PETG Basic baseline. E3D's published 45 mm³/s figure is for tested PETG-HF and does not establish a safe maximum for Basic. These are custom conservative projects using official Bambu profiles, **not** the separately published E3D MakerWorld preset. Calibrate flow/dynamics for the installed hotend and this spool before increasing flow. Dry the material as needed and use a clean plate; brim and slower first layer help corner adhesion, but warping has not been physically tested.

04A prints broad front face down, with the cable channel open upward. 04B prints flat back down, with PCB standoffs upward. Leave the small hole supports in these projects; remove them carefully before installing inserts. Do not drill or scale all holes to compensate globally. The M3 pilots remain 4.7 mm; M2 camera pilots 2.9 mm, M2.5 Pi pilots 3.2 mm, M5 clamp pilots 6.6 mm.

07 has supports enabled but generates none in the checked slice. Preserve **partial counterbore bridging**, **bridge angle Auto**, **aligned seam** and its three local support blockers. The blockers are not printed and do not alter holes. Inspect the screw-well bridge finish after printing before assembly. A generic web STL preview can still show supports.

## H2D Pro: case and sliding lid with yellow logos

Use the two projects in the H2D-Pro ZIP. The case includes both front yellow inlays; the sliding glass-side lid includes both rear yellow inlays. Do not separate or auto-center their material bodies. These are the previously checked H2D Pro projects, unchanged, with their prior Generic PETG settings. Confirm the actual black and yellow filament profiles on that printer, then re-slice if changing them. The large case is 168×250.5×97.6 mm and does not fit an A1 Mini.

The H2D set contains only these two plates. The A1 Mini set contains all other parts. Neither package sends a job automatically.

## Hardware added by the split

Two M3×10 socket screws, two M3 flat washers, and two Ktehloy M3×L6×D5 heat-set inserts. These are the same types already used elsewhere. New totals: thirteen M3 inserts, eleven M3×10 screws, two M3×16 screws, thirteen M3 washers. Other hardware is unchanged. Install inserts in the empty plate before joining it to the spine.

Sources: [official Bambu Studio profiles](https://github.com/bambulab/BambuStudio/releases/tag/v02.09.01.70), [E3D A1 product and nozzle selection](https://e3d-online.com/products/high-flow-obxidian-a1), [E3D measured flow table](https://e3d-online.com/pages/bambu-lab-a1-support-obxidian-nozzle).
