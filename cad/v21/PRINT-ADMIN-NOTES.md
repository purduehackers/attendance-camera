# Attendance camera v21 — H2D Pro / PETG / 0.4 mm

**Use the supplied H2D Pro 3MF files as projects, retaining their orientations and per-part settings.** Select the actual PETG and installed build plate, then re-slice. The separate print ZIP contains geometry only; importing raw STL files does not import support settings.

Starting process: 0.20 mm layers, four walls, six top/bottom layers, 30% gyroid. The two clamps and two shoes use six walls and 50% infill. Large parts use 10 mm outer brims; the electronics carrier, clamps and shoes use 5 mm brims. Brims are bed-adhesion strips, separate from supports. Scale 100%, millimetres.

Keep normal automatic supports enabled. Use snug supports, 40° threshold, 0.20 mm top/bottom contact gaps, 0.35 mm XY gap, and three top interface layers. **Only the main case uses “Don't support bridges.”** Its remaining measured unsupported bridge gap is 9.02 mm after the roof change. Do not apply that setting globally: the camera carrier has a 40.9 mm tool-channel span that still needs support. The configured 10 mm max-bridge value is not relied upon as a universal limiter; the actual case paths were reviewed.

| Part | Copies | Support extrusion in reviewed slice |
|---|---:|---:|
| 01 Main case | 1 | 1.283 cm³ |
| 02 Glass-side sliding lid | 1 | 0 |
| 03 Pi/battery carrier | 1 | 0.121 cm³ |
| 04 Camera carrier | 1 | 3.264 cm³ |
| 05 Doorframe clamp | 2 | 0.513 cm³ combined |
| 06 Pressure shoe | 2 | 0 |
| 07 Camera block | 1 | 1.004 cm³ |

The case and lid each include black host geometry plus two yellow logo bodies. Keep those bodies together and aligned; use the supplied multicolor 3MFs. Printing the black host alone leaves the logo recesses empty. Keep the case front/logo down and the lid outer/logo face down. Keep the camera carrier's extended flat foot down. Do not auto-orient the carrier: the tested alternate orientations used more supports.

Only parts **01 and 04** changed from v20. The case's six screw-clearance holes retain their full circular 3.6 mm clearance and gain printable 45° peaks; these are not the insert bores. The roof access opening now tapers to a 45° peak. The camera carrier has a 2 mm extension of its flat base, retaining the complete insert bosses and existing external bounding box.

Hardware is unchanged from v20: Ktehloy M2 L4 D3.2, M2.5 L4 D3.5, M3 L6 D5 and M5 L10 D7. Through insert pilots remain 2.9, 3.2, 4.7 and 6.6 mm. All screw sizes, mount centers, sliding rails, lid, logos, pads and straps remain unchanged.

These are slicer and CAD checks, not a physical print result. Heat-set fit, bridging with the actual filament, warping and loaded retention still require physical checks. No printer job has been sent.
