# v22 — cleaner internal camera carrier

Only **04 Camera carrier** changes from v21. The assembled exterior, 3 mm front chamfer, camera block, rear sliding lid, yellow logos, doorframe clamps and Pi/battery carrier stay unchanged. Mount centers, screw lengths and round insert bores are preserved.

The carrier has a flat contact beneath its lowest insert boss, two trimmed 45° plate corners, and tapered roots beneath projecting bosses. Its long tool channels now have open 45° sides, removing the former 40.9 mm unsupported span. The largest measured remaining bridge gap is 4.67 mm; automatic supports and bridge supports remain enabled.

| Measured support extrusion | v21 | v22 | Reduction |
|---|---:|---:|---:|
| Camera carrier, normal supports | 3.2641 cm³ | 1.7802 cm³ | 45.5% |
| Camera carrier, tree supports | 4.3245 cm³ | 2.1212 cm³ | 51.0% |
| Complete set, delivered normal-support profiles | 6.1847 cm³ | 4.6971 cm³ | 24.1% |

Each comparison uses the same orientation and support settings for both revisions: Bambu Studio 02.09.01.70, H2D Pro, Generic PETG, 0.4 mm nozzle and 0.20 mm layers. These are not the Prusa Core ONE+ quick-estimate settings shown in the uploaded screenshots. Local supports remain around round fastener holes, seats and camera cavities. The lid and pressure shoes generate none.

Use the [updated carrier STL](stl/04-camera-carrier.stl) to replace part 04 in a v21 set. If starting from v20, use the complete v22 package to include v21's case improvements. The [H2D Pro projects](slicer/) also retain orientations and support settings; STLs and [multicolor 3MFs](multicolor/) contain geometry. See the [print notes](PRINT-ADMIN-NOTES.md).

All seven slices have no plate warnings. Native checks pass twelve service/cable motions, 29 tool-access checks, all 21 insert bore/access checks and screw engagement. Eleven meshes are closed and connected; all seven slicer projects match the current geometry and logo alignment within 0.001 mm. The assembly and isolated carrier were visually inspected. Physical print fit, warping, insert retention and loaded mounting remain untested.

[Fusion archive](attendance-camera-v22.f3d) · [STEP](attendance-camera-v22.step) · [Hardware](hardware.json) · [Native checks](validation.json) · [Slicer checks](slicer-validation.json) · [Support comparison evidence](support-comparison-validation.json) · [Carrier bridge-gap review](slicer/04/bridge-gap-review.json)

Hardware and assembly remain as described in [v20](../../docs/hardware/v20/README.md). The v20 assembly animation remains applicable to the sequence but predates the printability changes. Earlier revisions are preserved.

![Unchanged assembled exterior](assembly.png)

![Actual tree support paths](support-comparison.png)

Rebuild: run `build_support_v22.py` then `validate_v22.py` inside Fusion; run `prepare_v22_meshes.py` once on fresh exports, `multicolor_v22.py`, `slice_v22.py`, `review_v22_slices.py`, `verify_slicer_geometry_v22.py` and `package_v22.py`. Set `BAMBU_STUDIO_APP` to the Bambu Studio app bundle when slicing. The separate tree comparison records the audited project hashes; it is not the delivered normal-support process.
