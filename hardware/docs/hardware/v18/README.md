# v18 — chamfered case

The front perimeter now has a 3 mm, 45° chamfer. Exposed side cutouts have 0.5 mm edge breaks. Hardware, rails and mounting dimensions are unchanged from v17.

The large front is integral with the case; the glass-side electronics panel is the sliding lid. Stacking the Pi in front of the battery reduces width to 168 mm. The existing straps stay, the battery's cable end faces right toward the Pi USB-C port, and the camera block has an internal spherical cavity with an opaque collar close to the lens. Frame dimensions remain A=51, B=27, C=27, D=34, E=59 mm.

Use the [Fusion archive](../../../cad/v18/attendance-camera-v18.f3d), [STEP assembly](../../../cad/v18/attendance-camera-v18.step), [print notes](../../../cad/v18/PRINT-ADMIN-NOTES.md) and [seven Bambu Studio projects](../../../cad/v18/slicer/). All parts must be v18. There are nine black installed pieces and four flush yellow logo bodies. Co-print each logo with its host, using the aligned 3MF assembly.

![Rear access with battery visible](../../../cad/v18/rear-open.png)
![Standard Pi mounting tray](../../../cad/v18/pi-mounts.png)

The rail side slots are removed: the Pi tray is narrower at its mounting ears. Both rail slopes continue through the rounded top. The camera rear flange is filled to the same height as the surrounding block, while the 52.6 mm knob/finger cutouts remain. [Native rail cross-section](../../../cad/v17/rail-section.png).

## Hardware

| Item | Quantity | Allocation / Amazon link |
| --- | ---: | --- |
| M3 × 10 socket-head screws | 9 | Four clamp mounts, two camera shelf mounts, three camera-block mounts. [Amazon size search](https://www.amazon.com/s?k=M3+x+10+socket+head+cap+screws) |
| M3 × 16 socket-head screws | 2 | Pi-tray side mounts, moved inward to clear the uninterrupted rails. [Amazon size search](https://www.amazon.com/s?k=M3+x+16+socket+head+cap+screws) |
| M3 flat washers, 3.2 ID × 7 OD × 0.5 mm | 11 | One per M3 screw. [Amazon size search](https://www.amazon.com/s?k=M3+flat+washer+3.2+7+0.5) |
| M2.5 × 10 socket-head screws | 4 | Pi PCB, no washers. [Amazon listing](https://www.amazon.com/dp/B0D7S1CFY4) |
| M2 × 8 socket-head screws | 4 | Camera PCB, no washers. [Amazon size search](https://www.amazon.com/s?k=M2+x+8+socket+head+cap+screws) |
| M3 heat-set inserts for the specified 4.7 mm pilot | 11 | 5.7 mm length assumed for screw stack. Actual product/knurl OD remains unspecified; no replacement product is asserted compatible. |
| ruthex RX-M2.5x5.7 | 4 | Pi tray, 4.0 mm through pilots. [Amazon exact-model search](https://www.amazon.com/s?k=ruthex+RX-M2.5x5.7) |
| ruthex RX-M2x4 | 4 | Camera carrier, 3.2 mm through pilots. [Amazon exact-model search](https://www.amazon.com/s?k=ruthex+RX-M2x4) |
| ruthex RX-M5x9.5 | 2 | Clamp lower jaws, 6.4 mm through pilots. [Amazon exact-model search](https://www.amazon.com/s?k=ruthex+RX-M5x9.5) |
| M5 × 0.8 × 30 male knobs, 25 mm head | 2 | Existing clamp adjusters. [Existing uxcell listing](https://www.amazon.com/dp/B0DNK86K61); current listing availability not verified. |

There are **21 heat-set inserts**, no loose nuts and no printed threads. The M3 holes are **4.7 mm through**, as requested. The previous v15 RX-M3x5.7 recommendation is superseded: it is not specified for these holes. M3 references in the CAD show the seat locations, not an actual knurl shape or confirmed insert fit. The M3 insert's outer diameter and length still need to agree with the purchased part; no physical pullout strength is claimed.

The M2.5, M2 and M5 dimensions follow the [ruthex RX datasheet](https://www.igo3d.com/mediafiles/Sonstiges/Ruthex/ruthex_Datenblatt_RX-Serie.pdf). The Pi mounting pattern is 58 × 49 mm, following the [official Pi 4 drawing](https://datasheets.raspberrypi.com/rpi4/raspberry-pi-4-mechanical-drawing.pdf). The Pi USB-C reference was previously too wide; its simplified outline is now 9.0 mm based on the scaled drawing, not vendor STEP geometry.

Links labeled “search” are size/model searches, not individually vetted listings. The M2.5 screw listing was readable during this update; verify the selected variant. Prices and stock are not asserted. The old screw assortment is not assumed to contain both required M3 lengths. No purchase was made.

Keep the existing two 10 mm battery straps, four 20 × 10 × 3 mm upper rubber pads, two 20 × 16 × 3 mm shoe pads, two loose shoe-retaining loops and independent roof tether. The 25 mm knob-head envelope and 52 mm finger-access pockets are preserved.

## Insert entry directions

Install on empty printed parts after support removal, with the correct heat-set tip and the insert maker's PETG procedure. Let inserts cool before assembling electronics. Every pilot is through the local boss/jaw; insertion is from the side opposite its screw.

| Part | Entry |
| --- | --- |
| 01 Case | Two M3 from the outside sidewalls, toward the inside |
| 03 Pi tray | Four M2.5 from the flat rear face, toward the PCB side |
| 04 Carrier shelf | Two M3 from the underside, upward toward the deck |
| 04 Camera block mounting bosses | Three M3 from the back of the carrier plate, toward the camera block |
| 04 Camera PCB bosses | Four M2 from the back of the carrier, toward the PCB; front-row access corridors clear the spine |
| Each 05 Clamp | Two M3 from below the upper shelf; one M5 from above the lower jaw, toward the knob |

All 21 local through-bore probes and 40 mm cylindrical tool corridors pass. Tool diameters checked are 6 mm for M2, 8 mm for M2.5/M3, and 10 mm for M5. These are tip-clearance checks on empty parts, not a simulation of molten plastic or an iron handle.

## Assembly and service

1. Print the two colored assemblies and the remaining black parts. Remove supports/brims and install inserts as above. Fit pads and attach the two clamps to the case deck with four M3 × 10 screws and washers.
2. On the bench, mount the camera PCB with four M2 × 8 screws. Connect its ribbon and lay it in the carrier groove. Fit the opaque camera block over the board/lens and attach it with three M3 × 10 screws and washers.
3. Feed the complete camera module upward through the bottom service opening. Attach its shelf under the deck with two M3 × 10 screws and washers. The roof opening provides driver access. Its bottom flange finishes flush with the case. Disconnect the ribbon and remove these two shelf screws before lowering the module for service.
4. On the bench, screw the Pi to the removable tray with four M2.5 × 10 screws. Feed the tray through the open rear and secure its two side ears with M3 × 16 screws and washers, driving from inside the case toward the sidewall inserts.
5. Connect the battery lead while the pack is accessible. Insert the battery from the rear, with its cable end to the right, then seat it on its rails and secure both straps. Route its short cable down the right-side channel, then forward to the Pi. The three modeled exit-height scenarios use about 86–144 mm of the 185 mm lead, including the plug allowance.
6. Route the remaining CSI ribbon to the Pi with relaxed bends. Its exact connector/stiffener route, actual length and component clearances still need a physical check.
7. Slide the glass-side lid down its 45° rails onto the bottom stop. It has no snap hooks or top screw. About 100 mm upward clearance is needed to disengage it; 120 mm travel was checked. Mount the complete unit on the frame, seat the padded shoes, adjust the M5 knobs evenly, and use the existing independent tether.

**Unmount from the glass for rear servicing.** Slide the lid up, release the straps, lift the pack 5 mm over its stops, and withdraw it rearward. Remove the two side screws and withdraw the Pi tray as an assembly; the four PCB screws are accessible on the bench. The CAD motion checks explicitly remove the frame/glass from these bench-service checks; rear removal through the actual glass is not claimed possible.

The retained camera module can be lowered through the bottom once the unit is unmounted. All eleven modeled service/assembly motions pass. There is no unintended assembly interference; nominal knurl/plastic overlap for the ten specified M2/M2.5/M5 inserts is intentional. M3 engagement is modeled with a 5.7 mm seat length only.

Physical print fit, warp, retention force, insert pullout, loaded clamps/PETG creep, actual lens field of view and full CSI routing remain untested. See the [print notes](../../../cad/v18/PRINT-ADMIN-NOTES.md) for slicing evidence and settings.
