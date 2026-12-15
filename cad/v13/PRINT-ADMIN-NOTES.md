# v13 print operator notes

Use only the v13 STLs together. They are in millimetres and already oriented with their lowest point at Z=0. The package contains nine installed parts from seven models; no coupons, gauges, reference electronics or printed knobs are included.

- Print the main housing back down. Its complete enclosure is taller and deeper than v12. The two 52 mm knob access pockets open through the rear corners; remove supports from those pockets before assembly. Verify the build volume and brim margin from `mesh-validation.json`; the nominal housing is 214 × 250.5 × 97.4 mm in this orientation.
- Print the flush front panel exterior down. Keep its captured tongues, guide flange and six small friction lands clean. The front is intentionally free of a pull-slot and a top tab.
- Print the Pi keeper flat. Print the carrier and the two clamps on their broad side faces. The clamp layer orientation keeps the C profile in the layer plane.
- Print the pressure shoes pad face down. Print the lens housing with its flat bottom service flange down and its cavity open upward. The 19 mm opaque lens throat flares to a 30 mm mouth in the bottom flange.
- PETG is the intended material. Start with a 0.4 mm nozzle, 0.2 mm layers, five walls, five top/bottom layers and 30% infill; use six walls and 40% infill on the clamps. These are starting settings, not a tested slicer project.
- Inspect the layer preview and use removable supports where needed, particularly around the housing's rear step openings, the carrier, lens-housing bosses/collar and curved internal surfaces. Keep supports out of locating pins, friction interfaces and nut pockets. The back logo is recessed into the bed-facing surface; inspect its bridging and surface finish.
- The small friction lands deliberately overlap their guides by 0.05 mm in CAD. This is a fit target, not a measured holding force. Remove stringing and burrs first; adjust only the local lands if a finished panel binds.
- Yellow logo faces in Fusion indicate optional paint fill. The supplied STLs are single-material solids. Both recessed marks can be filled in PH yellow after printing.

Do not scale individual parts. Mesh topology checks do not verify printer compensation, hardware fit, stiffness, real cable/lens dimensions or loaded mount retention. No G-code or claimed print time is included.

## Exported print dimensions

Dimensions are X × Y × Z in the supplied print orientation. They exclude supports and brim.

| Part | Quantity | Size (mm) |
| --- | ---: | --- |
| 01 Continuous housing | 1 | 214 × 250.5 × 97.4 |
| 02 Flush sliding panel | 1 | 199.3 × 240.1 × 26.05 |
| 03 Pi keeper | 1 | 64 × 66 × 1.7 |
| 04 Camera carrier | 1 | 61.987 × 127 × 58 |
| 05 Doorframe clamp | 2 | 71.6 × 112.5 × 26 |
| 06 Pressure shoe | 2 | 20 × 20 × 6 |
| 07 Lens housing / bottom flange | 1 | 73.6 × 69.6 × 34 |
