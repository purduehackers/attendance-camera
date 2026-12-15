# v14 — PETG manufacturing revision

The approved continuous housing now has a 4 mm sliding front face, larger running clearances, compliant friction contacts, larger metal fastener clearances and edge lead-ins. A hidden local recess leaves 2.6 mm over the close camera dome. The flush exterior, measured frame, large PH marks, rearward battery, short internal lead and 52 mm knob openings are preserved.

- [Editable Fusion archive](attendance-camera-v14.f3d) / [STEP assembly](attendance-camera-v14.step)
- [Seven oriented STL models](stl/) — nine installed pieces; 05 and 06 print twice
- [H2D Pro PETG print notes](PRINT-ADMIN-NOTES.md)
- [Seven Bambu Studio projects and toolpath reviews](slicer/)
- [Assembly and hardware](../../docs/hardware/v14/README.md)
- [Native checks](validation.json), [measured panel thickness](panel-thickness-check.json), [slicer checks](slicer-validation.json)

![Thicker panel, inside face](panel-inside.png)

All eleven modeled assembly/service motions passed. All seven meshes are single, closed solids. Nine installed objects sliced successfully using Bambu Studio's official H2D Pro / generic PETG / 0.4 mm profiles with the documented overrides. Open and re-slice the projects for the actual filament and machine configuration before printing; no print has been sent. Physical fit, warping, friction force and load/creep behavior remain untested.

Rebuild inside Fusion with `build_printable_v14.py`: it imports the approved v13 archive into a new document and appends native features. Run `validate_v14.py` there, then run `prepare_v14_meshes.py` once on fresh STLs. Run `slice_v14.py --prepare`, slice parts 01–07, and run `review_v14_slices.py`. Geometry constants in the builder own dimensions; the displayed user parameters are informational. Keep the v13 archive as the source for this revision.
