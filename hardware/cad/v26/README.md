# v26 — clean two-piece camera carrier, A1 Mini + H2D Pro

The internal camera carrier is now a straight mounting spine and a round 62 mm camera plate. The old diagonal gussets, clipped plate corners, sloped shelf root and long heat-set tool cutouts are gone. Two locating tabs and two M3×10 screws join the parts. The ribbon turns through a low window and runs up a channel that faces upward during printing.

The external case, camera block, lid, logos, clamps and electronics carrier retain their v25 geometry. The functional lid rails and the 3 mm exterior case chamfer remain. Existing camera position, PCB seating planes, M2 insert fits, M3 camera-block fits and upper shelf holes are preserved by native solid comparisons.

## Files

- `attendance-camera-v26.f3d`: editable Fusion assembly, including hardware references.
- `attendance-camera-v26.step`: exchange assembly.
- `stl/`: twelve unique, closed, oriented meshes in millimeters.
- `multicolor/`: aligned black/yellow case and lid geometry.
- `slicer/03`, `04A`, `04B`, `05`, `06`, `07`: A1 Mini projects for Bambu PETG Basic, 0.4 mm E3D High Flow ObXidian.
- `slicer/01`, `02`: unchanged H2D Pro multicolor projects. Their earlier revision filenames are intentional; the geometry is unchanged and verified against v26.
- [Print notes](PRINT-ADMIN-NOTES.md) and [assembly guide](../../docs/hardware/v26/README.md).

## Verification

Native checks passed: 23 insert bores and installation paths, 33 tool-access probes, 13 removal/service motions, screw engagement and assembled interference. All nine protected original camera fastener regions have zero geometric difference. All eight slicer projects match current meshes; logo placement is preserved. The six A1 projects use the A1 Mini 180×180×180 mm profile and fit with brims. No job was sent to a printer.

| A1 Mini plate | Support material, cm³ | Estimated time | Filament, g |
|---|---:|---:|---:|
| 03 electronics carrier | 0 | 2.02 h | 31.11 |
| 04A mounting spine | 0.1872 | 1.40 h | 29.42 |
| 04B round camera plate | 0.1006 | 0.97 h | 16.07 |
| 05 two doorframe clamps | 0.3946 | 6.96 h | 140.41 |
| 06 two pressure shoes | 0 | 0.36 h | 4.56 |
| 07 camera block | 0 | 4.36 h | 93.96 |

Total A1 support extrusion is 0.6824 cm³. Supports remain enabled. Small supports at horizontal holes remain on the spine, plate and clamps to preserve circular fastener interfaces. The camera-block project retains three narrow nonprinting support blockers and partial counterbore bridging. Its actual screw-seat bridge gaps are below 6.86 mm; deposited-path checks leave a 3.5 mm clear core in each nominal 3.6 mm screw hole. This is simulated geometry, not measured print accuracy.

Physical PETG fit, warping, strength and bridge finish remain untested. The new ribbon channel and turn window are geometrically clear, but connector insertion, ribbon bending and connected tray withdrawal require an assembly check. Prior v25 cable-budget estimates are archived evidence, not validation of the new route. Disconnect the CSI cable before withdrawing the electronics carrier fully.

## Rebuild

`build_split_v26.py` imports v25 into a new Fusion document. `validate_v26.py` validates and exports fresh meshes. Run `prepare_v26_meshes.py` once on those exports, then `multicolor_v26.py`. `slice_v26.py --prepare` resolves official Bambu Studio 02.09.01.70 profiles; `--part ID` slices each A1 plate. Geometry, support and camera-bridge review scripts produce the reports consumed by `package_v26.py`. Bambu Studio is used offline. These scripts do not send prints.

![Two-piece carrier](carrier-exploded.png)
