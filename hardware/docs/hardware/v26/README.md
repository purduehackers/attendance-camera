# v26 hardware and assembly

Use the [current CAD](../../../cad/v26/README.md) and [printer-specific instructions](../../../cad/v26/PRINT-ADMIN-NOTES.md). The camera carrier is now two pieces: **04A mounting spine** and **04B round camera plate**. The case exterior and glass-side sliding lid retain the approved shape.

## Hardware totals

| Hardware | Quantity | Use |
|---|---:|---|
| M3×L6×D5 inserts; 4.7 mm pilots | 13 | Clamp shelves, camera shelf/block, rear carrier, new plate/spine joint |
| M2×L4×D3.2 inserts; 2.9 mm pilots | 4 | Camera PCB |
| M2.5×L4×D3.5 inserts; 3.2 mm pilots | 4 | Raspberry Pi |
| M5×L10×D7 inserts; 6.6 mm pilots | 2 | Clamp knobs |
| M3×10 socket screws | 11 | Four clamps, two camera shelf, three camera block, two new joint |
| M3×16 socket screws | 2 | Rear-facing electronics carrier |
| M3 flat washers | 13 | All M3 screw stacks |
| M2×8 socket screws | 4 | Camera PCB |
| M2.5×10 socket screws | 4 | Raspberry Pi |
| Owned M5×30 knobs | 2 | Doorframe clamping |

Insert dimensions match the [Ktehloy kit already selected](https://www.amazon.com/dp/B0CLKDPN65). New joint adds only two M3 screws, washers and inserts. Battery straps and rubber pads carry over from the existing assembly. Reference hardware in Fusion is not printable geometry.

## Camera module

1. Remove supports/brims, then install all inserts in the empty pieces. The round plate receives three existing M3 camera-block inserts, two new M3 joint inserts and four M2 camera inserts. Insert M3s from its flat back; M2s enter through the four wider access wells. The spine receives its two original upper-shelf M3 inserts.
2. Attach the camera PCB to the four standoffs on the opposite face of 04B with M2×8 screws. The lens points away from the plate. Connect the ribbon while the camera connector is accessible.
3. Engage the two locating tabs on 04A in the plate's two rectangular through-slots. The spine's feet sit flush on the plate's back. Add two M3×10 screws with washers from above the feet. Tighten using a short L-shaped hex key from the open rear side. Do not use the screws to force misaligned tabs into place.
4. Route the ribbon from the rounded plate opening through the low window between the spine feet, then upward in the open-back center channel. Keep a broad, uncreased turn. Check the actual connector and ribbon before closing the module; the full flexible cable route has not been physically tested.
5. Fit 07 over the PCB and lens. Its three M3×10 screws and washers enter through the existing underside driver wells into 04B. Confirm the lens remains unobstructed.
6. Install the complete camera module into the case and fasten the upper shelf using its two original M3×10 screws and washers. The electronics carrier must be out for this access.

![Exploded carrier joint](../../../cad/v26/carrier-exploded.png)

## Remaining assembly

Fit the two clamps using four M3×10 screws and washers, then knobs, pressure shoes and rubber pads. On the bench, fasten the Pi to 03 with four M2.5×10 screws; strap the battery with its ports facing inward and connect the supplied approximately 185 mm USB-C lead. Connect the approximately 290 mm camera ribbon with the tray accessible, then seat the tray and tighten the two rear-facing M3×16 screws and washers. Slide the rear glass-side lid into its matching rails.

Disconnect the CSI ribbon before withdrawing the tray fully. The earlier 70 mm connected-withdrawal estimate has not been revalidated with the new ribbon route. Native rigid-part/tool checks pass, but physical fit, insert pullout, bridge quality and loaded clamp performance remain untested.
