# Attendance camera v25 — H2D Pro / PETG / 0.4 mm

**Open the H2D Pro files as projects, retaining their process settings and support blockers.** Select the actual PETG and installed build plate, then re-slice. The camera-block project generates no supports with the supplied settings. STL uploads to the Prusa quick preview do not carry those settings and can show screw-well supports again.

Use 0.20 mm layers, four walls, six top/bottom layers and 30% gyroid. The two clamps and two shoes use six walls and 50% infill. Large parts use 10 mm outer brims; the electronics carrier, clamps and shoes use 5 mm brims. Use millimetres and 100% scale. Brims remain for bed adhesion; they are separate from supports.

| Part | Copies | Support policy | Reviewed support |
|---|---:|---|---:|
| 01 Main case | 1 | Normal snug; don't support bridges | 1.472 cm³ |
| 02 Rear sliding lid | 1 | Normal auto; none generated | 0 |
| 03 Pi/battery carrier | 1 | Normal snug | 0.117 cm³ |
| 04 Camera carrier | 1 | Normal snug; bridge supports ON | 0.708 cm³ |
| 05 Doorframe clamp | 2 | Normal snug; don't support bridges | 0.431 cm³ combined |
| 06 Pressure shoe | 2 | Normal auto; none generated | 0 |
| 07 Camera block | 1 | Normal auto, partial counterbore bridging and three local blockers | **0** |

For part 07 retain **Bridge counterbore holes = Partially bridged**, **Don't support bridges = ON**, **Max bridge length = 8 mm**, **Bridge direction = Auto (0°)**, **Seam position = Aligned**, and the three supplied support-blocker regions. Keep **Support critical regions only OFF**. These small regions are process settings, not extra printed parts. Do not turn on sacrificial layers: the shaft holes remain open in the reviewed paths. The longest measured counterbore bridge gap is approximately 6.85 mm.

Automatic supports stay enabled on all projects. Keep the supplied orientation; the camera block's broad flat underside stays on the bed with its cavity upward. All four side orientations increased support substantially. The recessed 45° lens bevel removes the former support ring without changing the outer mouth diameter. Keep the project at 0.20 mm layers when using the checked bridge regions; changes to layer heights or geometry require rechecking them.

Other support settings remain a 40° threshold, 0.20 mm top/bottom gaps, 0.35 mm XY gap and three top interface layers. Case and clamp bridge policies remain as reviewed in v24; keep local supports on the carrier and clamps.

The case and lid each contain a black host plus two yellow logo bodies. Keep them aligned using their multicolor 3MFs. All STLs already have their checked print orientation. Parts 01–06 retain their earlier revision filenames because they are unchanged. Only the camera-block geometry and its profile are new in v25.

Hardware is unchanged: M2/M2.5/M3/M5 insert pilots remain 2.9 / 3.2 / 4.7 / 6.6 mm. The camera block retains its 8 mm screw-access wells, 3.6 mm shaft holes and original flat seats; the mating heat-set inserts remain in the unchanged carrier. No new hardware or drilling is required by the design.

CAD and toolpath checks passed. Actual PETG bridge quality, hole fit, screw-seat flatness, warping and loaded retention still require a physical print check. No print job was sent. The existing hardware and assembly sequence remain applicable.
