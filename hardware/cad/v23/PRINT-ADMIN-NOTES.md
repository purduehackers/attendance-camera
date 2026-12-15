# Attendance camera v23 — H2D Pro / PETG / 0.4 mm

Open the supplied H2D Pro 3MF files **as projects**, retaining their orientations and per-part settings. Select the actual PETG and installed build plate, then re-slice. The separate print ZIP contains geometry only; STLs do not carry support settings.

Starting process: 0.20 mm layers, four walls, six top/bottom layers, 30% gyroid. The two clamps and two shoes use six walls and 50% infill. Large parts use 10 mm outer brims; the electronics carrier, clamps and shoes use 5 mm brims. Brims improve bed adhesion and are separate from supports. Use millimetres and 100% scale.

Keep normal automatic supports enabled. The reviewed process uses snug supports, a 40° threshold, 0.20 mm top/bottom contact gaps, 0.35 mm XY gap and three top interface layers. **Only the main case uses “Don't support bridges.”** Its largest measured remaining unsupported bridge gap is 9.02 mm. The carrier's automatic and bridge supports remain enabled. These are H2D Pro measurements, not the Prusa Core ONE+ portal's quick-estimate settings.

| Part | Copies | Support extrusion |
|---|---:|---:|
| 01 Main case | 1 | 1.472 cm³ |
| 02 Glass-side sliding lid | 1 | 0 |
| 03 Pi/battery carrier | 1 | 0.117 cm³ |
| 04 Camera carrier | 1 | 1.780 cm³ |
| 05 Doorframe clamp | 2 | 0.513 cm³ combined |
| 06 Pressure shoe | 2 | 0 |
| 07 Camera block | 1 | 1.004 cm³ |

The case and lid each include black geometry plus two yellow logo bodies. Keep their bodies aligned using the multicolor 3MFs. Printing only the black host leaves the logo recesses empty. Print the case front/logo down and the lid outer/logo face down. Other STLs already have their checked print orientations; keep the camera carrier's long flat foot down. Do not auto-orient the carrier.

Only **01 Main case** changes from v22. The triangular roof opening is closed with a flush 4.7 mm roof and two 10 mm round driver ports. The hidden Pi-connector clearance and rear carrier removal path remain clear. External USB/Ethernet plugs now require withdrawal of the rear carrier; the internal power and camera connections remain unchanged. The two round holes preserve access for the camera-shelf screwdrivers.

The new case project is v23. Parts 02–07 reuse the checked v22 projects because their exported STL mesh payloads are identical; those filenames intentionally retain v22. All seven delivered projects match the current models. Keep the complete set together.

Fasteners remain matched to the Ktehloy kit: M2 L4 D3.2, M2.5 L4 D3.5, M3 L6 D5 and M5 L10 D7. Through insert pilots remain 2.9, 3.2, 4.7 and 6.6 mm respectively. Screw lengths, mounts, pads and straps are unchanged.

These are CAD and slicer checks, not physical print results. Actual-filament bridging, heat-set fit, warping and loaded retention remain untested. No printer job has been sent.
