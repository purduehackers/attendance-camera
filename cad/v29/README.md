# Attendance camera v29 — flat-back case and separate camera pod

The camera housing is now a separate part, attached by two concealed M3 × 10 screws into M3 inserts. Its entire mating end is flat and square against the backplate; only the exposed end is rounded. A recessed locating feature surrounds the cable passage. The cap stays flush and magnetic. There are no external attachment screws or projecting flanges.

The case prints directly on its back. Its former 0.5 mm mounting pads are absorbed into a continuous 3.5 mm backplate. All four magnet posts join both the backplate and the adjacent side walls through full-depth solid webs. Magnet pockets remain circular. Pi standoffs are ordinary cylinders; the angled printing roots are removed.

## Parts and retention

| Part | Quantity | Retention / function | Printer |
|---|---:|---|---|
| 01 main chassis | 1 | Flat backplate, side walls, round magnet pockets and Pi standoffs | H2D Pro |
| 02 magnetic cover | 1 | Four magnet pairs, locating lips and positive seating rims | H2D Pro |
| F1/F2 yellow regions | 2 material regions | Co-printed with the cover | H2D Pro |
| 03 hooks | 2 | Four M3 × 10 screws/inserts connect the case; M5 knobs clamp the frame | A1 Mini |
| 04 pressure shoes | 2 | Owned M5 knob ends and rubber pads | A1 Mini |
| 05 camera cap | 1 | Two magnet pairs and front locating tongues | A1 Mini |
| 06 camera pod | 1 | Two M3 × 10 screws/inserts, with a concealed locating register | A1 Mini |

Eight installed black parts, one more than v28. Twelve 10 × 3 mm magnets remain sufficient. The only additional hardware is **two M3 × 10 screws and two M3 L6 D5 inserts** from the existing kit. Their pilots are **4.7 mm**. Pi and camera screws/inserts, lens position, frame profile, knobs and pads are retained. Two battery straps use the rear slots; the battery shelves and stop blocks remain removed.

Main housing: **220 × 148 × 46 mm**. Complete depth including the under-frame camera remains **118 mm**. The camera pod is 64 mm wide. The case prints 42 mm high in the supplied orientation, versus 148 mm upright. v28 hooks, pressure shoes and main cover are geometrically compatible; use the new v29 chassis, camera pod and shorter camera cap together.

## Files and verification

- [Grouped A1 Mini Speed project](slicer/A1-Speed/README.md): the latest slicing handoff uses Ray's tuned Bambu PETG Basic / ObXidian Speed presets, with the small parts grouped onto two plates. The case and cover stay on the H2D Pro.
- `attendance-camera-v29.f3d`: direct-editable native Fusion assembly.
- `attendance-camera-v29.step`: complete assembly with hardware/electronic references.
- `parts/`, `stl/`, `multicolor/`: source solids and oriented millimetre print geometry.
- `slicer/`: seven audited printer projects, with supports still enabled.
- `PRINT-NOTES.md`: measured support amounts and material settings.
- `hardware.json`: quantities and exact insert/pilot dimensions.
- `geometry-validation.json`: fit, bore, driver access, flat joint, wall connections and removal checks.
- `flat-print-validation.json`: actual support toolpaths checked around all four magnet posts, plus measured bed contact.
- `native-validation.json`, `mesh-validation.json`, `slicer-validation.json`, `slicer-geometry-validation.json`: solid, mesh and printer-project checks.
- [Assembly](../../docs/hardware/v29/README.md) and [attachment options](../../docs/hardware/v29/attachment-options.md).

## Regeneration

The Python source owns the geometry. Fusion user parameters record dimensions; they do not drive the imported solids. Python 3.12, CadQuery 2.8.0, trimesh 5.2.2, numpy, scipy and matplotlib were used. Use `python -P` to avoid an older local script shadowing Python's standard library.

Run `cad/scripts/build_magnetic_v29.py`, then `slice_magnetic_v29.py --prepare` and `validate_magnetic_v29.py`. Slice keys 00 through 06 with `slice_magnetic_v29.py --part KEY`. Run `review_magnetic_v29.py`, `verify_magnetic_slices_v29.py` and `audit_flat_print_v29.py`. Import, preview and validate inside Fusion with the corresponding v29 scripts through `fusion_client.py`. Finally run `package_magnetic_v29.py`. The original reference BREPs and source STEP are included in the editable project ZIP.

The scripts use isolated OrcaSlicer CLI configuration directories and do not submit prints or modify the user's open calibration project. Digital checks do not establish physical PETG fit, magnet retention, adhesive strength, loaded clamp behavior, cable bend clearance, thermal performance or the installed camera image.
