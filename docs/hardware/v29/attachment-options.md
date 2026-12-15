# Camera attachment options

Reviewed 2026-12-08 against the actual v29 geometry. The camera does not need to be integral with the large case. Separating it permits the main backplate and all of its posts to print directly from the bed. [Prusa's modeling guidance](https://help.prusa3d.com/article/modeling-with-3d-printing-in-mind_164135) describes splitting parts to improve orientation and reduce supports; this design applies that approach with a serviceable mechanical joint.

| Option | Fit to this device | Outcome |
|---|---|---|
| Integral camera housing | Fewest parts, but its 72.5 mm projection prevented the backplate resting on the bed. v28 measured 20.686 g case supports upright, or 64.766 g back-down. | Replaced. |
| Two concealed M3 screws plus locating register | One extra printed part; uses two screws and two inserts already in the kit. Screws pull a broad flat mating face against the case. A shallow register locates the pod. The camera and cap retain their existing fasteners/magnets. | Implemented and digitally checked in v29. |
| Magnetic pod with positive locator | Could be made removable without tools, using additional magnet pairs and a locator to resist sliding/rotation. It would need larger mounting lands and validation of peel retention, adhesive bonds and cable strain. A catch or captive retainer would add complexity. | Considered, not implemented or claimed verified. |

The screw joint is the simpler choice for a camera whose viewing direction should remain fixed. The two heads are inside the case beneath the battery, accessible after removing the main magnetic cover. Both insert pilots remain 4.7 mm. The camera cap remains magnetic for quick PCB access; the whole pod can be removed by disconnecting the ribbon and withdrawing the two screws.

[K&J's magnetic closure guidance](https://www.kjmagnetics.com/blog/magnetic-closures) explains how magnet separation affects attraction. Its [shear-force tests](https://www.kjmagnetics.com/blog/magnet-shear-force) also distinguish sliding resistance from axial pull. These findings motivate a positive locator for a magnetic alternative; they do not provide a measured holding-force rating for the user's discs. The existing 10 × 3 mm magnets' actual grade, adhesive retention and peel behavior have not been measured.

The chosen joint has a full-width square mating end rather than rounding away from the case. Nominal face gap is zero; the register has 0.3 mm radial/side clearance and 0.3 mm end clearance, so it does not prevent the faces seating. There are no visible mounting flanges. The case posts also have straight full-depth connections to the side walls, without angled braces. Printing and assembling the prototype remains the final fit check.
