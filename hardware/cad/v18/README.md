# v18 — 3 mm case chamfer

The exterior front perimeter now has a **3 mm equal-distance, 45° chamfer** around all eight straight/curved perimeter edges. Twelve exposed side-cutout edges have **0.5 mm edge breaks**. The front remains a 4 mm panel away from its perimeter. The chamfer changes only the main case; the sliding rails, through insert holes, glass datum, mounting parts, camera block and yellow logo bodies retain their v17 geometry.

- [Editable Fusion archive](attendance-camera-v18.f3d) / [STEP assembly](attendance-camera-v18.step)
- [Print operator notes](PRINT-ADMIN-NOTES.md) / [hardware and service guide](../../docs/hardware/v18/README.md)
- [Seven H2D Pro slicing projects](slicer/) / [aligned black-and-yellow source assemblies](multicolor/)
- [Eleven unique STL bodies](stl/) — nine black installed pieces plus four yellow logo bodies
- [Chamfer geometry report](chamfer-validation.json), [native validation](validation.json), [insert access checks](heatset-validation.json), [slicer validation](slicer-validation.json)

![Chamfered case](assembly.png)
![3 mm front perimeter chamfer](chamfer-closeup.png)

The glass-side lid slides on continuous 45° rails with 0.30 mm normal clearance. The camera rear base remains filled to its full 34 mm height. The Pi uses M2.5 screws/inserts on a removable tray; two M3 × 16 screws secure the tray and nine M3 × 10 screws secure the other parts. All M3 heat-set pilots remain 4.7 mm through. Hardware is unchanged from v17.

Eleven native assembly/service motions pass, with no unintended solid interference. All 21 through bores and opposite-side installation-tip corridors pass. Rail continuity, filled-base and seated-lid depth-stop checks pass. All eleven exported meshes are closed, connected and consistently wound. Rear service requires unmounting the unit from the glass.

Seven H2D Pro / PETG / 0.4 mm projects slice without plate warnings. The delivered set estimates **33.55 hours / 760.5 g**, including supports, brims and logo prime towers. Generated support is **12.860 cm³**, slightly below v17. Parts 02, 03, 05 and 06 generate no supports. Slicer meshes match the exported bodies and logo positions within 0.001 mm.

Physical fit, warping, loaded retention, insert pullout, actual cable/lens dimensions and full CSI routing remain untested. The M3 insert outer diameter/model remains unspecified; the requested bore is implemented without claiming compatibility with an unspecified insert. No printer job was sent.

Rebuild by running `build_compact_v18.py` in Fusion; it imports the saved v17 archive into a new document and adds native chamfer features. Run `validate_v18.py`, then `prepare_v18_meshes.py` once on fresh native STLs, `multicolor_v18.py`, `slice_v18.py --prepare`, and `slice_v18.py --part 01` through `07`. Run `review_v18_slices.py`, `verify_slicer_geometry_v18.py` and `preview_v18.py`, refresh the manifest, check artifacts, then run `package_v18.py`. The native archive opens without replaying the scripts.
