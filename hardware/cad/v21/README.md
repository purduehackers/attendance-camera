# v21 — reduced supports

v20 was delivered as unsliced geometry. A fresh H2D Pro/PETG audit found avoidable support under the camera carrier and large supports inside the case. This revision changes only parts 01 and 04 and includes seven reviewed Bambu Studio projects.

- The case's roof opening closes with 45° slopes instead of a 60 mm horizontal span.
- Six 3.6 mm screw-clearance holes gain 45° peaks, retaining their full circular clearance.
- The camera carrier's long flat base extends 2 mm to the existing lowest boss plane. No material is removed from the insert bosses.
- Case bridging is enabled after measuring the remaining gap at 9.02 mm. Bridge supports remain enabled on the camera carrier because disabling them creates a 40.9 mm unsupported run.

Main-case support extrusion drops from 6.9553 to 1.2828 cm³ (81.6%). The complete set drops from 12.4200 to 6.1847 cm³ (50.2%). Both were freshly sliced using the same Bambu Studio 02.09.01.70 / H2D Pro / Generic PETG / 0.4 mm / 0.20 mm base profiles. The comparison includes geometry and the case bridge-setting change. Geometry alone, with the conservative baseline support policy, gives 10.0418 cm³ across the set.

Use the [H2D Pro projects](slicer/) to retain those settings; the [STLs](stl/) and [multicolor 3MFs](multicolor/) contain geometry. See [print notes](PRINT-ADMIN-NOTES.md) for support exceptions and orientations. All seven slices passed without plate warnings. Native validation passed twelve service/cable motions, 29 tool checks and all 21 insert bore/access checks. Closed meshes and slicer geometry were verified separately. These do not establish physical fit, warping or load capacity.

[Editable Fusion archive](attendance-camera-v21.f3d) · [STEP](attendance-camera-v21.step) · [Hardware](hardware.json) · [Native checks](validation.json) · [Slicer checks](slicer-validation.json) · [Bridge-gap review](slicer/01/bridge-gap-review.json)

Assembly and hardware remain as described in [v20](../../docs/hardware/v20/README.md). The v20 assembly animation still describes the sequence; it predates these printability changes. v20 is preserved separately.

![Measured support paths](support-comparison.png)

Rebuild: run `build_support_v21.py` then `validate_v21.py` inside Fusion; run `prepare_v21_meshes.py` once on fresh exports, `multicolor_v21.py`, `slice_v21.py`, `review_v21_slices.py`, `verify_slicer_geometry_v21.py` and `package_v21.py`. Set `BAMBU_STUDIO_APP` to the Bambu Studio app bundle when slicing.
