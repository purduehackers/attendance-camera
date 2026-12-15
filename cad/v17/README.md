# v17 — continuous triangular rails and filled camera base

The case and lid now have continuous 45° mating profiles through the rounded top, with no rectangular rail stems or Pi-tray escape slots. The Pi tray mounts move inward so the entire tray can leave through the clear rear opening. Its two side screws change to **M3 × 16**; the other nine M3 screws remain **M3 × 10**. The camera's thin rear flange is filled to the full **34 mm block height**, preserving the knob/finger cutouts.

The integral front, glass-side sliding lid, 168 mm width, stacked electronics, separate yellow logos, 4.7 mm through M3 pilots and internal camera cavity remain. All parts in this package are v17.

- [Editable Fusion archive](attendance-camera-v17.f3d) / [STEP assembly](attendance-camera-v17.step)
- [Print operator notes](PRINT-ADMIN-NOTES.md) / [hardware and service guide](../../docs/hardware/v17/README.md)
- [Seven H2D Pro slicing projects](slicer/) / [aligned black-and-yellow source assemblies](multicolor/)
- [Eleven unique STL bodies](stl/) — nine black installed pieces plus four yellow logo bodies
- [Native validation](validation.json), [through-bore and insert access checks](heatset-validation.json), [slicer validation](slicer-validation.json)

![Native rail cross-section](rail-section.png)
![Filled rear camera base](filled-base-closeup.png)

The front and rear logos are separate, flush yellow bodies, co-printed with their black hosts. The 4 mm front is continuous. The 4 mm rear lid has 0.30 mm normal rail clearance, a bottom stop and no hooks or top screw. Standard M2.5 screws and heat-set inserts hold the Pi to a removable tray. All M3 pilots are the requested **4.7 mm through bores**. Inserts load from the side opposite their screws, including the clamp-top pair.

The service checks require unmounting from the glass before rear access. Remove the lid upward, release/lift the battery, then withdraw the battery and Pi tray through the rear. The camera module lowers through the bottom after its two shelf screws are removed.

Eleven native assembly/service motions pass; no unintended solid interference remains. All 21 through bores and 40 mm installation-tip corridors pass. Additional volume checks verify uninterrupted rails at the old slot heights, absence of the old rectangular rail stems, a filled rear base and depth stops for the seated lid. All eleven STL bodies are closed, connected solids. Seven official H2D Pro / PETG / 0.4 mm projects slice without plate warnings. The delivered set estimates **33.60 hours / 762.9 g** including brims, supports and the logo prime towers. Support extrusion is **12.874 cm³**, down **88.0%** from v15's delivered 107.387 cm³; this compares complete delivered configurations, not identical slicer settings. Parts 02, 03, 05 and 06 generate no supports; parts 01, 04 and 07 retain accessible local supports.

Physical fit, warping, loaded retention, insert pullout, actual cable/lens dimensions and the complete CSI connector route remain untested. M3 insert outer dimensions are unspecified: the 4.7 mm bore is implemented, but the old v15 RX-M3x5.7 listing is not a fit recommendation for it. M3 references show seat positions only. The filled base adds about 10.3 g and 0.56 hours compared with v16; generated support decreases another 0.333 cm³. No printer job was sent.

Rebuild with `build_compact_v17.py` in Fusion, then run `validate_v17.py`. The builder imports the v15 reference solids into a new document; battery/camera shapes and Pi PCB are preserved. The simplified Pi USB-C envelope was corrected from 12.6 to 9.0 mm width using the official Pi 4 drawing outline; it is not vendor connector CAD. Run `prepare_v17_meshes.py` once on fresh native STLs, `multicolor_v17.py`, `slice_v17.py --prepare`, and `slice_v17.py --part 01` through `07`. Run `review_v17_slices.py` and `verify_slicer_geometry_v17.py`, refresh the manifest, run `check_artifacts.py`, then `package_v17.py`. Builder constants own the geometry; the displayed user parameter is informational. The full archived v2–v15 builder chain was not replayed.
