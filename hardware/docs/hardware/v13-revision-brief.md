# v13 revision brief — physical fit feedback

Recorded from Ray's feedback on 2026-11-14. The requirements below preserve the feedback that motivated v13. The working CAD implementation is now in [cad/v13](../../cad/v13/README.md); the [v13 assembly guide](v13/README.md) supersedes the preliminary options and counts in this brief. Physical v13 fit remains untested.

## Why the design needs revision

Ray reports incorrect doorframe measurements, loose snap fits, a camera guard that hangs from its attachment, unsuitable Pi screw holes, and an external cable route too long for the battery's supplied USB-C lead. These observations supersede assumptions of usable fit in the earlier geometry checks. The battery straps work and should be retained.

## Requested changes

| Area | Requirement | Implementation considerations |
| --- | --- | --- |
| Front cover | Replace the snap-on plate with a sliding cover. | Use captured rails and a definite seated stop. Determine insertion direction and access with the installed assembly; do not introduce another snap latch as the closure. |
| Other snap fits | Eliminate the loose snap-fit interfaces. Consolidate pieces where practical. | Do not treat reducing a global clearance as the complete fix. Retention must follow from geometry and assembly access. |
| Camera housing | Remove the dangling snap-on guard, or replace it with a rigid integrated housing. | Preferred direction for review: integrate protective walls into the carrier. Preserve a way to insert/remove the camera and connect its ribbon. Do not simply union a closed guard and backplate if that traps the PCB. |
| Pi mounting | Replace screw-driven mounting with locating holes/pins matching the Pi's mounting positions. | Support the PCB on standoff shoulders and locate it with pins. Include positive restraint against lifting off the pins without relying on a loose snap fit. Exact fit and retention geometry remain to be selected. |
| Battery straps | Keep the working strap system. | Retain both strap routes and closure access when revising the enclosure. |
| Battery orientation and cable | Turn the battery's cable/port end inward, toward the Pi, and use the supplied short USB-C lead. | Check the complete cable and plug path. The current Pi USB-C socket also points outward, so battery rotation alone may not resolve the route; board repositioning/orientation must be evaluated. |
| Battery-side wall and service access | Close the external opening on the battery side. Install/connect the battery with the removable cover/panel off. | A separate top panel is not yet specified; resolve service access together with the sliding front cover. |
| Doorframe clamp | Correct the frame profile to A=51, B=27, C=27, D=34, E=59 mm. | These explicit measurements supersede the earlier approximate doubling. Update the clamp, contact pads and enclosure placement together. |

## Confirmed frame correction

Ray supplied the explicit measurements below after the earlier approximate corrections. These supersede all earlier A–E values. They are user-specified design inputs and have not been independently measured here.

| Label | Feature | v12 | Corrected |
| --- | --- | --- | --- |
| A | Front rise from the underside to the first ledge | 55 mm | 51 mm |
| B | First horizontal ledge | 12 mm | 27 mm |
| C | Rise from first to second ledge | 12 mm | 27 mm |
| D | Upper ledge to the assumed wall | 11 mm | 34 mm |
| E | Underside overhang to the modeled door boundary | 52 mm | 59 mm |

The upper ledge is at Z=78 mm (A+C), and the two ledges end at Y=61 mm (B+D). The old v12 values were Z=67 and Y=23 mm. E independently ends at Y=59 mm, 2 mm short of B+D. In the old drawing E ended at a modeled door boundary while D ended at an assumed wall. Preserve both supplied values and confirm those surfaces before reconstructing the back boundary; do not silently force E to equal B+D or close a self-intersecting frame polygon. The updated diagram shows the supplied profile as open lines to avoid inventing a connecting surface. Regenerate geometry around this profile; do not uniformly scale the existing printed parts or fastener pockets.

The present clamp has a fixed stepped upper profile, a 10 mm web, a 12 mm lower jaw, an M5 × 30 bolt, and a separate padded pressure shoe. Its nominal opening travel is only 3.5 mm. Two identical clamps are used.

## Cable finding

The v12 cable model assumes an external, separate 0.5 m USB-A-to-USB-C lead; its illustrative route is 474.16 mm including connector envelopes. The supplied/integral battery cable's exit and reach were explicitly unverified. This does not validate the short cable Ray intends to use. Establish its usable length, exit position and plug envelope before claiming that the new internal route fits.

## Metal fasteners to source

Ray reports that metal fasteners are not on hand and requested Amazon links. The v12 mechanism was designed for metal screw threads and captive metal nuts; its printed knob only captured a metal bolt head.

The following exact listings and selected variants were inspected on Amazon on 2026-11-14. Prices exclude tax/shipping and can change.

| Purchase option | Verified listing | Use in the revision |
| --- | --- | --- |
| Preferred clamp adjuster | [uxcell M5 × 30 star knobs with nuts and washers, 8 pieces](https://www.amazon.com/dp/B0DNK86K61), $7.12. M5 × 0.8 steel studs, 30 mm threaded length, molded plastic handles. | Use two sets. Replaces the separate printed knobs and hex-head clamp bolts; retain a pressure shoe/pad so the screw tip does not bear directly on the frame. Check the purchased nut dimensions and knob shoulder clearance in the new CAD. |
| Assembly joints | [Yodaoke M3-0.5 × 10 ISO 7380 button-head screws with nuts and washers](https://www.amazon.com/dp/B083K2BQ89), $8.99. Listing specifies 100 screws, 100 nuts, 100 washers. | v12 uses six sets: four for clamp-to-case and two for camera-carrier-to-case. Final count may fall with consolidation. Not intended for the proposed screw-free Pi mounting. |
| Alternative if retaining printed knobs | [GuoYomm M5 hex-head bolts and nuts, 10/20/30/40 mm assortment](https://www.amazon.com/dp/B0F7GZ3D6L), $9.99. Fully threaded M5 × 0.8, 304 stainless steel; listed head width 8 mm, height 3.74 mm. | Use the 30 mm bolts with the old knob concept; this is an alternative to the purchased hand-knob set, not an additional required purchase. |

The preferred knob plus M3 kits total $16.11 before tax/shipping. This selection concerns the adjustment/assembly fasteners, not a validated replacement metal C-clamp. The off-the-shelf knob listing has inconsistent head-height/total-length conversions, and does not dimension the supplied nuts; use measured parts for final pocket and shoulder clearance rather than claiming a verified drop-in fit.

## Next design inputs and checks

- Use the confirmed A–E values above when rebuilding the frame/clamp assembly.
- Usable length and exit position of the supplied battery lead; real connector clearance.
- Assembly sequence for the sliding cover, supported Pi, battery and integrated camera housing.
- Check closed/open cover positions, PCB restraint, cable insertion and bend clearance, frame installation, and printable geometry before exporting a new package.
- Physical fit remains a separate check; native collision checks do not establish snap retention, pin fit or clamp strength.

## Existing sources

- Prior Codex chat: `Configure Raspberry Pi for PAL3.0`, ID `01a1b84e-bea3-7063-8743-4078832e08a2` (Nov. 7–9, 2026).
- [v12 layout](../../cad/v12/layout.json)
- [v12 hardware and assembly](v12/README.md)
- [v12 cable assumptions](v12/cables.md)
- [v12 cable report](../../cad/v12/cable-clearance.json)
- [Original project brief](https://app.notion.com/p/282181f3b6ed8034809fe8c44c127dc4), which contains the high-level placement concept rather than construction dimensions.

## Implemented follow-up decisions

- Supplied lead length is approximately 185 mm. The new route is internal; the battery moved 34.8 mm toward the glass and the Pi 30 mm forward. Both battery straps remain.
- The exterior is a continuous rounded structural housing, with a flush sliding front panel. It encloses the legs and camera instead of using a tapered stand-off fascia. Lower clamp jaws have triangular gussets.
- The front pull-slot, top tab and panel screw are removed. Captured guides, a bottom stop and six local 0.05 mm friction lands provide the intended retention; no force has been measured.
- The camera's opaque hemispherical housing closes around the lens and joins a flush bottom service flange. Remove the camera module downward as a complete unit, then service its PCB on the bench. The board is hidden and the dome does not project below the main housing.
- The PH mark is 64 mm wide and centered on the complete front outline. The back mark is 80 mm wide and oriented for reading from outside the glass.
- Both knob access pockets are 52 mm wide and open through the rear corners, with 13.5 mm radial space around the modeled 25 mm knobs. Four 12 × 12 mm fingertip clearance envelopes are checked.
- Final purchased fastener quantities are two M5 × 30 knob/nut sets, eleven M3 × 10 screw/nut/washer sets and four M2 × 10 screw/nut sets. No printed threads or knobs remain.

Use the current native and mesh reports for evidence. The earlier design options and historical listing prices above are context, not an additional shopping list.
