# v24 — fewer internal supports, preserved appearance and fasteners

The visible housing, clean v23 top, camera-block exterior, lens opening, yellow logos, lid, clamp shape and hardware are unchanged. Only the hidden geometry of **04 Camera carrier** and **07 Camera block** changes. The clamp improvement is in its print settings.

- The carrier's long ribbon groove now ends with a 45° runout, eliminating its long unsupported ledge. Its low foot joins the plate inside the camera-block recess, and a small shelf corner follows the existing sloped root.
- The camera block's hollow screw-well walls extend down to the cavity floor. The original round access wells, shaft holes, flat screw seats and optical flare are preserved exactly.
- Clamps retain their complete circular M3/M5 bores. Their normal-support profile omits support beneath short bridges; the largest measured bridge gap is 2.4 mm. Supports remain at the round-hole overhangs.

| Support extrusion in delivered H2D Pro profiles | v23 | v24 | Reduction |
|---|---:|---:|---:|
| Camera carrier | 1.7802 cm³ | 0.7077 cm³ | 60.3% |
| Two clamps | 0.5134 cm³ | 0.4314 cm³ | 16.0% |
| Camera block | 1.0037 cm³ | 0.6558 cm³ | 34.7% |
| Complete set | 4.8865 cm³ | 3.3841 cm³ | 30.8% |

These reductions combine geometry and per-part support settings. Use the [H2D Pro projects](slicer/) to retain them. The carrier and clamps use normal snug supports; the block uses automatic slim trees. Automatic supports remain enabled everywhere, and “Support critical regions only” is **off**. Bridge supports are omitted only on the case and clamps. Remaining supports protect round bores, flat screw seats and the unchanged lens flare.

Geometry alone also reduces supports under the previous normal-support policy: the carrier is approximately 60% lower and the camera block approximately 20% lower. Default tree generation gives different results, particularly on the long carrier. An STL upload to the Prusa Core ONE+ preview does not carry the H2D Pro project settings. See [operator notes](PRINT-ADMIN-NOTES.md).

Native Boolean comparisons verify 17 protected regions, including all affected insert seats, screw-bearing faces, access wells, the lens opening and the camera-block exterior. All nine unaffected STL payloads are byte-identical to v23. All 21 insert bore/install checks, 29 tool checks, twelve service/cable motions, screw engagement and assembly interference checks pass. Eleven meshes are closed and connected; all seven delivered projects match their geometry and logo positions within 0.001 mm, with no plate warnings.

Parts 04/05/07 were freshly sliced. Projects 01/02/03/06 are reused from v23 because their geometry and process are unchanged; their filenames retain their source revision. Current evidence is in [native validation](validation.json), [protected-region comparisons](internal-support-change.json), [slicer validation](slicer-validation.json), and the [clamp bridge review](slicer/05/bridge-gap-review.json).

Physical print fit, actual-filament bridging, heat-set retention, warping and loads remain untested. No printer job was sent. The rounds and seats are preserved in CAD; the remaining supports should not be disabled globally.

[Fusion archive](attendance-camera-v24.f3d) · [STEP](attendance-camera-v24.step) · [Oriented STLs](stl/) · [Aligned multicolor geometry](multicolor/) · [Hardware and assembly](../../docs/hardware/v24/README.md)

![Actual support paths before and after](support-comparison.png)

Rebuild from v23 using `build_internal_v24.py` and `validate_v24.py` inside Fusion. Run `prepare_v24_meshes.py` once on fresh exports, then `multicolor_v24.py`. Prepare the official slicer profiles and slice parts 04/05/07 with `slice_v24.py`; reuse other projects only after checking identical mesh payloads. Run `measure_bridges_v24.py` for the changed slice policy, `review_v24_slices.py`, `verify_slicer_geometry_v24.py`, `plot_support_v24.py` and `package_v24.py`. `support_audit_v24.py` preserves the comparison trials separately under `output/v24/audit/`.
