# v14 — H2D Pro PETG housing

This revision replaces the loose snap assemblies with a continuous enclosure, a flush sliding front panel and metal-fastened internal joints. The housing wraps around the measured doorframe; its recessed bottom lens opening and clamp-adjustment openings keep the mechanism inside the enclosure. The reference surface behind the case is glass.

The visual direction follows the rounded, restrained housing in [Joseph Morin's Flock camera design](https://josephmorindesign.com/flock-security-cameras/). The Purdue Hackers mark remains the official supplied vector artwork: 64 mm wide and centered on the complete front outline, plus an 80 mm mark on the glass-facing back. The rear artwork is oriented for a viewer outside the glass. A 0.4 mm corner relief separates the two logo pockets where the vector artwork touches at a single point, so the printed meshes remain manifold. Yellow denotes paint fill; the STL files are single-material parts.

Open the [native Fusion design](../../../cad/v14/attendance-camera-v14.f3d) or [STEP assembly](../../../cad/v14/attendance-camera-v14.step). Electronics, glass, frame, straps, pads and purchased hardware are reference geometry and are excluded from the [printable STLs](../../../cad/v14/stl/).

## Changes from the printed v12 prototype

- The measured profile is **A 51, B 27, C 27, D 34, E 59 mm**. B + D is 61 mm; E independently defines the 59 mm underside/door boundary. No dimension was silently reconciled to another. The unmeasured rear transition is illustrative.
- The outside is the structural housing. A flush front panel slides upward in captured side rails and a central camera guide. The front face is 4 mm thick, with a hidden 2.6 mm region over the camera dome. Four compliant friction fingers have 0.10 mm nominal preload; the long slides have 0.30 mm running clearance per face. Matching relief in the deck and roof preserves the full upward slide. There is a positive bottom stop, no snap hooks, no pull-slot, and no top tab or retaining screw.
- The battery sits 34.8 mm farther toward the glass, with its ports/cable end facing inward. The Pi sits 30 mm farther forward on four ribbed locating-pin supports. A removable keeper retains it without screws through the PCB mounting holes.
- The existing two 10 mm battery straps remain. The battery installs through the open front after the straps are released.
- The opaque half-dome has a 19 mm lens opening and an internal collar hiding the board. Three metal screws join it to the carrier. An integral bottom flange sits flush with the main body; its optical mouth flares from 19 to 30 mm. The camera was lowered 25 mm so its lens is recessed within the housing bottom, rather than hanging below a front skin.
- Two padded clamps remain adjustable from underneath through 52 mm-wide, open-backed access pockets. The 25 mm knob envelope has 13.5 mm radial space; four 12 × 12 mm fingertip envelopes are checked beside the two knobs. Their contact points stay aligned; triangular gussets reinforce the lower jaws. Purchased M5 knobs replace the printed handles. No printed threads remain.

## Print quantities

| Model | Quantity |
| --- | ---: |
| 01 continuous housing | 1 |
| 02 flush sliding panel | 1 |
| 03 Pi keeper | 1 |
| 04 camera carrier | 1 |
| 05 doorframe clamp | 2 |
| 06 pressure shoe | 2 |
| 07 lens housing with flush bottom flange | 1 |

Nine installed prints come from seven models. No coupons or gauges are included. Use the generated [print operator notes](../../../cad/v14/PRINT-ADMIN-NOTES.md) and the dimensions in [mesh-validation.json](../../../cad/v14/mesh-validation.json).

## Purchased hardware

| Quantity used | Specification | Listing |
| ---: | --- | --- |
| 2 | M5 × 0.8, 30 mm threaded stud star knobs, matching M5 nuts | [uxcell knob/nut/washer set](https://www.amazon.com/dp/B0DNK86K61) |
| 11 sets | M3 × 10 button-head screws, M3 nuts, M3 flat washers | [Yodaoke M3 × 10 set](https://www.amazon.com/dp/B083K2BQ89) |
| 4 sets | M2 × 10 button-head screws and M2 nuts | [Mywish M2 assortment; select the 10 mm screws](https://www.amazon.com/dp/B0CTJY6G5K) |
| 4 | 20 × 10 mm rubber pads, 3 mm stock | First and upper ledge contacts |
| 2 | 20 × 16 mm rubber pads, 3 mm stock | Pressure shoes |
| 2 | Existing 10 mm battery straps | Modeled up to 1.5 mm strap / 3 mm overlap thickness |
| 2 | Small loose cable-tie loops | Retain the pressure shoes; do not carry clamp load |
| 1 | Independent safety tether | Through the fixed roof bridge, to a suitable separate anchor |

M3 allocation: four clamp-to-housing, two carrier-to-housing, two Pi-keeper, three dome-to-carrier. The panel has no screws. M2 screws fasten the camera PCB with metal nuts, not plastic pilots or inserts.

The M5 listing's head-height conversions are inconsistent; the model reserves a conservative 25 mm diameter × 18 mm handle envelope. The nominal nut pockets assume M5 nuts 8 mm across flats × 4 mm thick, M3 nuts 5.5 × 2.4 mm, and M2 nuts 4 × 1.6 mm. Verify the actual purchased parts against these dimensions. No purchase has been made.

## Assembly and service

1. Load the captive nuts on the bench, before the pads and electronics obstruct access. Fit the four upper rubber pads and two shoe pads. Attach the two clamps to the internal deck using four M3 sets.
2. Assemble the camera module outside the enclosure. Install the PCB on the carrier using four M2 × 10 screws and nuts. Load the front two nuts through the short top-open channels before inserting their screws. Connect the ribbon and lay it through the carrier groove. Fit the lens housing over the camera and fasten its three M3 joints.
3. Feed the assembled camera module upward through the bottom service opening. The integral flange finishes flush with the housing bottom. Fasten the carrier shelf to the internal deck using two M3 sets. For service, disconnect the CSI ribbon, remove these two screws and lower the entire camera module; then remove the dome or PCB on the bench.
4. Seat the Pi on the four 2.35 mm pins at the 49 × 58 mm mounting pattern. Install its keeper with two M3 screws. The keeper captures the PCB with a nominal 0.5 mm gap; it does not clamp components or require screws through the board.
5. Connect the battery's approximately 185 mm lead to the Pi while the pack is accessible. Insert the pack from the front, seat it on its rails and tighten the two existing straps. Keep the battery cable end facing the Pi. To remove the pack, release the straps, lift it 5 mm over the low stops, then bring it forward.
6. Route the remaining CSI ribbon to the Pi with relaxed bends. The lower groove and turn are modeled; the complete connector/stiffener route and actual ribbon length still require checking.
7. Slide the front panel down until the camera-guide stop seats. Full removal needs approximately 241 mm of upward travel; use bench service if that clearance is unavailable above the mounted housing. The four flexible side contacts are the intended friction points; the rigid camera-guide bumps are removed. Real friction force depends on print accuracy and has not been measured; do not force a jammed panel or assume a loose panel is retained.
8. Retract the shoes, hang the assembly on the measured ledges and hand-tighten both purchased knobs through the bottom access openings. The screws bear on the padded shoes. Thread and attach the separate tether.

## What the checks establish

The reports distinguish intentional friction contacts from unintended interference. Native checks cover the assembled electronics, frame and hardware; panel travel; Pi and keeper removal; battery lift/removal; camera and dome bench assembly; complete camera module removal through the bottom; and clamp release travel. The original electronics reference volumes are checked against v12 to catch accidental modification by cuts.

The internal power route uses a 4 mm cable envelope, 8 mm modeled bend radii, a 35 × 16 × 10 mm overmold and an additional 7 mm tip allowance. Three assumed cable-exit heights are checked against the supplied 185 mm length. These are clearance envelopes, not vendor cable CAD. See the [cable report](../../../cad/v14/cable-clearance.json).

Physical print fit, friction retention, loaded clamp performance/creep, real trim attachment, actual lens dimensions and field of view, and complete CSI routing remain untested. Nine installed parts were sliced in seven H2D Pro / generic PETG / 0.4 mm projects, with brims and supports reviewed. See the [manufacturing notes](../../../cad/v14/PRINT-ADMIN-NOTES.md) for clearances, temperatures, orientations and support removal. Re-slice for the actual filament; physical printing and warping are not verified.
