# v29 grouped Orca plates — Ray's A1 Mini PETG speed preset

Open `attendance-v29-A1-Mini-Speed.3mf` as a project in OrcaSlicer. It contains both A1 plates, their arrangements, per-part settings and sliced toolpaths. The CAD, print orientations, screw holes and insert pockets are unchanged.

| A1 plate | Parts already included | Estimated time | Filament including supports/brims | Supports only |
|---|---|---:|---:|---:|
| 1 — print first | Camera pod, camera cap, two pressure shoes, one fit coupon | 1 h 49 min | 66.01 g | 0.252 g |
| 2 — print after | Two doorframe hooks | 3 h 38 min | 129.12 g | 0.500 g |

Total: approximately **5 h 27 min, 195.13 g**, including the optional coupon and brims. Supports account for **0.752 g**. These are OrcaSlicer 2.5.3 estimates, not a physical print result. Both plates fit the 180 × 180 mm bed; the exported extrusion paths, exact quantities and unchanged source meshes were checked.

## Tuned settings retained

The process and filament are based on Ray's saved **A1 mini PETG Basic - ObXidian Speed** presets for the A1 Mini with a 0.4 mm E3D High Flow ObXidian hotend:

- 0.28 mm layers; 0.20 mm first layer.
- 115 mm/s outer walls, 200 mm/s inner walls, 300 mm/s sparse infill; the remaining speed and acceleration settings also match the saved preset.
- Bambu PETG Basic: 240 °C nozzle, 70 °C textured PEI bed, 0.86 flow ratio, pressure advance 0.0644, 32 mm³/s flow ceiling. Orca limits movement speed to the configured flow ceiling.
- Retraction, cooling, hole compensation and other calibrated values are preserved. No user preset was overwritten.

The project retains v29's structural and printability overrides: 4 walls, 30% gyroid, 6 top/bottom layers; the hooks use **6 walls and 50% gyroid**. Automatic snug supports stay enabled, short bridges up to 8 mm are exempted, and a 7 mm outer brim is retained. Support amounts above exclude brims. Keep the supplied orientations and print by layer; do not auto-orient the hooks upright.

## H2D Pro parts

The full case and black/yellow magnetic cover remain on the H2D Pro because they exceed the A1 Mini bed. The combined ZIP includes their existing v29 projects unchanged:

- `H2D-Pro/01-case.3mf`: chassis, backplate down, about 8 h 56 min.
- `H2D-Pro/02-cover-black-yellow.3mf`: aligned black cover with both yellow logo regions, about 6 h 56 min.

Those H2D projects retain their existing 0.20 mm Generic PETG settings and material mapping. The A1's tuned extrusion and pressure-advance values are specific to the A1 setup and have not been copied to the H2D.

The older individual A1 v29 projects use the previous conservative baseline. Use this grouped Speed project for the current request. `validation.json` records 99 matching saved-user settings, geometry checks, plate quantities, bounds and G-code hashes. Physical fit and print quality still need a real print. No print has been sent.
