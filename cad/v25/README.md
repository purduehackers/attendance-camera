# v25 — camera block without generated supports

The delivered **07 H2D Pro project generates zero support extrusion**. This replaces v24's three screw-well towers and lens-flare ring, which used 0.6558 cm³. Automatic supports remain enabled; three narrow nonprinting blockers apply only at the checked counterbore roofs. The other six print projects are unchanged.

Two changes make this possible:

- The recessed lens bevel is now 45°, extending 5.5 mm into the block instead of 1.5 mm. The external 30 mm mouth, 19 mm throat, opaque collar, outer silhouette and all fastener surfaces remain unchanged. Only material inside the existing lens recess is removed; the aperture is not made smaller.
- The Bambu project uses **Bridge counterbore holes: Partially bridged**, an 8 mm bridge limit and three local support blockers at the screw-seat roofs. The first roof layer prints short strips around the open shaft hole, then the next layer completes the circular wall. There is no sacrificial cap to drill or punch out. The next layer bridges the short remaining gaps between those strips.

**Use the supplied H2D Pro 3MF as a project.** An STL does not contain the counterbore-bridging policy or support blockers. The Prusa Core ONE+ quick-estimate preview will still add screw-well supports when it loads the STL with its own defaults. The native model and STL contain no blockers or additional printed parts.

[H2D Pro camera-block project](slicer/07/attendance-v25-07-H2D-Pro.3mf) · [Camera-block STL](stl/07-camera-block.stl) · [Fusion archive](attendance-camera-v25.f3d) · [STEP](attendance-camera-v25.step) · [Print notes](PRINT-ADMIN-NOTES.md)

Native comparisons preserve the complete three screw wells, their flat seats and 3.6 mm shaft holes exactly. All ten other mesh payloads are byte-identical to v24, including the camera carrier with its insert pilots. All 21 insert checks, 29 tool checks, twelve service/cable motions, screw engagement and assembly interference checks pass. All eleven meshes are connected and closed. The seven delivered projects match current printable geometry; the three support blockers are separately verified as nonprinting regions, each 9 × 9 × 0.8 mm, confined to the counterbore roofs.

Actual toolpaths were checked at both screw-seat layers, including sampled arcs and the previous layer's deposited bead footprint. The longest measured bridge gap is about 6.85 mm. The three nominal 3.6 mm shaft holes have no sacrificial cap or extrusion through their checked 3.5 mm clear cores. Short edge ends and the next layer's curved spans still rely on normal filament bridging and lateral bonding. These are slicer checks, not proof of physical hole fit, screw-seat flatness or actual-filament bridging quality. Physical print, warping and load tests remain unperformed.

[Native changes](camera-block-change.json) · [Insert checks](heatset-validation.json) · [Slicer checks](slicer-validation.json) · [Actual counterbore paths](slicer/07/counterbore-bridge-review.png) · [Detailed bridge review](slicer/07/counterbore-bridge-review.json)

![Actual supports before and after](support-comparison.png)

Rebuilding: run `build_camera_v25.py`, then `validate_v25.py` inside Fusion. Run `prepare_v25_meshes.py` once on fresh exports. `support_audit_v25.py` preserves orientation/profile trials under `output/v25/audit/`; its v25 normal/partially-bridged audit is the input to `camera_bridge_project_v25.py`. The latter adds only nonprinting bridge regions. `slice_camera_v25.py` creates the final project with Bambu Studio 02.09.01.70. Reuse parts 01–06 only after confirming identical meshes. Run `review_camera_bridges_v25.py`, `review_v25_slices.py`, `verify_slicer_geometry_v25.py`, `plot_support_v25.py` and `package_v25.py` to check and package the outputs.

The counterbore mode is implemented in the [official Bambu Studio perimeter generator](https://github.com/bambulab/BambuStudio/blob/v02.09.01.70/src/libslic3r/PerimeterGenerator.cpp). The project uses partial bridging, not its sacrificial-layer mode.
