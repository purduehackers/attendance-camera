# Attendance camera v22 — H2D Pro / PETG / 0.4 mm

**Open the supplied H2D Pro 3MF files as projects to retain orientations and per-part settings.** Select the actual PETG and installed build plate, then re-slice. The separate print ZIP contains geometry only. Importing an STL does not import its support settings.

Starting process: 0.20 mm layers, four walls, six top/bottom layers, 30% gyroid. The two clamps and two shoes use six walls and 50% infill. Large parts use 10 mm outer brims; the electronics carrier, clamps and shoes use 5 mm brims. Brims are bed-adhesion strips, separate from supports. Scale 100%, millimetres.

Keep normal automatic supports enabled. The reviewed projects use snug supports, a 40° threshold, 0.20 mm top/bottom contact gaps, 0.35 mm XY gap and three top interface layers. **Only the main case uses “Don't support bridges.”** Its unchanged geometry retains the v21 bridge-gap review of 9.02 mm. Do not apply that setting globally. The camera carrier's former 40.9 mm tool-channel span has been removed; its measured remaining bridge gap is 4.67 mm, and bridge supports remain enabled in the supplied project.

| Part | Copies | Support extrusion in reviewed slice |
|---|---:|---:|
| 01 Main case | 1 | 1.283 cm³ |
| 02 Glass-side sliding lid | 1 | 0 |
| 03 Pi/battery carrier | 1 | 0.117 cm³ |
| 04 Camera carrier | 1 | 1.780 cm³ |
| 05 Doorframe clamp | 2 | 0.513 cm³ combined |
| 06 Pressure shoe | 2 | 0 |
| 07 Camera block | 1 | 1.004 cm³ |

The clamp and camera-block supports are localized around fastener holes, seats and cavities. They have not been eliminated by disabling supports. These H2D Pro measurements will differ from the Prusa Core ONE+ quick-estimate portal.

The case and lid each include black host geometry plus two yellow logo bodies. Keep those bodies together and aligned; use the supplied multicolor 3MFs. Printing the black host alone leaves the logo recesses empty. Keep the case front/logo down and the lid outer/logo face down. The other STLs are already in print orientation: keep the camera carrier's long flat foot down. Do not auto-orient the carrier; tested alternate orientations used more supports.

Only **04 Camera carrier** changes from v21. It gains tapered boss roots, 45° plate corners and open sloped tool channels. Its complete circular insert bores, screw-seat heights and mount centers remain unchanged. The exterior, curved camera block, lid, logos, clamps, sliding rails and electronics carrier remain as in v21. If replacing v20, use the full v22 set to include v21's tapered case openings.

Hardware remains matched to the v20 Ktehloy kit: M2 L4 D3.2, M2.5 L4 D3.5, M3 L6 D5 and M5 L10 D7. Through insert pilots remain 2.9, 3.2, 4.7 and 6.6 mm respectively. All screw sizes, pads and straps are unchanged.

These are slicer and CAD checks, not a physical print result. Heat-set fit, actual-filament bridging, warping and loaded retention still require physical checks. No printer job has been sent.
