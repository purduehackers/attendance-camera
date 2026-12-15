# v16 — integral front, rear sliding lid and stacked electronics

The large front face is now part of the structural case. The glass-side electronics panel slides upward on matching 45° rails. The Pi sits in front of the battery, reducing overall width from 214 to **168 mm** (21.5%). Both glass-side rear datums finish on the same plane. The camera is enclosed by a rounded rectangular block with a curved cavity inside; it no longer has an external dome.

- [Editable Fusion archive](attendance-camera-v16.f3d) / [STEP assembly](attendance-camera-v16.step)
- [Print operator notes](PRINT-ADMIN-NOTES.md) / [hardware and service guide](../../docs/hardware/v16/README.md)
- [Seven H2D Pro slicing projects](slicer/) / [aligned black-and-yellow source assemblies](multicolor/)
- [Eleven unique STL bodies](stl/) — nine black installed pieces plus four yellow logo bodies
- [Native validation](validation.json), [through-bore and insert access checks](heatset-validation.json), [slicer validation](slicer-validation.json)

![Integral front and narrower case](assembly.png)
![Glass-side sliding lid](glass-side.png)

The front and rear logos are separate, flush yellow bodies, co-printed with their black hosts. The 4 mm front is continuous. The 4 mm rear lid has 0.30 mm normal rail clearance, a bottom stop and no hooks or top screw. Standard M2.5 screws and heat-set inserts hold the Pi to a removable tray. All M3 pilots are the requested **4.7 mm through bores**. Inserts load from the side opposite their screws, including the clamp-top pair.

The service checks require unmounting from the glass before rear access. Remove the lid upward, release/lift the battery, then withdraw the battery and Pi tray through the rear. The camera module lowers through the bottom after its two shelf screws are removed.

Eleven native assembly/service motions pass; no unintended solid interference remains. All 21 through bores and 40 mm installation-tip corridors pass. All eleven STL bodies are closed, connected solids. Seven official H2D Pro / PETG / 0.4 mm projects slice without plate warnings. The delivered set estimates **33.04 hours / 752.6 g** including brims, supports and the logo prime towers. Support extrusion is **13.207 cm³**, down **87.7%** from v15's delivered 107.387 cm³; this compares complete delivered configurations, not identical slicer settings. Parts 02, 03, 05 and 06 generate no supports; parts 01, 04 and 07 retain accessible local supports.

Physical fit, warping, loaded retention, insert pullout, actual cable/lens dimensions and the complete CSI connector route remain untested. M3 insert outer dimensions are unspecified: the 4.7 mm bore is implemented, but the old v15 RX-M3x5.7 listing is not a fit recommendation for it. M3 references show seat positions only. No printer job was sent.

Rebuild with `build_compact_v16.py` in Fusion, then run `validate_v16.py`. The builder imports the v15 reference solids into a new document; battery/camera shapes and Pi PCB are preserved. The simplified Pi USB-C envelope was corrected from 12.6 to 9.0 mm width using the official Pi 4 drawing outline; it is not vendor connector CAD. Run `prepare_v16_meshes.py` once on fresh native STLs, `multicolor_v16.py`, `slice_v16.py --prepare`, and `slice_v16.py --part 01` through `07`. Run `review_v16_slices.py` and `verify_slicer_geometry_v16.py`, refresh the manifest, run `check_artifacts.py`, then `package_v16.py`. Builder constants own the geometry; the displayed user parameter is informational. The full archived v2–v15 builder chain was not replayed.
