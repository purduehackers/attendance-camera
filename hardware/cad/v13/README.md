# v13 — continuous housing

The exterior is a rounded structural enclosure with a flush sliding front panel. The camera carrier and clamp legs sit inside it. A flush bottom flange carries the recessed lens housing; remove the complete camera unit downward for service. The official Purdue Hackers logo is centered on the front and enlarged on the glass-facing back.

- [Editable Fusion archive](attendance-camera-v13.f3d)
- [STEP assembly](attendance-camera-v13.step)
- [Seven printable STL models](stl/) — nine installed pieces; print 05 and 06 twice
- [Assembly and purchased hardware](../../docs/hardware/v13/README.md)
- [Print operator notes](PRINT-ADMIN-NOTES.md)
- [Native geometry and motion checks](validation.json)
- [Internal cable clearance](cable-clearance.json)
- [Mesh dimensions and topology](mesh-validation.json)

![Continuous housing](assembly.png)

The corrected frame inputs are A=51, B=27, C=27, D=34 and E=59 mm. The battery is moved toward the glass and its supplied approximately 185 mm lead routes internally to the Pi. Captured slides and local friction lands replace the loose snap fits; there are no printed threads, printed knobs, coupons, front pull-slot or top retaining screw.

Geometry and mesh checks do not establish physical fit, friction force, loaded clamp performance, real lens/cable dimensions or complete CSI routing. This is a prototype, with no slicer project or G-code supplied. Yellow faces indicate optional paint fill, not separate printed parts.

Rebuild with `cad/scripts/build_sliding_v13.py` inside Fusion, validate/export with `validate_v13.py`, then run `prepare_v13_meshes.py` exactly once on the fresh exports. The source geometry constants drive the model; informational Fusion parameters do not independently update every feature. Keep the archived v12 source file: the builder copies its three electronics references without modifying their geometry.
