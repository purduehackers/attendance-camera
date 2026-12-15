# Verification status

The [deployment log](software/Deployment-status.md) covers the running system.
The PH server passed [90 fps replay tests](software/Head-detection.md#vga-at-90-fps).
The Pi was offline during deployment. The new sensor mode and real crossing
accuracy still need a live check.

The current [v29 prototype](../hardware/docs/hardware/v29/README.md) has a separate camera pod
and a flat-back chassis. The repository checker verifies v9–19 manifests
and mesh topology, v20–26 export hashes, and v27–29 project and mesh hashes.
It also checks the grouped v29 A1 Mini project. These checks establish file
integrity. Physical testing is recorded separately.

## Historical observations

The following software checks are from November 9, 2026.

Latest camera-path check on November 9: direct Pi RTSP decoded advancing 1920×1080 frames, but the server's reverse-SSH endpoint was absent and its preview returned 503. Pi SSH closed before login, blocking remote repair. Earlier successful playback checks below are historical; they do not establish current end-to-end availability.

## Archived CAD check for v25

The [v25 report](../hardware/cad/v25/README.md) supersedes the historical v19 CAD/slicer rows below. Only the camera block's recessed lens bevel changes from v24; the external 30 mm mouth, 19 mm throat and complete screw wells/seats remain unchanged. Ten other mesh payloads are byte-identical. Native protected-region comparisons, twelve service/cable motions, 29 tool-access checks, all 21 insert bore/access checks, screw engagement, mesh checks and seven slicer/geometry checks pass. Part 07 was freshly sliced; six unchanged projects were reused. The camera block generates zero support extrusion using partial counterbore bridging and three local nonprinting blockers, with automatic supports still enabled. The longest measured screw-seat bridge gap is about 6.85 mm. The complete set uses 2.7283 cm³ of support. A plain STL does not encode the bridge policy; use the supplied H2D Pro project. Physical fit, bridging quality, screw-seat flatness, warping and loads remain untested.

| Area | Evidence and limits |
|---|---|
| Deployed service | SSH inspection found `camera-feed.service` active, running and enabled on the Pi. MediaMTX reports v1.21.3; the OS reports Debian 13 / aarch64. No device configuration was changed while preparing this repository. |
| Configuration provenance | The local source config and unit were compared with their deployed counterparts before replacing the private address/account with placeholders. |
| Software binary | The official v1.21.3 ARM64 archive checksum was verified and its extracted binary matches the running Pi's binary checksum. The hashes are in `apps/camera/install/mediamtx-release.json`. |
| Portable configuration | Tests cover substitution, tailnet-only addresses, invalid account names and the intended read-only/non-recording configuration. |
| Installer | Shell syntax and static checks; not yet run on a fresh Pi. No end-to-end installation test is claimed. |
| Fusion client | Native Fusion MCP created v19 from the preserved v18 archive. The electronics carrier and its case mounts were replaced; the main housing is fixed to the root assembly for review. Electronics reference shapes are preserved and repositioned. |
| Native CAD | v19: one removable Pi/battery carrier, four M2.5 Pi screws, two rear-facing M3 × 16 carrier screws, bench-threaded straps and two support runners. No sideways tray screws or cable tunnels. Thirteen installed material bodies, eleven models, healthy features and no unintended interference. Twelve service/cable motions, 29 tool envelopes and all 21 through insert bores/installation corridors pass. The 3 mm front chamfer, 168 mm width, rear sliding lid, yellow logos and internal camera cavity remain. |
| STL artifacts | Eleven v19 meshes are connected, closed and consistently wound. Seven slicer projects match their geometry and logo positions within 0.001 mm. A SHA-256 manifest covers exports and reports. |
| H2D Pro slicing | Seven v19 Bambu Studio 02.09.01.70 / H2D Pro / Generic PETG / 0.4 mm projects have no plate warnings. Estimated 35.08 hours / 785.1 g; support extrusion 11.806 cm³. Parts 02/03/05/06 generate no supports; local supports remain on 01/04/07. Re-slice for the actual filament, plate and nozzle. No print was sent. |
| Physical prototype | Earlier feedback reported loose snaps, unsuitable Pi fastening and difficult assembly. v19 addresses assembly access in CAD. Print fit, warp, insert pullout, load, retention and optical performance are untested. The approximately 290 mm camera ribbon has a provisional 277.15 mm budget at 70 mm carrier travel; disconnect before further removal. Actual ribbon twist, latch access and slack storage require a physical check. M3 insert outer dimensions remain unspecified. |
| Battery | No inline power meter or measured runtime. The 4–8 hour goal remains unverified with the intended battery. |
| Attendance backend | Local YOLOX/ByteTrack pipeline, directional counter, SQLite aggregates, authenticated dashboard and CSV export implemented. Twenty-one Python tests pass, including synthetic tracking-to-counting integration, API access, persistence and loopback transport configuration. Real overhead counting accuracy remains unmeasured. |
| Server deployment | `attendance-server.service` is active and enabled under the managed `p-attendance` account, with `Linger=yes` and a project-owned checkout, Python runtime and database in `/proj/attendance`. The former personal-account service is disabled. After migration, fresh frames and about 146 ms inference were observed with zero restarts. The host runs Rocky Linux 9.8 with Xeon X5650 CPUs. No session was started or calibration asserted on the uninstalled camera view. |
| Camera transport to server | The configured reverse tunnel targets server-loopback RTSP port 18554. At the latest check its listener was absent and the worker reported ConnectionRefusedError. Pi RTSP still decoded directly from the Mac, but SSH closed before login. The server saw the Pi through Tailscale IPv6; the Pi's RTSP port refused IPv6 connections. The replacement project-account tunnel and publisher remain staged. |
| Browser dashboard | Synthetic demo tested in Chromium: preview, session start and responsive layout; no JavaScript errors or horizontal overflow at 390 px. These UI tests do not validate person detection. |
| Public dashboard | `https://attendance.purduehackers.com` is deployed on Vercel using native Rust and Purdue Hackers ID. The preview now opens by default, and polling errors clear on recovery. Fresh 800×450 frames were previously verified, but the latest browser/server check reported a disconnected camera and preview 503 from the missing tunnel. Production remains uncalibrated, with no session started. |
| Rust transport | Five Rust unit tests and a real-Redis integration test pass, including separate relay instances, authentication, CSRF, replay deduplication, gaps, socket rotation and command deduplication. GitHub checks passed for `0807c47`. Live video sent temporarily from the Mac through Vercel and the PH Redis service decoded 8,126 frames over 270 seconds at 1920×1080, including a planned WebSocket reconnect, with zero decoder reconnections. The temporary publisher was stopped after testing. |
| PH Redis and bridge | Uses the existing shared TLS Redis service at `redis.phack.sh:6379`, with the saved dedicated `attendance` account from `/etc/redis/acl.conf` and application namespace `attendance:v1`. `attendance-bridge.service` is enabled and active under `p-attendance`, with `Linger=yes`, zero restarts, about 8 MiB current memory and a 9.1 MiB observed peak during the live test. The saved ACL credential is synchronized with runtime, Vercel and the bridge; the temporary previous credential has been removed. Authentication adds expiring Redis state; footage remains transient. |
| Pi publisher | ARM64 Linux binary built for the previously observed Debian 13/aarch64 Pi; 2,479,336 bytes, SHA-256 `b4c240999cd66f37e1213ef8f36c0480a589737294f3179532fcdb9631a1b514`. Binary, private configuration, unit and installer are staged in the local and server `local/pi-publisher/` directories. Not installed or executed on the Pi because SSH still closes before login. The configured counting source is the old SSH tunnel, which was unavailable at the latest check. |

Do not interpret a running systemd service as proof of playback on every client, or closed STL geometry as proof of structural strength. See the current [assembly instructions](../hardware/docs/hardware/v29/README.md) for remaining checks.
