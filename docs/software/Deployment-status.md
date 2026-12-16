# Deployment status — December 15, 2026

[Live camera](https://attendance.purduehackers.com/live) opens the annotated stream.
[Dashboard](https://attendance.purduehackers.com/) manages sessions and calibration.
Both use Purdue Hackers ID with organizer or admin access. An active session is
optional for the live view. Without a session, crossings appear briefly on screen
and do not change stored attendance totals.

At the last check the Pi was offline and the worker flagged the active
session for reconciliation. Verify the headcount before relying on occupancy.
The existing production path uses reverse SSH to loopback port 18554, the
Python worker, Rust bridge, Redis and Vercel. The Pi preview is at
`http://<PI_TAILSCALE_IP>:8889/cam/` on the tailnet when online.

The [Bun gateway](Gateway.md) is enabled privately on phack.sh. Both paths
export [Prometheus metrics](Metrics.md). Private TLS, synthetic streaming and
a real Prometheus scrape passed. Shared Caddy, DNS and the Pi remain unchanged.

The worker starts with six ONNX threads on one CPU socket. Under sustained
CPU contention it switches to four independent single-threaded calls.
Both modes use the same full-precision model and a 90 fps ceiling. On a
640×480 stream the detector uses the full frame at 128×96.
The [server replays](Head-detection.md#shared-server-load) include a viewer,
a temporary database and the actual worker. The Pi stayed offline.
Turning it on alone resumes 1080p30. Switching modes requires the
[Pi capture check](Install.md#higher-frame-rates) and a framing check.

The restart preserved every calibration, active session and minute row.
Both private metrics sockets reported a healthy worker. The active session
was already flagged for reconciliation and still needs a headcount.

## Worker rollback

The latest December 15 update pins each primary ONNX thread to one
physical core and speeds up recovery after CPU bursts. The model,
calibration and counting rules are unchanged. See the
[per-frame traces and replays](Head-detection.md#slow-frames-on-the-shared-server).
To disable only pinning, set `inference_pin_threads = false` in the
private worker configuration and restart `attendance-server`.

To undo both scheduling changes, stop `attendance-server`. Restore
`src/attendance_camera/{config,inference,vision}.py` and `local/server.toml`
from `local/head-backups/20261216T042800Z-pre-recovery/` on phack.sh.
Start the worker again. Keep the current SQLite database and environment.

### Previous sparse model deployment

The December 15 late-evening deployment uses the sparse FP32 graph and
checks for recovery sooner after a brief CPU stall. Both inference modes
matched the previous detector on 763 frames. The installed model is
`local/models/v8n-head-sparse.onnx`. See the [replay results](Head-detection.md#quiet-server-replays).

The server still uses the earlier directory layout. To undo this update,
stop `attendance-server` and restore `src/attendance_camera/inference.py`,
`src/attendance_camera/vision.py` and `local/server.toml` from
`local/head-backups/20261216T034731Z-pre-sparse/` on phack.sh.
Start the worker again. This selects the preserved `v8n-head-gated.onnx`.
Keep the current SQLite database and environment.

### Previous adaptive deployment

The December 15 evening
backup is `local/head-backups/20261215T234151Z-pre-adaptive/` on phack.sh.
To roll back, stop `attendance-server`, copy the four files under
`src/attendance_camera/` and `local/server.toml` from that directory to
their corresponding paths, then start the worker. Leave the current database
and environment intact. The original `local/models/v8n-head-dynamic.onnx`
remains in place. To disable only adaptive scheduling set
`inference_fallback_jobs = 0` and restart the worker.

### Earlier six-thread deployment

The earlier low-latency rollout
updated `src/attendance_camera/{config,inference,runtime,vision}.py`,
the inference settings in `local/server.toml` and the
[worker CPU affinity](Server.md#models-and-performance). The matching backups are
under `local/head-backups/20261215T060137Z-pre-fast-vga/` on phack.sh.
To remove CPU pinning, move `phack-cpu.conf` out of the service drop-in
directory and run `systemctl --user daemon-reload`. Five ONNX threads
worked well without pinning. To return to the earlier parallel settings,
also set `head_vga_fast = false`, `inference_jobs = 4` and `inference_threads = 1`.
Restart `attendance-server` to apply changes. For a full code rollback,
stop the worker and restore the four files and matching config together
before starting it. Keep the current database and environment.

### Preceding parallel worker

The following rollback paths refer to the server layout before the
[monorepo migration](Server.md#updating-an-existing-checkout). Use them only
after rolling back the low-latency changes. To undo only the 4:3 padding adjustment, restore `src/attendance_camera/vision.py`
from `local/head-backups/20261215T050907Z-vga-padding` and restart the worker.
For a full rollback, also restore `src/attendance_camera/{capture,config,runtime}.py`,
`pyproject.toml`, `uv.lock` and `local/server.toml` from
`local/head-backups/20261215T045655Z-parallel90` on the server, then restart
only `attendance-server`. The old worker ignores `inference.py`. Keep the
live database. The preceding 30 fps backup is `20261215T035041Z-fps`.

## Earlier on-camera checks

The worker uses [the single-pass head profile](../../apps/worker/config/head-live.example.toml).
The installed boundary is horizontal at 53.68% of frame height. A head moving down
enters, and a head moving up exits. The operator confirmed the order of one
round trip and a replay counted one exit followed by one entry. The Pi sends
1080p30. The server downsizes to 720p and processes 30 frames per second.
A 30-second check received 901 distinct frames through the bridge with no
skipped frames at the detector. The live page reports input, model and view
rates separately. Group accuracy and other lighting still need measurement.

The live viewer with separate rates is `dpl_5MbHppa6Vw5HcUGCqx3Wh3jYRMqV`.
To revert only the first-observation tracking change, restore the two Python
files in `local/head-backups/20261215T002649Z` and restart the worker.
The rollback for the 30 fps profile is the 12 fps backup at
`local/head-backups/20261215T001535Z`. Its matching web deployment is
`dpl_DvQUHFi11dW8LC3XxH1NtzLL7Bvn`. Restore only source, config and binary
from that snapshot as described below. Keep the live SQLite database.

The pre-change source, service binary, configuration, and SQLite snapshot are in
`local/head-backups/20261215T000318Z` on the PH server. To roll back the server,
stop both user services, restore the paths listed in its `files.json`, and start
both services again. The old calibration has its own key. Preserve the current
database to retain any newer sessions. The previous web release is
`dpl_HYsqFwm7aaUYsbSk5VVnrdxZi9bh`.

## Historical notes

The November work below describes earlier approaches. The Pi publisher was never
needed for the current deployment. Keep the existing SSH tunnel in service.

## November 9 handoff (historical)

The authenticated dashboard is live at **https://attendance.purduehackers.com**. Sign in with Purdue Hackers ID; only the signed `organizer` or `admin` role is accepted. Sessions expire after one hour. The Vercel project is `attendance-camera` in the `purdue-hackers` team and deploys from this repository's `main` branch.

Both `attendance-server.service` and `attendance-bridge.service` run as enabled systemd user services under `p-attendance`. The Redis service is the existing shared PH instance; nothing was provisioned on Upstash. Video uses transient Pub/Sub messages, while the counting worker keeps aggregate records in its existing SQLite database.

## ID, dashboard, and Redis

The public dashboard uses the official Purdue Hackers Astro components and theme.
The Rust relay handles OpenID Connect with PKCE, browser-bound state, nonce and
signature verification. The registered callback is
`https://attendance.purduehackers.com/api/auth/callback/purduehackers` and the
requested scopes are `openid profile roles`. Client secrets stay in private
Vercel environment variables. The old shared browser password is no longer
accepted by the public relay; the worker keeps its separate loopback credential.

The `attendance` user now exists in `/etc/redis/acl.conf`. Its saved credential
has been verified over TLS, loaded into the bridge and Vercel, and synchronized
with the running Redis user. The temporary previous password was removed.
The old generated `local/redis-attendance.acl` is superseded; do not append it.
Short-lived authentication state uses expiring `attendance:v1:auth:*` keys.
Video and control messages continue to use transient Pub/Sub.

## Historical alternative — Pi publisher

The Pi still provides its H.264 1920×1080 30 fps feed, but SSH closes before authentication. An earlier shell also reported an I/O error. The new publisher cannot be installed until shell access is restored.

An ARM64 binary, systemd unit, private publisher configuration and installer are ready in `local/pi-publisher/` on the development Mac and `/proj/attendance/attendance-camera/local/pi-publisher/` on the PH server. This directory contains the camera publishing token and must not be committed or published. The Pi receives no Redis credential or organizer password.

Once SSH works:

1. Install FFmpeg on the Pi if absent, transfer the private bundle, and run its `install.sh` with sudo.
2. Verify the publisher's service and a live decode at the PH bridge's loopback `http://127.0.0.1:18555/cam.ts`.
3. Set `ATTENDANCE_CAMERA_URL=http://127.0.0.1:18555/cam.ts` in the worker's private `local/server.env`, then restart `attendance-server.service` as `p-attendance`.
4. Verify fresh status and preview through the website. Run controlled entry/exit checks after the camera is mounted and calibrated.
5. Disable the Pi's old `attendance-camera-tunnel.service`, verify the new path remains healthy, then remove only its dedicated restricted key from the original SSH account.

Until these steps are completed, the normal feed keeps using its existing SSH tunnel. The new video path was tested using a **temporary Mac publisher**, which was stopped afterward; normal operation does not depend on that test process. The public dashboard already communicates with the PH worker through the new Redis bridge.

See [Transport](./Transport.md) for configuration, architecture and rollback details, and [verification status](../verification.md) for measured results and remaining hardware validation.
