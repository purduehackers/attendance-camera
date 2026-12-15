# v23 — clean top, retained support savings

Only **01 Main case** changes from v22. The large triangular roof opening is filled flush with the existing top surface. Two matching 10 mm round holes retain straight screwdriver access to the camera-shelf screws. The original vents, tether slots, outer chamfer, logos, rear sliding lid and camera block stay unchanged.

The roof is 4.7 mm thick in the filled area. Its underside stays at z=185.8 mm, leaving 0.5 mm clearance above the modeled Pi connectors and preserving rear withdrawal of the complete carrier. **USB/Ethernet can no longer be plugged in through the top: access those ports with the rear carrier withdrawn.** The internal USB-C power route is unchanged.

| H2D Pro support extrusion | v22 | v23 |
|---|---:|---:|
| Main case | 1.2828 cm³ | 1.4722 cm³ |
| Complete set | 4.6971 cm³ | 4.8865 cm³ |

The clean roof adds 0.1894 cm³ of support. The v22 camera carrier and all its support savings are retained. The largest measured remaining case bridge gap is 9.02 mm; no 60 mm bridge was restored. Supports remain enabled, with “Don't support bridges” applied only to the main case.

The case was freshly sliced with the same Bambu Studio 02.09.01.70 / H2D Pro / Generic PETG / 0.4 mm / 0.20 mm settings as v22, with no plate warnings. The other six checked projects are reused: their current exported mesh payloads are byte-identical to v22. Their project filenames retain v22 to make that provenance explicit. All seven projects were checked against current STL geometry and logo placement within 0.001 mm.

Native checks pass twelve service/cable motions, 29 tool envelopes, all 21 through insert bores and installation corridors, screw engagement, healthy features and assembly clearance. Eleven meshes are closed and connected. The cleaned roof was visually inspected. Physical print fit, warping, bridging quality and loaded mounting remain untested.

[Case with aligned yellow logo bodies](multicolor/01-black-with-yellow-logo.3mf) · [Black case STL](stl/01-integral-front-case.stl) · [Fusion archive](attendance-camera-v23.f3d) · [STEP](attendance-camera-v23.step) · [Print instructions](PRINT-ADMIN-NOTES.md) · [Slicer checks](slicer-validation.json) · [Bridge-gap review](slicer/01/bridge-gap-review.json)

Use the case's multicolor geometry to retain the yellow inlays; a black STL by itself leaves their recesses empty. Only part 01 needs replacement in a v22 set. For older sets use the complete v23 print package.

![Cleaned top](clean-top.png)

Assembly and fasteners remain as described in [v20](../../docs/hardware/v20/README.md), except that the top now admits the two screwdrivers rather than external USB/Ethernet plugs. Earlier revisions remain archived.

Rebuild: run `build_clean_top_v23.py` and `validate_v23.py` inside Fusion. Run `prepare_v23_meshes.py` once on fresh exports, then `multicolor_v23.py`. Slice part 01 using `slice_v23.py`; retain v22 projects for parts 02–07 only after verifying identical mesh payloads. Generate the case bridge-gap report, run `review_v23_slices.py`, `verify_slicer_geometry_v23.py` and `package_v23.py`. See `slicer/reused-projects.json` for provenance. Set `BAMBU_STUDIO_APP` to the installed app bundle when slicing.
