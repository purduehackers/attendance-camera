# v19 — removable electronics carrier

The Pi and battery mount to **one removable carrier**. Assemble it on the bench, slide it through the open rear onto two support runners, then tighten **two rear-facing M3 × 16 screws** beside the battery. The Pi uses four M2.5 × 10 screws and heat-set inserts. The battery straps thread through the carrier instead of the fixed case floor.

The carrier uses a flat base and a continuous Pi mounting plate. Its standoffs have 45° supports. Low case receivers leave the USB lead an open route above them; there are no cable tunnels. The obsolete sideways Pi mounts and exterior screw holes are removed. The case width, rear sliding lid, separate yellow logo bodies, internal camera cavity and 3 mm front chamfer remain.

- [Editable Fusion CAD](attendance-camera-v19.f3d) / [STEP](attendance-camera-v19.step)
- [Assembly and hardware guide](../../docs/hardware/v19/README.md)
- [Print operator notes](PRINT-ADMIN-NOTES.md)
- [Aligned multicolor geometry](multicolor/) / [H2D Pro projects](slicer/) / [STLs](stl/)
- [Native checks](validation.json), [tool access](tool-access-validation.json), [motions](motion-validation.json), [insert installation](heatset-validation.json), [slicer checks](slicer-validation.json)

![Pi mounting outside the case](pi-bench-mounting.png)
![Loaded carrier outside the case](carrier-loaded-rear.png)
![Two screws accessed through the rear](rear-open.png)

Tool checks follow the assembly order: Pi and camera PCB screws on the bench, camera-block screws through their access wells, clamp screws with a short hex key through the open rear, and camera-shelf screws through the roof with the electronics carrier removed. The two carrier screws are checked with the Pi and battery installed, using an 8 mm shaft and a 24 mm handle envelope.

For the approximately 290 mm camera ribbon, the provisional service position is 70 mm behind the seated carrier. The length budget is about 277 mm including 35 mm of connector/routing allowances. Support the carrier there, disconnect the ribbon, then withdraw it farther. Actual ribbon twist, stiffeners, slack storage and latch access still require a physical fit check. See [ribbon budget](ribbon-service-budget.json). The USB lead is modeled separately as a 4 mm cable with 8 mm bend radius and a conservative plug envelope.

Seven H2D Pro projects slice without plate warnings. The carrier, lid, clamps and shoes generate no supports. The complete set estimates **35.08 hours / 785.1 g**, with **11.806 cm³** of support extrusion.

No physical print, insert pullout, clamp load, thermal, optical or warp test is claimed. M3 pilots are the requested 4.7 mm through bores; actual M3 insert outer dimensions remain unspecified. No printer job was sent.

Build with `build_serviceable_v19.py`, which imports v18 into a new Fusion document. Run `validate_v19.py`, `prepare_v19_meshes.py` once on fresh exports, `multicolor_v19.py`, then `slice_v19.py --prepare` and `--part 01` through `07`. Run `review_v19_slices.py`, `verify_slicer_geometry_v19.py` and `preview_v19.py`, run `check_ribbon_v19.py`, refresh the manifest, check it, and run `package_v19.py`. Native archives open directly without replaying scripts.
