# v27 design research and decisions

Reviewed 2026-12-08. This is a functional PETG prototype, not a strength or production certification. Source guidance is separated from the dimensions and choices made for this model.

| Topic and primary source | What it establishes | Application to this design |
|---|---|---|
| [Prusa: modeling for FFF](https://help.prusa3d.com/article/modeling-with-3d-printing-in-mind_164135) | Orientation affects surface finish and strength. Short bridges differ from unsupported islands. Splitting can improve both print quality and structure. | Chassis prints upright, open front/top. Cover prints face down; its top and camera roof grow vertically. Clamps remain separate so their C-shaped load path can lie in the layer plane. |
| [Prusa: warping](https://help.prusa3d.com/article/warping_2011) | Shrinkage, adhesion and cooling matter; brims increase contact. | Broad continuous floor, restrained wall thickness, rounded plan corners and a removable brim. No promise that PETG cannot warp. |
| [K&J: magnetic closures](https://www.kjmagnetics.com/blog/magnetic-closures) | Attraction falls with separation; the needed force is application dependent. | Four opposing pairs with approximately 0.4 mm nominal face gap, rather than magnets hidden behind thick plastic. Actual retention must be measured. |
| [K&J: magnetic forces](https://www.kjmagnetics.com/blog/magnetic-forces) | Resistance to sideways sliding is different from normal pull force and depends on friction. | Cover registration lips and a bottom seat carry shear. Magnets close the cover; they do not support the battery or suspended device. |
| [K&J: gluing magnets](https://www.kjmagnetics.com/blog/sticky-business-how-to-glue-neodymium-magnets) | Clean surfaces, correct adhesive and surface preparation affect bond strength; compatibility differs by plastic. | Accessible adhesive pockets, clearance instead of force-fitting brittle discs, cure away from the mating magnets. Adhesive must explicitly suit PETG and nickel; test the coupon first. No assertion that an arbitrary epoxy works on PETG. |
| [TRYMAG listing supplied by user](https://www.amazon.com/dp/B09S5SMFY4) | ASIN B09S5SMFY4 is indexed as 50 discs, nominal 10 mm diameter × 3 mm thick. Amazon direct access failed; [matching ASIN retail listing](https://www.galleon.ph/product/trymag-small-10x3mm-rare-earth-magnets-50pcs-strong-neodymium-tiny-round-fridge-magnets-for-whiteboard-refrigerator-diy-kitchen-office-B09S5SMFY4) corroborates dimensions. | Nominal 10.4 mm pockets, 3.15 mm deep. A coupon includes 10.2/10.4/10.6 mm alternatives. Magnet grade and pull force are unverified. |
| [Raspberry Pi official mechanical drawing](https://pip.raspberrypi.com/categories/545-raspberry-pi-4-model-b) | The Pi board, mounting pattern and connector envelope must drive enclosure design. | Reused the current reference solids; four M2.5 mounts retain the 49 × 58 mm pitch. Pi rotated so USB-C faces the battery/service gap. |
| [Raspberry Pi thermal documentation](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#frequency-management-and-thermal-control) | Pi models manage heat by throttling; Pi 4 is not exempt. | Open rear service channel plus side intake/top vents. Thermal behavior in this enclosure remains untested under the actual attendance workload. |
| [Waveshare Camera G](https://www.waveshare.com/product/RPi-Camera-G.htm) | 25 × 24 mm board, 160° diagonal fisheye view, manual focus; standard 15-pin ribbon. | Camera is behind the front housing, between clamps, facing down. Lens nose is at the lowest housing plane, slightly below knob bottoms. A conservative circular 160° cone is checked, but actual entrance-pupil and lens measurements are still required. |
| [E3D A1 support](https://e3d-online.com/pages/bambu-lab-a1-support-obxidian-nozzle) | Published A1 high-flow figures name PETG-HF, not PETG Basic. | Use the existing conservative PETG Basic baseline rather than applying PETG-HF's advertised flow to this spool. Small parts remain assigned to the A1 Mini. |

## Errors this revision is intended to prevent

- A low camera tucked between knobs can see the knobs: lens placement is checked against their complete geometry, not only the frame underside.
- A permanently closed ceiling would need internal supports: it belongs to the removable cover.
- Raised battery shelves would print in midair: two floor-connected rails support the battery directly.
- An enclosed roof above the rear ribbon passage would be a long bridge: the channel remains open behind the unit for access and ventilation.
- Magnet pockets on an upright wall would have circular unsupported ceilings: only their hidden upper clearance gets a teardrop relief. The magnet seating diameter is unchanged.
- Magnets alone can slip sideways or pull from their glue: lips take lateral loads; coupon and retention tests remain necessary.
- Forcing a four-part concept could orient integrated hooks badly: two separately printed hooks preserve the measured profile and layer orientation.
- Heat-set geometry is insert specific: M3 4.7 mm, M2 2.9 mm, M2.5 3.2 mm and existing M5 6.6 mm remain explicit parameters.

## What digital checks cannot settle

Measure actual magnets and lens extension; print the small fit coupon first. Check adhesive retention and polarity, real PETG clearances, loaded clamp deflection/creep, battery access/strap length, cable bending and live camera view. Run the Pi in the closed case while monitoring temperature. Generated support amounts and geometric clearances are evidence about the model, not proof of physical print quality.
