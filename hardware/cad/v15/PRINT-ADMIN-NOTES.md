# v15 — H2D Pro / generic PETG / 0.4 mm

Use all v15 parts together. The nine-STL package contains exactly nine installed pieces from seven models. The seven Bambu Studio projects also contain nine instances: 05 and 06 each have two. Models are in millimetres and already oriented. Do not auto-orient or scale them.

These are reviewed slicing projects, not a physical fit or warp qualification. Open them in Bambu Studio, select the actual PETG, installed 0.4 mm nozzle and plate, calibrate flow and flow dynamics for that filament, review the preview, then re-slice. No print was sent. The material is ordinary PETG, not PETG HF or PETG-CF.

## Geometry and fit allowances

| Interface | v15 nominal CAD value |
| --- | --- |
| Front face | 4 mm, increased from 2 mm; local hidden dome relief leaves 2.6 mm |
| Long captured side slides | 0.30 mm per mating face / 0.60 mm total gap |
| Camera guide | At least 0.30 mm running clearance |
| Camera bottom flange | 0.30 mm perimeter clearance |
| Side friction fingers | Four 1.2 × 1.2 mm sections, rounded 1 mm slots, 0.10 mm nominal preload |
| M2 / M3 / M5 clearance holes | 2.6 / 3.6 / 5.8 mm diameter |
| M2 / M3 / M5 heat-set pilots | 3.2 / 4.0 / 6.4 mm diameter; 5.5 / 6.7 / 10.5 mm depth |
| Pi locating pins | 2.35 mm diameter, 2 mm total projection, 0.2 mm tip chamfer |
| Panel and bottom-flange bed edges | 0.3 mm × 45° chamfer |

Clearance is designed space, not the printer's accuracy specification. The four flexible contacts replace six rigid lands. They have no hooks or snap action; captured rails and a bottom stop locate the panel. Friction/pull force and long-term PETG relaxation have not been measured. Keep the finger slots clear when removing supports. The thicker panel has matching deck/roof relief, and its full 250 mm upward travel was collision-checked.

## Heat-set hardware

Use **11 ruthex RX-M3x5.7**, **4 RX-M2x4** and **2 RX-M5x9.5** inserts. Their maximum knurl diameters are 4.6, 3.6 and 7.1 mm respectively. The printed pilots above follow the [ruthex RX datasheet](https://www.igo3d.com/mediafiles/Sonstiges/Ruthex/ruthex_Datenblatt_RX-Serie.pdf); they intentionally interfere with the knurls. Do not add the slide clearance to these holes or cold-press the inserts. Short, VORON and UNC insert variants require different holes.

Use **11 M3 × 8 socket-head screws + 11 M3 flat washers**, **4 M2 × 6 socket-head screws**, and **2 M5 × 30 male star knobs**. There are no captive nuts or printed threads. M3 screws share one length; the camera PCB needs M2 for its 2.2 mm mounting holes. The panel remains a friction slide with no screw. See the [v15 hardware guide](../../docs/hardware/v15/README.md) for Amazon links and allocation.

Remove supports first. Install all 17 inserts on the empty printed parts, before pads/electronics/straps: two M3 into the housing keeper bosses from the open front; two M3 into each clamp's top face; one M5 into each lower jaw from its **upper, shoe-facing surface**; two M3 into the carrier shelf from above; three M3 into the carrier's dome face; and four M2 into its PCB support faces. Keep each insert straight and flush, using a matching heat-set tip and the insert maker's PETG procedure; let it cool before fitting screws. Modeled tip corridors are clear, but iron-handle clearance and actual insertion/pullout behavior are untested.

## Slicing setup and warping

The projects were sliced with official **Bambu Studio 02.09.01.70**, **Bambu Lab H2D Pro 0.4 nozzle**, **Generic PETG @BBL H2DP**, and a modified 0.20 mm Standard process. Standard-volume nozzles are selected, one PETG filament is used, and all modeled extrusion paths including brims fit inside the shared 300 × 320 mm nozzle area. The largest model is 214 × 250.5 × 97.4 mm before supports/brim.

- 0.20 mm layers, four walls, six top/bottom layers, 25% gyroid. Clamps and shoes use six walls / 40%; their projects each contain two copies.
- Outer walls 60 mm/s, inner walls 100 mm/s, first layer 25 mm/s and first-layer infill 40 mm/s. The generic profile caps flow at 12 mm³/s.
- Textured PEI baseline: 255°C nozzle, 70°C bed, inherited from Bambu's generic PETG profile. These are starting settings: reconcile them with the actual spool's temperature range and calibration. The generic 0.95 flow ratio is not a measured value for your spool.
- Auxiliary side fan off to avoid uneven cooling; ordinary part/overhang cooling remains enabled. Active chamber heating is off. Do not use the printer's maximum chamber temperature as a PETG target.
- 10 mm outer brims on housing, panel, carrier and lens housing; 5 mm on keeper, clamps and shoes. Brim gap 0.15 mm. Slicer elephant-foot compensation is 0.10 mm in addition to the two modeled edge chamfers.
- The housing retains 18 mm outside corner radii, the panel retains rounded bottom corners, and clamp roots retain their 4 mm fillets and triangular reinforcement. The face thickens uniformly; its small camera recess has rounded shoulders. Rounded corners, supported orientation and brims reduce lifting risk, but cannot guarantee a flat 250 mm print.
- Start with a clean, properly prepared plate and dry PETG according to the filament maker. Avoid drafts and abrupt cooling; let the plate cool before removing the large housing/panel. Keep the manufacturer's normal PETG ventilation practice rather than deliberately heat-soaking the chamber.

## Orientation and support removal

| Part | Orientation already in STL/project | Supports and access |
| --- | --- | --- |
| 01 Housing | Glass-facing back down | Snug normal supports under the lower rear wall, which starts 2 mm above the bed; rear logo, step openings and other overhangs. Remove through the open front/rear step and 52 mm knob pockets. Do not extend the lower rear wall to the glass: it would encroach on the measured door boundary. |
| 02 Panel | Logo/exterior down | Supports beneath recessed logo, thin side tongues/fingers and camera T-guide lips. Small-overhang filtering is disabled for this part. Peel carefully without bending the fingers; clear their 1 mm slots. |
| 03 Pi keeper | Broad flat face down | No supports. |
| 04 Camera carrier | Flat X side down | Supports under side-facing shelves/backplate details. Clear all insert pilots and the ribbon guide before heating inserts. |
| 05 Clamps, two | Broad side down | No supports; small horizontal pilot roofs bridge. The C-shaped load path stays in the layer plane. Remove loose bridging residue without enlarging the insert pilots. |
| 06 Shoes, two | Pad face down | No supports. Clean the blind metal-stud seat. |
| 07 Lens housing | Flat service flange down; cavity up | Supports under the expanding spherical surface, optical flare and screw-access bosses. Remove through the open rim, lens mouth and three 8 mm access holes before installing the PCB. |

Supported projects use a 40° Bambu threshold, snug normal supports, 0.20 mm top/bottom separation, 0.35 mm XY separation and three top interface layers. The half-dome is intentionally retained: its lower curvature needs support. The rear and front logo recesses contain support below their first ceiling layers; paint fill can hide minor support texture. Yellow faces in Fusion indicate optional paint, not a second print material.

Seven projects sliced successfully with no plate warnings; actual extrusion-path reviews are included alongside each project. Estimated full set: approximately **37.23 hours / 906.8 g**, including brims/supports and the duplicate clamps/shoes. This is a slicer estimate, not a measured job; leave material for setup and retries.

Before installation, remove all support/brim residue from mating faces, install the specified heat-set inserts, check panel travel and verify the actual cable/lens dimensions. Use the v15 assembly procedure and existing independent tether. Insert pullout, loaded clamp retention, PETG creep, real fit/warping, optics and the complete CSI connector route remain untested. No coupons are included.

Sources: [official H2D Pro machine profile](https://github.com/bambulab/BambuStudio/blob/v02.09.01.70/resources/profiles/BBL/machine/Bambu%20Lab%20H2D%20Pro%200.4%20nozzle.json), [generic PETG H2DP profile](https://github.com/bambulab/BambuStudio/blob/v02.09.01.70/resources/profiles/BBL/filament/Generic%20PETG%20%40BBL%20H2DP.json), [inherited generic PETG base](https://github.com/bambulab/BambuStudio/blob/v02.09.01.70/resources/profiles/BBL/filament/Generic%20PETG%20%40base.json). Exact inherited source hashes and resolved settings are in `slicer/`.
