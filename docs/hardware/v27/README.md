# Thin magnetic attendance camera — bench assembly

The outer case and magnetic cover share a continuous rounded silhouette. The removable cover includes the front, top closure and camera-pocket roof. Hidden locating lips resist sideways movement; four magnet pairs close the seam. The camera is underneath the frame, behind the main front housing and between the hooks.

## Parts and hardware

| Item | Quantity | Use / exact fit |
|---|---:|---|
| Main chassis | 1 | Battery cradle, Pi mounts and underside camera pocket in one print |
| Magnetic cover | 1 | Black with co-printed yellow front logo |
| Doorframe clamps | 2 | Existing measured A51 / B27 / C27 / D34 / E59 mm contact profile; new chassis attachment holes |
| Pressure shoes | 2 | Existing knob contact components |
| TRYMAG 10 × 3 mm discs | 8 | Four opposing pairs; nominal 10.4 × 3.15 mm pockets |
| M3 × 10 socket screws | 4 | Chassis to clamps |
| Ktehloy M3 × L6 × D5 inserts | 4 | 4.7 mm pilots; two per clamp |
| M2.5 × 10 socket screws | 4 | Pi 4, 49 × 58 mm mounting pitch |
| Ktehloy M2.5 × L4 × D3.5 inserts | 4 | 3.2 mm pilots in chassis Pi bosses |
| M2 × 8 socket screws | 4 | Camera PCB |
| Ktehloy M2 × L4 × D3.2 inserts | 4 | 2.9 mm pilots in camera standoffs |
| Owned M5 × 30 knobs | 2 | Frame clamping |
| Ktehloy M5 × L10 × D7 inserts | 2 | Existing 6.6 mm clamp pilots |
| Battery straps | 2 | Through paired rear slots; check actual loop length and closure overlap |
| Rubber contact pads | Existing set | Frame and pressure-shoe contacts |
| PETG/nickel-compatible magnet adhesive | As needed | Test actual combination on coupon |

The existing [insert assortment](https://www.amazon.com/dp/B0CLKDPN65) dimensions are retained. Magnet dimensions come from the [user's TRYMAG listing](https://www.amazon.com/dp/B09S5SMFY4); grade and pull force are not verified. Four optional thin M3 flat washers can be used under the clamp screw heads if their OD fits the 6.3 mm relief and thickness is no more than 0.5 mm. Without a washer, M3 screw penetration past the clamp entrance is 6.5 mm into an 8 mm pocket; a 0.5 mm washer leaves 6 mm. No washer stack is modeled at the Pi or camera.

## Assembly order

1. Print and check the magnet/insert coupon in the final material and printer. Remove local supports and brims from the full parts. Dry-fit the cover before adhesive or electronics: it should come away straight toward the room, without bowing or forcing the top into place.
2. On the empty chassis, install the four M2.5 inserts from the Pi-facing boss ends, and the four M2 inserts from the camera PCB seating ends. Seat them flush without melting the mounting surfaces out of level. Install each clamp's two M3 inserts from its front spine and its M5 insert from the original accessible side. Let the plastic cool before installing screws.
3. Mark all four magnet pairs for polarity before bonding. Bond one disc into each chassis and cover pocket, testing that corresponding faces attract. Keep the disc faces below the mating planes. Let the adhesive cure with the cover separated so the opposing magnets cannot pull uncured discs out. Test retention and peeling at the hidden bottom thumb recess.
4. Fit the camera on the bench with the device **unmounted**. Connect its ribbon while the connector is exposed. Put the lens through the downward aperture and fasten the board to the four standoffs with M2 × 8 screws. The roof is absent while the cover is off, giving direct access from above. The real doorframe obstructs this screwdriver approach after mounting.
5. Fasten the Pi directly to the four integral bosses with M2.5 × 10 screws. Its USB-C/HDMI side faces inward toward the battery; the large USB/Ethernet connectors face down. All four screw positions have a checked front driver corridor with the cover removed.
6. Attach the two clamps to the chassis using the four M3 × 10 screws from inside the case. Fit the battery **after** these screws, since the pack covers the left lower attachment. Add the existing M5 knobs, pressure shoes and contact pads.
7. Thread two straps through the paired rear slots and secure the battery onto its two floor-connected rails, with the cable/ports toward the Pi. Measure the loops before cutting straps: the slot spacing and required closure overlap matter. Connect the approximately 185 mm USB-C lead through the internal service gap, and route the camera ribbon without a sharp fold at either connector. Leave slack for unplugging; a shorter ribbon is allowed, but choose its length from this physical route.
8. Run the electronics on the bench. Check the full camera image for edge obstruction and manual focus. Present the cover straight on: its camera roof slides into the rear pocket while the top and locating lips seat. Confirm the magnets hold a uniform seam without pressing on cables or the boards.
9. Only after checking the loaded assembly, fit the hooks to the measured frame and tighten the padded knobs by hand. Test heat, clamp movement/creep and magnetic cover retention under the real operating conditions before leaving it installed.

## What changed and what still needs proof

There are six installed black prints and twelve board/chassis screws, plus the two existing knobs. The separate camera block, camera carrier/spine, electronics carrier and sliding lid are gone. The camera board and battery remain secured when the magnetic cover is removed.

This thin layout is below the glass area; the former tall glass-facing logo panel has not been carried into it. The front yellow logo remains. It is an open, ventilated indoor prototype, with a concealed rear service channel, not a sealed outdoor enclosure.

Digital checks cover rigid collisions, bore clearances, insert surround, cover removal at six sampled positions, front Pi driver access, and a conservative 160° cone from the reference lens nose. They do not establish magnet pull strength, adhesive durability, actual cable flex, PETG dimensional accuracy, thermal performance or clamp load capacity. The camera entrance pupil and actual lens extension still need a live-view check. See [research and design decisions](research.md) and the included print notes.
