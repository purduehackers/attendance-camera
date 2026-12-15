# Attendance camera

A doorframe camera for [Purdue Hackers](https://purduehackers.com) Hack Nights. A Raspberry Pi streams video to the PH server. The server tracks heads across a line in the doorway and saves aggregate counts in SQLite. Organizers can watch the annotated feed, correct the count and export a session.

[Dashboard](https://attendance.purduehackers.com/) · [Live view](https://attendance.purduehackers.com/live) · [Deployment status](docs/software/Deployment-status.md) · [Build guide](hardware/README.md)

<p>
  <a href="hardware/photos/mounted.jpg"><img alt="Black enclosure above the Hack Night doorway" src="hardware/photos/mounted.jpg" width="32%"></a>
  <a href="hardware/photos/camera-pod.jpg"><img alt="Purdue Hackers logo and downward-facing camera pod" src="hardware/photos/camera-pod.jpg" width="32%"></a>
  <a href="hardware/photos/clamps.jpg"><img alt="Clamping screws on either side of the camera pod" src="hardware/photos/clamps.jpg" width="32%"></a>
</p>

## Try it locally

With [uv](https://docs.astral.sh/uv/) and Make installed, run `make demo` from the repository root. Open [localhost on port 8000](http://127.0.0.1:8000) and start a session. The demo uses synthetic crossings and a separate database. It runs without a camera, model download or PH ID account.

## Find your way around

| Directory | What lives here |
| --- | --- |
| [apps/camera](apps/camera/) | Pi configuration, MediaMTX installer and capture profiles |
| [apps/worker](apps/worker/) | Python capture, ONNX head detection, ByteTrack, crossing logic and SQLite |
| [apps/dashboard](apps/dashboard/) | Astro pages, calibration controls and live video overlays |
| [apps/gateway](apps/gateway/) | Bun service for PH ID sign-in, API, WebSocket and metrics on phack.sh |
| [apps/transport](apps/transport/) | Existing Rust bridge and Redis transport. The [Vercel entry point](api/relay.rs) loads the relay from this crate. |
| [hardware](hardware/README.md) | [v29 CAD](hardware/cad/v29/), printer projects, assembly notes, photos and earlier revisions |
| [deploy](deploy/) | Server units, Caddy routing and monitoring templates |
| [tests/integration](tests/integration/) | End-to-end tests with temporary services and a local identity provider |

## Work on the project

Run `make setup` once, then `make check` for the full suite. See [local development](docs/software/LocalDevelopment.md) for prerequisites and per-app commands. Keep machine settings, databases, models and camera footage in ignored `local/`.

- [Install the Pi](docs/software/Install.md) · [Switch to VGA90](docs/software/Install.md#higher-frame-rates)
- [Configure counting](docs/software/Server.md) · [Head detection and benchmarks](docs/software/Head-detection.md#vga-at-90-fps)
- [Public transport](docs/software/Transport.md) · [Private gateway and migration](docs/software/Gateway.md) · [Prometheus](docs/software/Metrics.md)
- [Documentation index](docs/README.md) · [Verification](docs/verification.md)
