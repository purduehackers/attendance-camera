# v15 — heat-set hardware revision

All 17 threaded joints now use ruthex brass heat-set inserts: 11 M3, four M2 and two M5. The ordinary housing fastener is an M3 × 8 socket-head screw with a flat washer. The camera PCB uses M2 × 6, and the adjustable clamps retain M5 × 30 knobs. There are no loose nuts or printed threads. Insert pilots and reinforced bosses replace the old nut pockets; camera dome screw seats are deepened to share the same M3 screw length.

The approved 4 mm sliding face, continuous housing, measured frame, large PH marks, rearward battery, short internal lead and 52 mm knob openings are preserved. Use all v15 parts together with the v15 hardware list.

- [Editable Fusion archive](attendance-camera-v15.f3d) / [STEP assembly](attendance-camera-v15.step)
- [Seven oriented STL models](stl/) — nine installed pieces; 05 and 06 print twice
- [H2D Pro PETG print notes](PRINT-ADMIN-NOTES.md)
- [Seven Bambu Studio projects and toolpath reviews](slicer/)
- [Amazon shopping list and assembly](../../docs/hardware/v15/README.md)
- [Native checks](validation.json), [insert/installation checks](heatset-validation.json), [slicer checks](slicer-validation.json)

![Camera carrier with brass insert references; PCB and dome hidden](camera-inserts.png)

All eleven modeled assembly/service motions passed. The 17 nominal knurl envelopes intentionally overlap their printed pilots; every insert and a corresponding installation-tip corridor were checked. The seven meshes are single, closed solids. Nine installed objects sliced with zero plate warnings using official H2D Pro / generic PETG / 0.4 mm profiles and documented overrides. Estimated total: 37.23 hours and 906.8 g including support/brim.

Open and re-slice the projects for the actual PETG and installed nozzle/plate before printing. No print was sent. Physical fit, insert installation/pullout, warping, friction force and load/creep behavior remain untested. CAD overlap checks do not simulate melting or establish insert strength.

Rebuild inside Fusion with `build_heatsets_v15.py`: it imports the v14 archive into a new document and appends native features. Run `validate_v15.py` separately, then `prepare_v15_meshes.py` once on fresh STLs. Run `slice_v15.py --prepare`, slice parts 01–07, and run `review_v15_slices.py`. Refresh the manifest and use `package_v15.py` after checks. Geometry constants in the builder own dimensions; displayed user parameters are informational. Keep the v14 archive as the source for this revision. `metadata-finalization.json` records a post-validation component rename with unchanged geometry and the corresponding export/report hash refresh.
