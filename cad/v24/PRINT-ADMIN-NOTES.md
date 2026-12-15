# Attendance camera v24 — H2D Pro / PETG / 0.4 mm

**Open the H2D Pro 3MFs as projects** to retain the measured support reductions. Select the actual PETG and installed build plate, then re-slice. The print ZIP contains geometry; STLs do not carry support type, bridge exclusions or process settings. A Prusa Core ONE+ quick preview may therefore show additional tree supports.

Use 0.20 mm layers, four walls, six top/bottom layers and 30% gyroid. The two clamps and two shoes use six walls and 50% infill. Large parts use 10 mm outer brims; the electronics carrier, clamps and shoes use 5 mm brims. Use millimetres and 100% scale. Brims are bed-adhesion strips, separate from supports.

| Part | Copies | Support policy | Reviewed support |
|---|---:|---|---:|
| 01 Main case | 1 | Normal snug; don't support bridges | 1.472 cm³ |
| 02 Rear sliding lid | 1 | Normal auto; none generated | 0 |
| 03 Pi/battery carrier | 1 | Normal snug | 0.117 cm³ |
| 04 Camera carrier | 1 | **Normal snug; bridge supports ON** | 0.708 cm³ |
| 05 Doorframe clamp | 2 | **Normal snug; don't support bridges** | 0.431 cm³ combined |
| 06 Pressure shoe | 2 | Normal auto; none generated | 0 |
| 07 Camera block | 1 | **Tree auto, slim; bridge supports ON** | 0.656 cm³ |

Keep automatic supports enabled and **Support critical regions only OFF**. Use a 40° threshold, 0.20 mm top/bottom contact gaps, 0.35 mm XY gap and three top interface layers. The case retains its measured 9.02 mm maximum bridge gap and 10 mm configured limit. The clamps use an 8 mm configured limit, with an actual measured maximum gap of 2.4 mm across both placed copies. Do not treat the configured limit as a universal guarantee; the exported paths were reviewed. Keep the local supports at the insert bores, screw seats and lens opening.

All STLs already have their checked orientation. Keep the case front/logo down, lid outer/logo face down, camera carrier's long flat foot down, clamps on their broad C-shaped sides and camera block flat bottom down. Inverting the block increased supports substantially. Do not auto-orient the carrier or replace its normal supports with trees when reproducing these estimates.

The case and lid each contain a black host plus two yellow logo bodies. Keep those bodies aligned using the multicolor 3MFs. Printing only the black host leaves the inlay recesses empty.

Only parts 04 and 07 have changed geometry from v23. The clamp geometry, round bores, screw sizes, seat heights and all mount centers are unchanged. The M2/M2.5/M3/M5 through insert pilots remain 2.9 / 3.2 / 4.7 / 6.6 mm for the same Ktehloy kit. Parts 04/05/07 have new v24 slicer projects; other projects retain their earlier revision names because they are unchanged.

Hardware and assembly remain as in v23. Its clean top still has two driver ports; external Pi USB/Ethernet access requires withdrawing the rear carrier. Internal power and CSI routing are unchanged.

CAD and slicer checks passed. Physical fit, bridging quality with the actual PETG, warping and loaded retention remain untested. No print was sent.
