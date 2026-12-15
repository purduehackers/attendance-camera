# v28 assembly and retention

The old large rear opening was a cable/service channel, the triangular holes were strap passages, and the raised slab was a camera roof attached to the main cover. v28 encloses the cable route and gives the camera a flush service cap. The later peaked ribbon passage is replaced by a low rounded slot. Battery shelves, small locating blocks and internal strap loops are removed; two belts run through four simple 14 × 3 mm rear slots. The side and top slots provide intended Pi intake/exhaust ventilation; airflow has not been thermally tested.

## Hardware

| Hardware | Quantity | Fit |
|---|---:|---|
| Existing TRYMAG discs | 12 | 10 × 3 mm; 10.4 mm pockets, 3.15 mm deep |
| M3 × 10 socket screws | 4 | Chassis to hooks, directly on their flat seats |
| Ktehloy M3 × L6 × D5 inserts | 4 | 4.7 mm pilots |
| M2.5 × 10 socket screws | 4 | Pi 4 |
| Ktehloy M2.5 × L4 × D3.5 inserts | 4 | 3.2 mm pilots |
| M2 × 8 socket screws | 4 | Camera PCB |
| Ktehloy M2 × L4 × D3.2 inserts | 4 | 2.9 mm pilots |
| Owned M5 × 30 knobs | 2 | Frame clamping |
| Ktehloy M5 × L10 × D7 inserts | 2 | Existing 6.6 mm pilots |
| Pressure shoes | 2 printed | Fit over knob ends |
| Rubber contact pads | 6 | Existing contact positions |
| Reusable straps | 2 | Model uses 10 mm width and about 1 mm thickness; 14 × 3 mm slots allow up to about 12 mm wide straps; nominal 300 mm length leaves overlap |
| Magnet adhesive | As required | Test the actual adhesive on PETG and the magnet plating |

The existing insert sizes and purchased knobs remain compatible in the model. The cap requires four additional magnets of the same type, not a new fastener type. Magnet grade, pull force and physical fit remain unmeasured. Reference hardware and straps in Fusion are visualization/clearance geometry, not print files.

## Bench assembly

1. Print the fit coupon with the material and printer making the relevant pockets. Remove brims/local supports. Dry-fit both covers before bonding magnets; each has solid seating stops. Check the camera cap is level with its rim at the front and rear.
2. Install four M2.5 inserts in the Pi bosses and four M2 inserts in the camera standoffs of the empty chassis. Seat each flush with its PCB bearing surface. Install the four M3 and two M5 inserts in the hooks. Keep the parts empty while heat-setting and let them cool before assembly.
3. Mark magnet polarity before gluing. Bond eight discs as four opposing pairs for the main cover and four discs as two pairs for the camera cap. Keep the faces slightly recessed and cure the covers apart so attraction cannot pull uncured magnets out. Check retention with the actual PETG/adhesive/discs.
4. Attach the two hooks to the chassis with four M3 × 10 socket screws. The upper pair is above the Pi, and the lower pair is below it. A 4 mm diameter driver corridor was checked; a standard 2.5 mm hex key fits the M3 socket heads. Use this version's hooks because the upper mounting positions changed.
5. With the device unmounted, feed the camera ribbon through the concealed low passage into the case. Connect it while the camera PCB connector is accessible. Lower the lens into its aperture and fasten the PCB to all four standoffs with M2 × 8 screws. The cap is off for direct screwdriver access from above.
6. Fasten the Pi to its four integral bosses with M2.5 × 10 screws. Its location is 8 mm lower to clear the new round magnet posts; its standard hole pitch is unchanged. Route the ribbon through the open space below the battery, then between battery and Pi. Fit its actual bends and connector orientation on the bench; the small passage accepts the ribbon rather than a bulky connector housing. The route has not been physically tested.
7. Thread each strap through its upper and lower rear-wall slots. The vertical connecting length lies outside the back; the rest wraps over, in front of and underneath the battery. Hold the pack against the inside back wall, with the USB-C lead toward the Pi, then tighten both straps. There is no separate battery shelf or stop block. The CAD shows the strap paths and overlap closures. Connect the approximately 185 mm USB-C lead without pulling on the plug or pinching it behind a cover. Check that the tightened pack does not slide sideways when handling the assembly.
8. Fit the camera cap's two front tongues into their concealed seats, then lower its rear onto the magnetic lands. Its top lies flush with the rim. To remove it, lift the rear edge at the seam, using a thin plastic pick if needed, then withdraw the front tongues toward the back. The tested motion lifts the rear about 5°, pulls back 3 mm and lifts clear. Camera servicing is a bench operation with the device unmounted.
9. Seat the main cover straight on. Its lips resist sideways movement and the four round post rims set the seam; the magnets provide closing force. The 15 mm diameter posts run continuously into the back wall. The battery and both boards remain secured when either cover is removed.
10. Fit the existing M5 knobs, shoes and rubber pads. On the bench, check power, focus, the entire camera image, cover retention and operating temperature. Then mount to the measured frame and hand-tighten the padded knobs. Check the loaded printed mount for movement before leaving it installed.

## Validation scope

The current CAD checks hard-part collisions, all pilot bores, plastic surrounding the inserts, both cover removal paths, camera-cap seating at the front and rear, all twelve screw-driver approaches, the four strap slots and their modeled belt paths, the full-depth magnet posts, and the nominal lens cone. The through bores behind the Pi are intentional hardware access; other openings are the rear strap slots, grouped ventilation, and concealed ribbon passage. No large rear access opening remains.

The closed back reduces the former open ventilation area, so thermal performance must be checked under the actual attendance workload. This is an indoor prototype; no sealing, magnet holding-force rating or structural load rating is claimed. See [research and decisions](research.md) and the included print notes.
