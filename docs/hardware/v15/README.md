# v15 — heat-set inserts and H2D Pro PETG housing

This revision replaces the loose snap assemblies with a continuous enclosure, a flush sliding front panel and metal-fastened internal joints. The housing wraps around the measured doorframe; its recessed bottom lens opening and clamp-adjustment openings keep the mechanism inside the enclosure. The reference surface behind the case is glass.

The visual direction follows the rounded, restrained housing in [Joseph Morin's Flock camera design](https://josephmorindesign.com/flock-security-cameras/). The Purdue Hackers mark remains the official supplied vector artwork: 64 mm wide and centered on the complete front outline, plus an 80 mm mark on the glass-facing back. The rear artwork is oriented for a viewer outside the glass. A 0.4 mm corner relief separates the two logo pockets where the vector artwork touches at a single point, so the printed meshes remain manifold. Yellow denotes paint fill; the STL files are single-material parts.

Open the [native Fusion design](../../../cad/v15/attendance-camera-v15.f3d) or [STEP assembly](../../../cad/v15/attendance-camera-v15.step). Electronics, glass, frame, straps, pads and purchased hardware are reference geometry and are excluded from the [printable STLs](../../../cad/v15/stl/).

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

Nine installed prints come from seven models. No coupons or gauges are included. Use the generated [print operator notes](../../../cad/v15/PRINT-ADMIN-NOTES.md) and the dimensions in [mesh-validation.json](../../../cad/v15/mesh-validation.json).

## Purchased hardware

Use the exact metric insert variants below. The housing joints share **M3 × 8 socket-head screws** (ISO 4762 / DIN 912). The camera PCB has 2.2 mm holes and therefore uses **M2 × 6**. The two adjustable knobs remain **M5 × 0.8 × 30**. No loose nuts or printed threads remain.

| Buy | Amazon listing | Quantity used from pack |
| --- | --- | --- |
| 1 metric ruthex M2/M3/M4/M5 insert assortment, 270 pieces | [ruthex RX assortment](https://www.amazon.com/dp/B08K1BVGN9) | 11 RX-M3x5.7, 4 RX-M2x4, 2 RX-M5x9.5; M4 unused |
| 1 K Kwokker M2/M3/M4 socket screw/washer assortment, 1713 pieces | [Socket-head screw assortment](https://www.amazon.com/dp/B07K1DV93T) | 11 M3 × 8, 4 M2 × 6, 11 M3 flat washers; nuts and spring washers unused |
| At least 2 male M5 × 30 star knobs, 25 mm head | [uxcell knobs](https://www.amazon.com/dp/B0DNK86K61) | 2 knobs; included nuts unused |

The insert assortment is identified by ruthex's GE-KASTEN-001 datasheet and brand comparison table. The screw listing explicitly includes M3 × 8 and M2 × 6 (20 each), plus M3 flat washers. The existing knob listing could not be fetched during this update, so current availability is unverified. Prices/stock are not asserted and no purchase was made. Select these sizes if Amazon redirects to a different variant; short/VORON/UNC inserts and countersunk screws do not match this CAD.

| Insert | Count | Maximum knurl diameter | Length | Printed pilot diameter × depth |
| --- | ---: | ---: | ---: | --- |
| RX-M3x5.7 | 11 | 4.6 mm | 5.7 mm | 4.0 × 6.7 mm |
| RX-M2x4 | 4 | 3.6 mm | 4.0 mm | 3.2 × 5.5 mm |
| RX-M5x9.5 | 2 | 7.1 mm | 9.5 mm | 6.4 × 10.5 mm |

Pilot diameters follow the [ruthex RX manufacturer datasheet](https://www.igo3d.com/mediafiles/Sonstiges/Ruthex/ruthex_Datenblatt_RX-Serie.pdf). All entry chamfers are 0.2 mm. The knurls intentionally displace plastic during heat installation; do not add sliding clearance or cold-press them. Dimensions and links are also in [hardware.json](../../../cad/v15/hardware.json).

M3 allocation: four clamp-to-housing, two carrier-to-housing, two Pi-keeper and three dome-to-carrier. All eleven use a flat washer (nominal 3.2 mm ID × 7 mm OD × 0.5 mm). The socket-head envelopes are 5.5 mm diameter × 3 mm high for M3 and 3.8 × 2 mm for M2. The M5 model reserves a conservative 25 mm diameter × 18 mm handle envelope. Verify actual purchased hardware against these nominal dimensions.

The panel has no screws. Pi pins locate the board and the M3-fastened keeper retains it; no screw goes through the Pi PCB. The camera's four M2 screws fasten directly into brass inserts in its carrier, and three M3 screws attach the dome to that same carrier.

Existing non-threaded hardware remains: four 20 × 10 × 3 mm rubber pads for the upper ledges, two 20 × 16 × 3 mm shoe pads, two 10 mm battery straps, two loose shoe-retaining cable-tie loops, and one independent tether through the fixed roof bridge. Pad compression is modeled at 2.5 mm. Shoe ties do not carry clamp load.

![Camera insert positions; PCB and dome hidden](../../../cad/v15/camera-inserts.png)

## Installing the inserts

Install on the empty printed parts after support removal, before pads or electronics obstruct access. Use a matching heat-set tip and the insert maker's PETG procedure; set each insert straight and flush and let it cool before tightening screws.

| Printed part | Inserts and entry direction |
| --- | --- |
| 01 Housing | Two M3 in the Pi-keeper bosses, from the open front |
| 04 Camera carrier | Two M3 into the upper shelf face; three M3 from the dome mating face; four M2 from the PCB support faces |
| Each 05 Clamp | Two M3 from the top mounting face; one M5 from the **upper, shoe-facing side of the lower jaw** |

No inserts go into the removable keeper, panel, dome or pressure shoes. The camera's old nut-loading channels are closed. Three reinforced dome bosses and deeper screw access counterbores let its M3 screws share the 8 mm length. The M5 knob enters from below, opposite its insert's installation face.

The nominal screw engagement is 5.1 mm at the six deck/shelf joints, 5.7 mm at the keeper, 4.3 mm at the dome and 4 mm at the camera PCB. Every screw has modeled tip space. All 17 installation-tip corridors pass the empty-part clearance check (40 mm long, 6/8/10 mm wide for M2/M3/M5); actual iron handles, hands, melt flow and pullout strength are not modeled.

## Assembly and service

1. Install all inserts as described above. Fit the four upper rubber pads and two shoe pads. Attach the two clamps to the internal deck using four M3 × 8 screws and flat washers.
2. Assemble the camera module outside the enclosure. Install the PCB on the carrier using four M2 × 6 screws in its cooled M2 inserts. Tighten gently against the PCB supports. Connect the ribbon and lay it through the carrier groove. Fit the lens housing over the camera and fasten its three joints with M3 × 8 screws and flat washers.
3. Feed the assembled camera module upward through the bottom service opening. The integral flange finishes flush with the housing bottom. Fasten the carrier shelf to the internal deck using two M3 × 8 screws and flat washers. For service, disconnect the CSI ribbon, remove these two screws and lower the entire camera module; then remove the dome or PCB on the bench.
4. Seat the Pi on the four 2.35 mm pins at the 49 × 58 mm mounting pattern. Install its keeper with two M3 × 8 screws and flat washers. The keeper captures the PCB with a nominal 0.5 mm gap; it does not clamp components or require screws through the board.
5. Connect the battery's approximately 185 mm lead to the Pi while the pack is accessible. Insert the pack from the front, seat it on its rails and tighten the two existing straps. Keep the battery cable end facing the Pi. To remove the pack, release the straps, lift it 5 mm over the low stops, then bring it forward.
6. Route the remaining CSI ribbon to the Pi with relaxed bends. The lower groove and turn are modeled; the complete connector/stiffener route and actual ribbon length still require checking.
7. Slide the front panel down until the camera-guide stop seats. Full removal needs approximately 241 mm of upward travel; use bench service if that clearance is unavailable above the mounted housing. The four flexible side contacts are the intended friction points; the rigid camera-guide bumps are removed. Real friction force depends on print accuracy and has not been measured; do not force a jammed panel or assume a loose panel is retained.
8. Retract the shoes, hang the assembly on the measured ledges and hand-tighten both purchased knobs through the bottom access openings. The screws bear on the padded shoes. Thread and attach the separate tether.

## What the checks establish

The reports distinguish intentional friction contacts and the 17 insert-knurl/plastic overlaps from unintended interference. Insert overlap and installation-tip access are checked separately in [heatset-validation.json](../../../cad/v15/heatset-validation.json); this is not a melting simulation or a strength test. Native checks cover the assembled electronics, frame and hardware; panel travel; Pi and keeper removal; battery lift/removal; camera and dome bench assembly; complete camera module removal through the bottom; and clamp release travel. The original electronics reference volumes are checked against v12 to catch accidental modification by cuts.

The internal power route uses a 4 mm cable envelope, 8 mm modeled bend radii, a 35 × 16 × 10 mm overmold and an additional 7 mm tip allowance. Three assumed cable-exit heights are checked against the supplied 185 mm length. These are clearance envelopes, not vendor cable CAD. See the [cable report](../../../cad/v15/cable-clearance.json).

Physical print fit, insert installation/pullout, friction retention, loaded clamp performance/creep, real trim attachment, actual lens dimensions and field of view, and complete CSI routing remain untested. Nine installed parts were sliced in seven H2D Pro / generic PETG / 0.4 mm projects, with brims and supports reviewed. See the [manufacturing notes](../../../cad/v15/PRINT-ADMIN-NOTES.md) for clearances, temperatures, orientations and support removal. Re-slice for the actual filament; physical printing and warping are not verified.
