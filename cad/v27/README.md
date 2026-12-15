# Attendance camera v27 — thin magnetic prototype

Built and checked 2026-12-08. The magnetic cover and chassis now use the **same R6 outer profile**. The top closure sits within the rim at the same height, with 0.3 mm clearance; the front separation gap is 0.2 mm. There is no projecting top ledge.

The front housing is **220 × 148 × 45.5 mm**. Including the recessed camera and hooks, the complete depth is **118 mm**. The 148 mm height is approximately 41% less than the previous 250.5 mm housing. The camera faces down, farther into the frame, between the hooks. Its lens nose is at the bottom plane rather than protruding from the front face.

Six black printed pieces install into the device: one chassis, one magnetic cover, two clamps, and two pressure shoes. The two yellow logo regions are co-printed into the cover. There is no separate camera housing, carrier, carrier spine, or sliding panel. The Pi and camera use their standard screw mounting holes; four magnet pairs retain the cover. The battery still uses two straps.

## Files

- `attendance-camera-v27.f3d`: native Fusion archive, direct-editable solids.
- `attendance-camera-v27.step`: assembled CAD with named reference electronics and hardware.
- `stl/`: millimetre print meshes, oriented for their assigned printer.
- `multicolor/02-cover-black-yellow.3mf`: aligned black/yellow model without machine-specific slicing.
- `slicer/01` and `slicer/02`: H2D Pro projects for chassis and cover.
- `slicer/00`, `slicer/03`, `slicer/04`: A1 Mini projects for coupon, two clamps, and two shoes.
- `PRINT-NOTES.md`: settings, orientation, quantities, and measured support estimates.
- `../../docs/hardware/v27/README.md`: hardware and bench assembly sequence.
- `../../docs/hardware/v27/research.md`: source-backed design decisions and remaining physical checks.

The Fusion user parameters record the design dimensions; they do **not** drive the imported solids. The editable regeneration source is `cad/scripts/build_magnetic_v27.py`. Edit that Python source and rebuild to propagate a dimensional change. `parameters.json` is a generated record, not an input configuration.

## Digital checks

The exported solids pass collision, insert-bore, insert-surround, magnet-pocket, cover-removal, Pi-driver-access, and nominal optical-cone checks. Every STL is a single watertight, consistently wound solid. All five saved slicer projects match the current meshes; logo positions and material assignments are verified. Their model/support/brim toolpaths fit the assigned beds.

These are **prototype files**. No physical print, magnet retention, loaded clamp creep, temperature, cable bend, or live optical test has been performed. The battery and camera envelopes reuse the prior reference measurements. The approximate USB plug envelope is not a measurement of the supplied plug. Camera servicing is a bench operation with the device unmounted.

## Rebuilding

Python 3.12 with `cadquery==2.8.0`, `trimesh==5.2.2`, `numpy`, `scipy`, and `matplotlib` was used. From the project root:

```sh
python -P cad/scripts/build_magnetic_v27.py
python -P cad/scripts/slice_magnetic_v27.py --prepare
python -P cad/scripts/validate_magnetic_v27.py
python -P cad/scripts/slice_magnetic_v27.py --part 00
python -P cad/scripts/slice_magnetic_v27.py --part 01
python -P cad/scripts/slice_magnetic_v27.py --part 02
python -P cad/scripts/slice_magnetic_v27.py --part 03
python -P cad/scripts/slice_magnetic_v27.py --part 04
python -P cad/scripts/review_magnetic_v27.py
python -P cad/scripts/verify_magnetic_slices_v27.py
```

The `-P` flag avoids the legacy `cad/scripts/inspect.py` shadowing Python's standard library. The slice script expects OrcaSlicer 2.5.3 at the macOS application path and uses isolated configuration directories. It never submits prints or changes the open GUI project. The project package includes the original profile JSONs and reference geometry needed for regeneration.

`open_magnetic_v27.py` and `preview_magnetic_v27.py` run inside Fusion through the local Fusion MCP bridge. Otherwise, open the supplied F3D or STEP normally. The screenshots are actual Fusion views of these solids.
