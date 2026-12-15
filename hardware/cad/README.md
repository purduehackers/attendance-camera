# CAD sources and exports

**Use `v29/` for the current compact magnetic prototype.** The case prints directly on its flat backplate. All four magnet posts join the side walls and backplate. A separate camera pod attaches with two concealed M3 screws at a square, flush mating face; the front cover and camera cap remain magnetic.

[Editable Fusion archive](v29/attendance-camera-v29.f3d) · [STEP assembly](v29/attendance-camera-v29.step) · [Assembly guide](../docs/hardware/v29/README.md) · [Print notes](v29/PRINT-NOTES.md) · [Validation](v29/README.md)

H2D Pro projects contain the chassis and black/yellow cover. A1 Mini projects contain two hooks, two pressure shoes, camera pod, camera cap and an optional fit coupon, using Bambu PETG Basic with the 0.4 mm E3D High Flow ObXidian. Seven projects match the exported meshes, quantities, colors and bed limits. The set uses **1.67 g** of generated supports, down from **21.89 g** in v28. The case's four magnet posts have **zero generated support extrusion** in the supplied back-down slice.

CAD checks cover collisions, screw-driver access, bores, insert surrounds, strap routes, flat mating faces, post-to-wall connections and removal paths. Native Fusion solids match source volumes. Physical fit, magnet bonding/retention, clamp creep, temperature and the flexible ribbon route remain untested. **Use the matching v29 chassis, camera pod and camera cap together.** The main cover, hooks and shoes are unchanged from v28.

Run the commands below from the hardware directory (`cd hardware` from the repository root). The [hardware guide](../README.md) links the current print files and photos.

## Development history

The Python files in `scripts/` preserve the modeling and inspection work, including intermediate approaches. They are not a single idempotent build pipeline. Many mutate the active Fusion document, depend on earlier geometry or expect a saved revision. Work on a copy and read the script before running it.

| Revision | Status |
|---|---|
| `revisions/` | Earlier native archives and notes, including superseded mount/frame interpretations |
| `v5/` | Earlier hanging assembly and its reports |
| `v6/` | Three installed parts, with frame fit gauge and insert coupon |
| `v7/` | Flush camera support and covered ribbon route |
| `v8/` | Logo development; superseded due to a nonmanifold point contact. Do not print this revision. |
| `v9/` | Reinforced hooks, clip-root fillets and corrected logo; archived small heat-set insert variant |
| `v10/` | Archived fixed friction mount; direct PETG PCB screw pilots |
| `v11/` | Archived adjustable clamps; superseded camera guard and obstructed battery strap route |
| `v12/` | Archived enclosed guard and clear straps; physical feedback led to v13 |
| `v13/` | Archived approved continuous housing and internal battery lead |
| `v14/` | Archived: 4 mm panel, PETG clearances, flexible friction contacts and reviewed H2D Pro slicing projects |
| `v15/` | Archived: ruthex heat-set inserts, standard M3 × 8 housing screws, M2 × 6 camera screws and refreshed H2D Pro projects |
| `v16/` | Archived: integral front, rear sliding lid, stacked electronics, M2.5 Pi mount, 4.7 mm through M3 pilots and yellow logo bodies |
| `v17/` | Archived: continuous triangular rails, inboard Pi-tray mounts without rail slots, and filled camera base |
| `v18/` | Archived: 3 mm front perimeter chamfer and 0.5 mm side-cutout edge breaks; mating geometry preserved |
| `v19/` | Archived: one removable Pi/battery carrier, rear-facing retainers, accessible assembly and simplified mounts |
| `v20/` | Archived: through-bores and insert references matched to Ktehloy B0CLKDPN65; verified screw engagement; unsliced geometry |
| `v21/` | Archived: reduced supports, flat camera foot and seven reviewed H2D Pro projects; Ktehloy insert geometry retained |
| `v22/` | Archived: internal camera-carrier slopes and open tool channels; unchanged exterior and hardware; seven reviewed H2D Pro projects |
| `v23/` | Archived: clean flush roof with two round driver ports; retained v22 carrier; low supports verified |
| `v24/` | Archived: hidden carrier and camera-block support reductions; unchanged exterior and fastener fit; per-part H2D Pro settings verified |
| `v25/` | Archived: camera block with zero generated supports using recessed lens bevel and local counterbore bridging; fastener geometry preserved |
| `v26/` | Archived: clean two-piece camera carrier; A1 Mini small parts and H2D case/lid |
| `v27/` | Archived: initial thin magnetic enclosure with rearward camera |
| `v28/` | Archived: flush covers, closed back, full-depth round posts and integral camera housing |
| `v29/` | Current prototype: flat-back printing, posts joined to side walls, separate screw-on camera pod with a square flush joint |

Historical native files and reports are retained; duplicate ZIPs, obsolete preview images and old STL exports are omitted. Opening a native archive does not require replaying the modeling scripts.

## Fusion MCP helper

The checked-in client connects to an already installed/running Fusion MCP server, defaulting to `http://127.0.0.1:27182/mcp`. It negotiates its session at runtime. It does not install the Fusion add-in.

```sh
# Read-only check of the connection and open documents.
python3 cad/scripts/fusion_client.py call fusion_mcp_read \
  '{"queryType":"document","operation":"open"}'

# Example of executing a script inside Fusion; inspect it first.
python3 cad/scripts/fusion_client.py script cad/scripts/inspect.py --read-only
```

Override the endpoint with `FUSION_MCP_URL` if needed. `FUSION_MCP_SESSION` optionally supplies an existing session; do not commit one. The wrapper imports scripts inside Fusion so their `__file__`-relative output paths work. Local Python does not provide the `adsk` API.

## Rebuilding archived v13 artifacts

`build_sliding_v13.py` starts a new native design and copies only the three reference electronics components from the archived v12 file. All geometry inputs are millimetres. The source constants own the layout; informational Fusion user parameters do not independently update every feature. Native feature creation and exports can take several minutes; after a connector timeout, inspect the active document before starting another build.

Run `validate_v13.py` in the intended active document to check solids, feature health, interference, service motions, frame dimensions, locating pins, optical clearance and the power/ribbon envelopes. It exports the native archive, STEP, previews and fresh model-coordinate STLs. Then run `prepare_v13_meshes.py` once to orient those fresh meshes and verify topology. Do not orient an already prepared STL again.

After intentional changes, regenerate `v13/manifest-sha256.json` from all files in that directory except the manifest itself, run `python3 scripts/check_artifacts.py`, then `python3 cad/scripts/package_v13.py`. The packager verifies the manifest and produces a nine-STL ZIP plus separate operator notes in Downloads. The checks do not create a slicer project or G-code.

## Updating archived v12 artifacts

`scripts/build_clamped_v12.py` imports the archived v11 native file into a **new** document and builds the cleanup. `scripts/validate_v12.py` checks the assembled and retracted geometry, runs the cable and cleanup probes, then exports native/STEP files, previews and model-coordinate STLs. `scripts/prepare_v12_meshes.py` orients these fresh meshes exactly once and verifies their topology. Do not reorient already prepared STLs.

`scripts/check_v12_cleanup.py` verifies actual solid/void regions at the repaired roof, tether holes, strap slots and channels, plus the guard walls, notch and 45-degree interior. Closed strap envelopes and their front overlaps participate in the full assembly collision check. `scripts/check_v12_cables.py` checks the plug, grip and external cable envelopes; it does not verify actual connector CAD or the full CSI route. Both checks can run read-only on the assembled v12 document.

`scripts/draw_v12_cables.py` generates the cable plan from the native report. `scripts/package_v12.py` creates the ten-STL delivery ZIP and separate plain-text operator notes. After intentional changes, regenerate the manifest and run `python3 scripts/check_artifacts.py`. The native script and layout constants drive the new geometry; inherited informational parameters do not independently drive every sketch.

The scripts use paths relative to `__file__` and should be loaded through the Fusion MCP helper or an equivalent native script import. Read the source before execution. Exporting previews temporarily lays out the occurrences and restores the assembly before saving. The v11 builder and validator remain available for historical reconstruction.

## Updating archived v10 artifacts

`scripts/validate_v10.py` inspects the active design and exports fresh model-coordinate artifacts. `scripts/prepare_v10_meshes.py` transforms those fresh STLs into print orientation. Read both scripts before use, activate the intended v10 document, and run orientation preparation only once on each fresh export. Do not repeatedly transform the already oriented tracked STLs.

After an intentional export or documentation update, regenerate the manifest from the v10 directory:

```sh
python3 - <<'PY'
import hashlib, json
from pathlib import Path
base = Path('cad/v10')
manifest = {
    str(path.relative_to(base)): hashlib.sha256(path.read_bytes()).hexdigest()
    for path in sorted(base.rglob('*'))
    if path.is_file() and path.name != 'manifest-sha256.json'
}
(base / 'manifest-sha256.json').write_text(json.dumps(manifest, indent=2) + '\n')
PY
python3 scripts/check_artifacts.py
```

Review generated diffs and the actual model before committing. Refreshing a checksum only records the new bytes; it does not independently validate the design. The mesh checker is read-only and does not require Fusion.

## Updating archived v14 artifacts

`build_printable_v14.py` imports the approved v13 archive and appends manufacturing features. Run `validate_v14.py` in the v14 document, then `prepare_v14_meshes.py` exactly once on its fresh exports. Run `slice_v14.py --prepare`, then `--part 01` through `--part 07` with official Bambu Studio 02.09.01.70 mounted (or set `BAMBU_STUDIO_APP`). Run `uv run --with matplotlib python cad/scripts/review_v14_slices.py`. Recreate the manifest after intentional changes, run `python3 scripts/check_artifacts.py`, then `python3 cad/scripts/package_v14.py`. The project ZIP contains seven 3MFs with nine instances and print notes; the separate STL ZIP contains nine installed parts.

## Updating v15 artifacts

`build_heatsets_v15.py` imports the v14 archive into a new Fusion document and replaces captive nuts with heat-set inserts. Run `validate_v15.py` separately, then `prepare_v15_meshes.py` exactly once on fresh exports. Run `slice_v15.py --prepare`, then `--part 01` through `--part 07` with official Bambu Studio 02.09.01.70 (or set `BAMBU_STUDIO_APP`). Run `uv run --with matplotlib python cad/scripts/review_v15_slices.py`. Recreate the manifest after intentional changes, run `python3 scripts/check_artifacts.py`, then `python3 cad/scripts/package_v15.py`. The print ZIP contains nine installed STL instances; the project ZIP contains seven 3MFs with those nine instances and print notes. The v15 hardware guide supersedes the old nut-based instructions.

## Updating v16 artifacts

Run `build_compact_v16.py` in Fusion, followed by `validate_v16.py`. Run `prepare_v16_meshes.py` once on fresh exports, `multicolor_v16.py`, then `slice_v16.py --prepare` and `--part 01` through `07`. Run `uv run --with matplotlib python cad/scripts/review_v16_slices.py` and `python3 cad/scripts/verify_slicer_geometry_v16.py`. Refresh the manifest, run `python3 scripts/check_artifacts.py`, then `python3 cad/scripts/package_v16.py`. The geometry ZIP contains two black/yellow source 3MFs and seven black STL instances; the project ZIP contains seven printer-specific 3MFs. No coupons or reference hardware are included.

## Updating v17 artifacts

Use the v17 counterparts of the v16 build, validation, orientation, multicolor, slicing, review, geometry verification and packaging scripts. `rail-base-validation.json` adds regression probes for the requested geometry changes. `rail-section.json` is measured from native solids; `plot_v17_rail_section.py` renders it. The two Pi-tray screws are now M3 × 16; the other nine M3 screws remain M3 × 10.

## Updating v18 artifacts

`build_compact_v18.py` imports the saved v17 archive into a new document and adds native chamfer features. Use the v18 validation, mesh preparation, multicolor, slicing, review, geometry verification and packaging scripts. `preview_v18.py` captures the chamfer closeup. `chamfer-validation.json` records edge selections, removed volume and preservation of all other components.

## Updating v19 artifacts

Use `build_serviceable_v19.py` with the saved v18 source archive, then the v19 validation, mesh preparation, multicolor, slicing, review, geometry verification and packaging scripts. `check_ribbon_v19.py` records the 290 mm ribbon budget and its assumptions. `preview_v19.py` captures the carrier on the bench and at its 70 mm service position, then restores the assembly. `validate_v19.run("check_only")` reruns native checks without replacing exports.
