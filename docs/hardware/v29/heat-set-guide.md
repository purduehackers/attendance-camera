# v29 heat-set inserts and assembly

This matches the current thin magnetic enclosure and the Ktehloy insert dimensions used in its CAD. Check the actual kit against the table before installation. The inserts melt into the **printed plastic**; screws pass through the case or PCB and thread into those inserts. The main cover and camera cap use glued magnets.

**Camera pod compatibility check, 2026-12-09:** the different 600+7-piece insert kit shown in `IMG_5893.HEIC` lists M3 outside diameter **4.2 mm**, and M2 outside diameter **3.0 mm** with only **2 or 3 mm lengths**. These are not the pod's specified M3 L6 D5 and M2 L4 D3.2 inserts. In particular, the 4.2 mm M3 inserts are smaller than the existing 4.7 mm pilot holes and cannot make the intended heat-set interference fit. The box's M3 x 6 matches the length only. Use inserts matching the table below to retain the already printed pod; using this other kit requires a separately checked fit/design change. Do not follow the heating steps below with the undersized M3 inserts.

## Sort the hardware

`L` is insert length; `D` is its outside diameter. Screw length is measured **under the head**, not including the head. All dimensions below are millimetres.

| Joint | Inserts | Screws | Printed pilot | Installation side |
|---|---|---|---|---|
| Hooks to case | **4 × M3, L6, D5** | **4 × M3 × 10** | **4.7** | Two inserts in each hook's flat case-facing surface. Screws enter from inside the case. |
| Camera pod to case | **2 × M3, L6, D5** | **2 × M3 × 10** | **4.7** | Inserts go in the pod's flat case-facing end, either side of its ribbon passage. Screws enter from inside the case. |
| Raspberry Pi | **4 × M2.5, L4, D3.5** | **4 × M2.5 × 10** | **3.2** | Insert from the PCB seating face of each of the four case standoffs. |
| Camera PCB | **4 × M2, L4, D3.2** | **4 × M2 × 8** | **2.9** | Insert from the PCB seating face of the four small standoffs inside the pod. |
| Clamp adjustment | **2 × M5, L10, D7** | **2 owned M5 × 30 knobs** | **6.6** | Insert downward from the upper face of the lower jaw, inside the hook opening. The knob screws upward from underneath. |

Installed total: **16 inserts**, 14 socket screws and two knobs. Allow one extra M3 insert for the fit coupon. Use the M2/M2.5 screw kit for the small board screws; an M3 screw is not a substitute. Confirm the insert bin's **thread, length and outside diameter** together. The pilot values are existing CAD dimensions, not instructions to drill them out.

## Heat-setting, one insert at a time

Use a temperature-controlled soldering iron or insert press, a suitable insert tip, tweezers, a flat metal finishing tool and a firm heat-resistant support. A Pinecil works with a compatible tip. Do this on empty printed parts, before installing boards, the battery or magnets.

1. **Practise on the printed coupon.** Its small through-hole is the 4.7 mm M3 pilot. The three large pockets test magnets; the middle pocket is the design's 10.4 mm size. The coupon does not test the M2, M2.5 or M5 fits.
2. **Start the iron at 250 °C.** This is a starting point derived from your 240 °C PETG print setting plus 10 °C, not a validated setting for your particular iron. CNC Kitchen and Prusa recommend approximately 10–20 °C above printing temperature. Test on the coupon and adjust if necessary. [Prusa installation guidance](https://www.prusa3d.com/product/threaded-inserts-set-standard-200-pcs/)
3. Turn the part so the insert hole points straight up and support the surrounding boss. Place the insert squarely at the entrance; if it has a reduced-diameter lead-in, that end enters first. Heat the brass with gentle, steady pressure. Let softened plastic admit it; don't force it cold.
4. Stop heating just short of the final depth, withdraw the iron straight, then use the flat tool to finish the insert flush and hold it briefly while the plastic sets. Avoid a raised ring on a PCB seat or mating face. Larger M5 inserts need more heat transfer; use a well-fitting tip rather than pushing harder. [CNC Kitchen installation technique](https://www.cnckitchen.com/blog/tips-and-tricks-for-heat-set-inserts)
5. Let it cool fully before testing a screw. Start the screw by hand. It should turn freely without rotating the insert. Stop if the insert tilts, spins or lifts.

**Depth matters:** these parts have through-holes or extra space behind the insert. That does not mean pushing the insert through the whole part. Seat it at the surface in the table above. For the camera, all four insert tops must finish level with the PCB support faces. For the hooks and pod, no brass should protrude above the case mating face.

## Assemble in this order

1. **Clean and dry-fit.** Remove brims and local supports from the pod, cap, shoes and hooks. Check the pod against the case and the covers against their rims before installing hardware. Keep the existing hole sizes.
2. **Install every insert while the parts are separate.** You can prepare the pod from your first print now: four M2 inserts in its camera standoffs and two M3 inserts in its case-facing end. The cap and pressure shoes take no heat-set inserts.
3. **Glue the magnets after heat-setting and cooling.** Use your 10 × 3 mm discs: eight for the main cover/case (four pairs), four for the camera cap/pod (two pairs). Dry-pair and mark polarity before gluing; opposing faces must attract. The 10.4 × 3.15 mm pockets leave room for adhesive. Keep discs at or below the seating surface and adhesive off the rims. Cure with the covers apart, following the adhesive's instructions. Do not heat-set magnets.
4. **Mount the hooks and thread the straps.** Put two M3 × 10 screws through the case into each hook. Start both loosely, seat the hook flat, then snug them by hand. Thread both battery straps through the rear slots before the battery blocks access.
5. **Attach the pod.** Pass the free ribbon end through the matching passages, seat the locating register and bring the flat pod end flush against the case. Fit the two remaining M3 × 10 screws from inside the case. The ribbon must not be caught in the joint.
6. **Fit the boards.** With the cap off, connect the camera ribbon, place the board on its four standoffs with the lens in the aperture, and use four M2 × 8 screws. Connect the Pi end of the ribbon and mount the Pi with four M2.5 × 10 screws. Start all four screws loosely before tightening evenly. Stop at snug: the PCB should lie flat without bending. Do not add washers or spacers unless you also check the changed screw engagement and clearances.
7. **Strap in the battery.** Its ports face inward toward the Pi. Each strap passes through one upper and one lower rear slot, around the back of the case and around the pack. Tighten enough to prevent sliding without deforming the pack. Connect the 185 mm USB-C lead and leave the ribbon unpinched.
8. **Close and mount.** Insert the camera cap's two front tongues, then lower its rear onto the magnets. Seat the main cover straight on. Fit each M5 knob from below, its pressure shoe above, and the rubber contact pads. Hand-tighten against the measured frame; metal must not bear directly on the glass. Check the image, focus, cable slack and retention before leaving it mounted.

![Current pod and cap arrangement](../../../cad/v29/pod-exploded.png)

Use a hand driver throughout. If a screw gets tight before its head seats, stop and check alignment, debris, insert depth and screw length instead of tightening harder. An insert that turns in the plastic needs correction before the joint carries load.

Hardware quantities and installation locations were checked against `cad/v29/hardware.json`, the v29 source and the retained clamp geometry. Physical insert fit, magnet bonding and clamp retention still need checking on these actual prints.
