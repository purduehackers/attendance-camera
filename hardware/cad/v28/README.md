# Attendance camera v28 — clean magnetic enclosure

The large rear service opening and raised camera-roof slab from v27 have been removed. Four simple rounded rectangular slots in the back take the two battery straps. Internal strap anchors, battery shelves and small stop blocks are removed. A small magnetic camera cap sits flush inside the camera housing rim; its low rounded cable passage is concealed inside that housing.

The design keeps broad flat surfaces, matching 6 mm case/cover corner radii, one yellow geometric logo, and grouped ventilation. Main exposed perimeter edges have 0.8 mm chamfers; hooks and pressure shoes have 0.6 mm edge breaks; seams/camera-cap edges use 0.3 mm, and vent mouths 0.25 mm. Vent ends are rounded. Functional pilot diameters, insert seats, screw bearing surfaces and central frame-contact lands are preserved.

## Retention

| Component | How it is secured |
|---|---|
| Main cover | Four magnet pairs in full-depth round posts, locating lips, and circular seating rims |
| Camera service cap | Two magnet pairs, two front locating tongues, and front/rear seating lands |
| Camera PCB | Four M2 × 8 screws into M2 heat-set inserts in the chassis |
| Pi 4 | Four M2.5 × 10 screws into M2.5 heat-set inserts in the chassis |
| Battery | Two straps through four rear-wall slots, wrapping over and under the pack and holding it against the back |
| Chassis to hooks | Four M3 × 10 screws into M3 inserts in the hooks |
| Hooks to frame | Two owned M5 knobs/inserts, two pressure shoes and rubber pads |

The upper M3 attachment holes moved above the Pi so a hex key can reach them with the cover off. **Use the matching v28 chassis and hooks together.** Do not mix the v27 hooks with this version.

The main magnet mounts are 15 mm diameter posts extending all the way into the back wall, replacing the narrow flaps and their diagonal bracing. The upper-right magnet moved above the Pi; the Pi shifted down 8 mm with its standard 49 × 58 mm hole pattern unchanged. All screw/insert diameters are unchanged. The former triangular cable opening is now an 18 × 4 mm rounded slot.

The camera cap adds one small print: seven installed black parts total, plus two co-printed yellow logo regions. It uses four more of the same 10 × 3 mm discs, for **12 magnets total**. It adds no screws. The camera housing remains integral with the chassis and the PCB stays secured when the cap is removed.

## Files

- `attendance-camera-v28.f3d`: native Fusion archive with direct-editable solids.
- `attendance-camera-v28.step`: assembled CAD, including reference electronics, straps, magnets, fasteners and pads.
- `stl/`: oriented millimetre print meshes; only these parts should be printed.
- `multicolor/02-cover-black-yellow.3mf`: aligned cover/logo model without printer-specific settings.
- `PRINT-NOTES.md`: printer assignments, support estimates and fit notes.
- `hardware.json`: current hardware quantities and exact insert dimensions.
- `geometry-validation.json`, `native-validation.json`, `slicer-validation.json`, `slicer-geometry-validation.json`: digital validation results.

Front housing dimensions remain **220 × 148 × 45.5 mm**; the complete assembly extends **118 mm** in depth, including the camera under the frame. The camera housing is 64 mm wide, fitting between the hooks, with its lens pointing down. The main cover now prints only about 42 mm tall rather than v27's 115 mm projection.

## Editing and regeneration

The Fusion parameters are a dimensional record; they do not drive the imported solids. Edit `cad/scripts/build_magnetic_v28.py` to regenerate geometry. `parameters.json` is generated output. The package retains the original reference BREPs and source STEP.

Python 3.12, CadQuery 2.8.0, trimesh 5.2.2, numpy, scipy and matplotlib were used. From the project root:

```sh
python -P cad/scripts/build_magnetic_v28.py
python -P cad/scripts/slice_magnetic_v28.py --prepare
python -P cad/scripts/validate_magnetic_v28.py
python -P cad/scripts/slice_magnetic_v28.py --part 00
python -P cad/scripts/slice_magnetic_v28.py --part 01
python -P cad/scripts/slice_magnetic_v28.py --part 02
python -P cad/scripts/slice_magnetic_v28.py --part 03
python -P cad/scripts/slice_magnetic_v28.py --part 04
python -P cad/scripts/slice_magnetic_v28.py --part 05
python -P cad/scripts/review_magnetic_v28.py
python -P cad/scripts/verify_magnetic_slices_v28.py
```

The `-P` avoids an older script shadowing Python's standard library. The slicing scripts use isolated OrcaSlicer 2.5.3 configuration folders and never submit a print. `open_magnetic_v28.py`, `preview_magnetic_v28.py`, and `validate_native_magnetic_v28.py` run inside Fusion through the existing local bridge. Otherwise, open the supplied F3D normally.

Digital validation does not replace printing and assembling the prototype. Actual magnet adhesion/retention, cable bends, PETG fit, loaded clamp creep, thermal behavior and the live camera image still need checking on the physical device.
