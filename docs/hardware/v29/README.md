# v29 assembly and retention

The main case prints flat on its back. Its four magnet posts connect continuously to the backplate and side walls. The camera housing is a separate pod with a square, flat mating face, attached by two concealed M3 screws. The main cover and flush camera cap remain magnetic. The boards use screws and heat-set inserts; two straps hold the battery against the inside back wall.

For insert sizes, which side to install them from, iron temperature and the bench sequence, use the [heat-set and screw guide](heat-set-guide.md).

![Case and camera pod in their print orientations](../../../cad/v29/print-layout.png)

## Hardware

| Hardware | Quantity | Use / fit |
|---|---:|---|
| Existing TRYMAG discs | 12 | 10 × 3 mm; 10.4 mm pockets, 3.15 mm deep |
| M3 × 10 socket screws | 6 | Four for the hooks, two for the camera pod |
| Ktehloy M3 × L6 × D5 inserts | 6 | Four in the hooks, two in the pod; **4.7 mm pilots** |
| M2.5 × 10 socket screws | 4 | Raspberry Pi 4 |
| Ktehloy M2.5 × L4 × D3.5 inserts | 4 | Pi bosses; 3.2 mm pilots |
| M2 × 8 socket screws | 4 | Camera PCB |
| Ktehloy M2 × L4 × D3.2 inserts | 4 | Camera standoffs; 2.9 mm pilots |
| Owned M5 × 30 knobs | 2 | Frame clamping |
| Ktehloy M5 × L10 × D7 inserts | 2 | Existing 6.6 mm pilots |
| Pressure shoes | 2 printed | Fit over knob ends |
| Rubber contact pads | 6 | Existing contact positions |
| Reusable straps | 2 | Modeled 10 mm wide, about 1 mm thick, nominal 300 mm length |
| Magnet adhesive | As required | Compatible with the actual PETG and magnet plating |

Compared with v28, the additional hardware is **two M3 × 10 screws and two M3 L6 D5 inserts** from the existing kit. No additional magnets are needed. Eight black printed pieces and two yellow material regions are installed. Reference hardware, electronics, straps and pads in Fusion are not print files.

## Assembly on the bench

1. Print the fit coupon on the printer and material making the relevant pockets. Remove brims and local supports. Dry-fit the main cover, camera cap and pod-to-case joint before installing hardware. Use the matching v29 chassis, pod and shorter cap together; the v28 cover, hooks and shoes are unchanged.
2. Heat-set four M2.5 inserts into the Pi bosses of the empty case and four M2 inserts into the camera standoffs of the separate pod. Seat them flush with the PCB bearing surfaces. Put two M3 inserts into the pod's flat mating face, four M3 inserts into the hooks and the two M5 inserts into the clamp adjusters. Let the empty parts cool before fitting electronics.
3. Mark magnet polarity. Bond eight discs as four opposing pairs for the main cover and four discs as two opposing pairs for the camera cap. Keep the faces slightly recessed, keep adhesive off the seating rims and cure the covers apart. Check retention using the actual printed parts and adhesive.
4. Attach both hooks with four M3 × 10 screws from inside the case. The upper pair is above the Pi and the lower pair below it. A 4 mm diameter driver corridor is clear in the model for each M3 screw. Fit the straps through the rear slots while the back is accessible.
5. Feed the camera ribbon through the pod's low cable passage and the matching passage in the case. Seat the shallow locating register in the recess, bringing the pod's entire flat mating face against the case. Insert two M3 × 10 screws from inside the case into the pod inserts. Their heads are below the battery and remain accessible after removing the main cover. The register has 0.3 mm side/end clearance; it should not hold the mating faces apart.
6. With the camera cap removed, connect the ribbon to the camera board, lower the lens into its aperture and secure all four PCB holes with M2 × 8 screws. The screws are accessible from above. The camera continues to point down between the hooks, behind the front housing.
7. Connect the ribbon to the Pi and fasten the Pi to its four integral bosses with M2.5 × 10 screws. Route the cable below the battery and through the space between the Pi and battery. Check the actual connector orientation and bends on the bench; the passage accepts flat ribbon, not a bulky connector housing. The approximately 290 mm cable can be replaced with a shorter suitable cable after checking the physical route.
8. Each battery strap uses an upper and lower 14 × 3 mm rear-wall slot. The connecting length runs outside the back; the rest wraps around the pack inside. Hold the battery against the back wall with its USB-C lead toward the Pi, tighten both straps, and check that it cannot slide sideways. Connect the approximately 185 mm USB-C lead without pulling on either plug or pinching the cable behind a cover.
9. Insert the camera cap's two front tongues, then lower the rear onto the magnetic lands. Its top sits flush with the pod rim. To remove it, lift the rear at the seam with a thin plastic pick if needed, tilt about 5°, pull back about 3 mm and lift clear. Service the camera with the device unmounted. To remove the whole pod, first disconnect/free the ribbon, remove its two M3 screws, then pull the pod straight away from the case.
10. Seat the main cover straight on. Its locating lips resist sideways movement and its four post rims set the seam. The boards and battery remain secured with the cover removed. Fit the M5 knobs, shoes and rubber pads, then check power, focus, the full camera image, retention and operating temperature before mounting to the measured frame.

## Printing and verification

The H2D Pro prints the back-down chassis and face-down black/yellow main cover. The A1 Mini prints both hooks, both shoes, the camera cap, camera pod and optional coupon with Bambu PETG Basic and the 0.4 mm E3D High Flow ObXidian hotend. See the [print notes](../../../cad/v29/PRINT-NOTES.md) for the actual slice results and orientations.

CAD checks cover collisions, measured pilot diameters, surrounding insert material, fourteen screw-driver approaches, the strap slots, pod and cover removal, flat pod mating corners, cap seating, flat backplate and all four post-to-wall connections. Saved Fusion solids match the source volumes. Seven printer projects match the exported meshes, quantities, colors and bed limits. The actual sliced case has zero generated support extrusion around the four magnet posts.

Physical fit, magnet bonding/retention, strap grip, loaded clamp behavior, cable routing, warping, operating temperature and the installed camera image still require a prototype assembly check. See [camera attachment options](attachment-options.md) for the screw-versus-magnet decision.
