# v19 — mounting and assembly

The electronics carrier comes out through the rear as one piece. Mount the Pi and battery with the carrier on the bench; two screws facing the rear then secure the loaded carrier to the case. Two flat runners support its weight and locate it while the screws are tightened.

![Four Pi screws accessible on the bench](../../../cad/v19/pi-bench-mounting.png)
![Loaded carrier](../../../cad/v19/carrier-loaded-rear.png)

## Hardware

Hardware counts and screw lengths are unchanged from v18:

| Hardware | Quantity | Use |
| --- | ---: | --- |
| M2.5 × 10 socket screws + RX-M2.5x5.7 inserts | 4 each | Four Pi mounting holes, 58 × 49 mm pattern |
| M3 × 16 socket screws + M3 washers | 2 each | Rear-facing carrier retainers |
| M3 × 10 socket screws + M3 washers | 9 each | Four clamp mounts, two camera shelf mounts, three camera-block mounts |
| M2 × 8 socket screws + RX-M2x4 inserts | 4 each | Camera PCB |
| M3 heat-set inserts | 11 | All M3 joints; 4.7 mm through pilots, assumed 5.7 mm insert length |
| M5 × 30 knobs + RX-M5x9.5 inserts | 2 each | Clamp adjusters |

Retain the two 10 mm battery straps, six rubber pads, shoe-retaining loops and independent tether. [Existing hardware links](../v18/README.md#hardware) cover these unchanged sizes; no new purchase was made. Actual M3 insert OD/model remains unspecified.

## Insert installation

Install inserts in empty, supported printed parts before fitting electronics. All pilots are through the local mount. The **two case M3 inserts now enter from the open rear**, and the **four Pi M2.5 inserts enter from the PCB-facing side of the carrier**. These entries are deliberately reachable with a straight tool. Clamp and camera insert entry directions remain as in v18.

- Case M3: 4.7 mm pilots; insert from Y42 toward the front.
- Carrier M2.5: 4.0 mm through pilots in 9.2 mm standoffs; insert from the PCB face.
- Camera M2: 3.2 mm pilots in 7.5 mm bosses.
- Clamp M5: 6.4 mm pilots through 12 mm jaws.

## Assembly

1. Fit the clamps to the empty case with four M3 × 10 screws and washers. Use a short 2.5 mm hex key through the open rear. Fit pads, shoes and knobs.
2. Assemble the camera on the bench: four M2 × 8 screws attach its PCB to the carrier; connect the ribbon; three M3 × 10 screws attach the camera block. Feed this module upward through the bottom and secure its shelf with two M3 × 10 screws and washers, reached through the roof opening.
3. With the electronics carrier outside the case, place the Pi on its four standoffs. The component side and all four screw heads face outward. Install four M2.5 × 10 screws directly into the inserts. No keeper, locating pins, sideways screws or inaccessible internal nuts are used.
4. Thread the two straps through the carrier's slots while its underside is accessible. Place the battery between its low stops, with the cable end facing the Pi's USB-C side. Fasten both straps and connect the 185 mm USB lead. The Pi sits in front of the battery; both move together.
5. Support the loaded carrier about 70 mm behind its seated position and connect the approximately 290 mm camera ribbon. Feed its slack into a broad loose bend in front of the Pi as the carrier goes in. Keep it clear of runners, screws and lid rails. The provisional length budget is about 277 mm at that service position, including 35 mm of end/routing allowances; actual twist, stiffeners and latch access need a physical fit check.
6. Slide the carrier straight through the open rear, resting its flat base on the two support runners. Tighten the two visible M3 × 16 screws and washers beside the battery with a straight driver. The battery can remain strapped in throughout this step.
7. Slide the rear lid down its matching 45° rails, then mount the unit on the frame and attach the tether.

## Service

Unmount the unit from the glass and slide the rear lid up. Remove the two rear-facing carrier screws. Support the carrier and pull it rearward about 70 mm, stopping sooner if the ribbon becomes taut. Disconnect the camera ribbon at the now-exposed Pi connector before moving farther. The USB connection, Pi, battery and straps stay together. On the bench, undo the straps to lift the battery out, or remove the four Pi screws directly.

Remove the electronics carrier before reaching the camera shelf screws through the roof. The camera block and PCB are serviced on the bench. This order avoids trying to reach shelf screws past the Pi's connectors.

Twelve carrier, cable, screw and assembly motions plus 29 driver/handle envelopes pass CAD checks, following the stated assembly order. Those checks use simplified reference electronics and stated tool sizes. Physical fit, heat-set retention, load, optics, full CSI routing and printer behavior still require a prototype. [CAD and reports](../../../cad/v19/) · [Print notes](../../../cad/v19/PRINT-ADMIN-NOTES.md).

[Ribbon length budget and assumptions](../../../cad/v19/ribbon-service-budget.json). The connector position is estimated from the [official Pi 4 mechanical drawing](https://datasheets.raspberrypi.com/rpi4/raspberry-pi-4-mechanical-drawing.pdf); a full flexible ribbon simulation is not claimed.
