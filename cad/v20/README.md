# v20 — Ktehloy insert fit

Uses the [Ktehloy 400-piece M2–M6 kit, B0CLKDPN65](https://www.amazon.com/dp/B0CLKDPN65). The selected lengths and outside diameters come from the seller's size chart checked on November 27, 2026. Pilot diameters below are engineering starting fits for PETG, not seller-certified holes or measured H2D Pro results.

| Joint | Quantity | Thread | Insert length | Outside diameter | Through-hole diameter |
|---|---:|---|---:|---:|---:|
| Camera PCB | 4 | M2 | 4 mm | 3.2 mm | 2.9 mm |
| Raspberry Pi | 4 | M2.5 | 4 mm | 3.5 mm | 3.2 mm |
| Case, carrier and camera joints | 11 | M3 | 6 mm | 5 mm | 4.7 mm |
| Clamp adjusters | 2 | M5 | 10 mm | 7 mm | 6.6 mm |

Use these specific insert lengths from the assortment. M3 holes retain the user's requested 4.7 mm diameter. All insert holes remain through-holes. Entry directions, screw sizes, electronics positions, rear sliding panel, logos and external shape remain unchanged. The two M5 × 30 knobs are already owned.

Only printable parts **03 (electronics carrier), 04 (camera carrier), and 05 (two doorframe clamps)** change. v19 remains preserved separately. Reprint those parts to change to this kit; shrinking an already printed oversized hole is not achieved by installing a smaller insert.

- [Fusion project](attendance-camera-v20.f3d)
- [STEP](attendance-camera-v20.step)
- [Print notes](PRINT-ADMIN-NOTES.md)
- [Hardware](hardware.json)
- [Native validation](validation.json)
- [Through-hole and insert access checks](heatset-validation.json)
- [Geometric screw engagement](screw-engagement-validation.json)

The Pi uses four M2.5 × 10 screws; the camera uses four M2 × 8. Keep nine M3 × 10 screws, two M3 × 16 screws and eleven M3 flat washers. The Fgruh 2600-piece linked assortment omits M2.5 screws and M3 × 10, so those still need separate sourcing.

Native checks cover solid bodies, unintended interference, sliding/service motions, insert installation access, through-bores and modeled screw engagement. Mesh checks cover closed connected solids. Physical heat-setting, pullout, creep, clamp loads and printer accuracy have not been tested. v20 print geometry must be re-sliced; old v19 H2D projects contain the previous holes.

Build using `cad/scripts/build_ktehloy_v20.py` in Fusion, then `validate_v20.py`. Run `prepare_v20_meshes.py` once on fresh exports, `multicolor_v20.py`, then `package_v20.py`. The native archive includes the complete editable timeline.
