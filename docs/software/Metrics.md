# Attendance metrics

The [Bun gateway](Gateway.md) and legacy Rust bridge each serve Prometheus
text at `GET /metrics` on a private Unix socket. Each reads the worker's
loopback status API once per scrape and reports its own stream counters. Scraping does not start a viewer or activate JPEG
encoding. The socket exposes no video, track IDs, session IDs, URLs or secrets.
Treat occupancy and attendance totals as organizer data.

## Read the deployed exporter

From a machine with the `hackers` SSH alias and access to the attendance project,
run a single scrape.

```sh
ssh hackers 'curl -fsS --unix-socket /proj/attendance/sockets/attendance-metrics.sock http://localhost/metrics'
```

Use `attendance-metrics.sock` for the current Vercel route and
`attendance-gateway.sock` for the replacement. Point the collector at the
route serving viewers. Scraping both as one job can double-count the same
worker and session. Both sockets were checked with a temporary Prometheus
collector. No permanent shared collector configuration has been applied.

For a conventional Prometheus server, keep this tunnel open on the collector host.

```sh
ssh -NT -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 \
  -L 127.0.0.1:9816:/proj/attendance/sockets/attendance-metrics.sock hackers
```

Use [prometheus.example.yml](../../deploy/monitoring/prometheus.example.yml) as a standalone
config or merge its job into `scrape_configs`. Verify the tunnel with
`curl -fsS http://127.0.0.1:9816/metrics | promtool check metrics`. The local port
exists only while SSH is running. Use this option on a trusted collector host
since other local processes can also connect to its loopback address.

## Shared Hacker server collector

The shared VictoriaMetrics container can scrape the project socket directly.
This step requires a server administrator. The deployed exporter works
independently of this configuration. Keep the entire project and credentials
outside the container by mounting only the sockets directory.

1. Add the following under `[Container]` in the managed source for
   `/etc/containers/systemd/victoriametrics.container`.

   ```ini
   Mount=type=bind,src=/proj/attendance/sockets,dst=/run/attendance,ro=true,bind-propagation=rslave
   ```

2. Append the job in [victoriametrics-attendance.example.yml](../../deploy/monitoring/victoriametrics-attendance.example.yml)
   to the existing `scrape_configs` list in `/etc/monitoring/prometheus-scrape-configs.yml`.
   Keep the existing jobs. The `__unix_socket__` label follows the server's quota exporter.
3. Reload systemd and restart VictoriaMetrics for the new mount in a suitable
   maintenance window. In Grafana Explore check `up{job="attendance"}` and
   `attendance_worker_up{job="attendance"}`. Both should be 1. A disconnected Pi
   still yields a successful scrape with `attendance_camera_fresh` equal to 0.

## Interpret the metrics

| PromQL | Meaning |
| --- | --- |
| `up{job="attendance"}` | Prometheus could scrape the exporter. |
| `attendance_worker_up` | The worker returned valid status within two seconds. |
| `attendance_camera_fresh` | A processed frame arrived within the worker's three-second freshness window and the worker is running. |
| `attendance_camera_calibrated` | Counting boundary saved. |
| `attendance_camera_frame_age_seconds` | Age of the last analyzed frame since arrival on the server. Absent before the first frame. |
| `rate(attendance_camera_frames_captured_total[1m])` | Frames per second decoded by the worker. |
| `rate(attendance_camera_frames_processed_total[1m])` | Frames per second analyzed by the model. |
| `increase(attendance_camera_frames_skipped_total[5m])` | Decoded frames skipped before analysis over five minutes. |
| `attendance_camera_inference_seconds * 1000` | Latest detection and tracking duration in milliseconds. |
| `attendance_camera_detections` | Boxes in the latest fresh frame. |
| `rate(attendance_stream_frames_published_total[1m])` | Frames per second sent to at least one viewer or legacy Redis subscriber. Zero is normal without viewers. |
| `rate(attendance_stream_bytes_published_total[1m]) * 8` | Live payload bits per second before fan-out. |
| `increase(attendance_stream_disconnects_total[5m])` | Unexpected stream fetch or legacy Redis transport failures over five minutes. |
| `attendance_session_active` | An attendance session is open. |
| `attendance_session_occupancy` | Current estimate after corrections. |
| `attendance_session_entrances`, `attendance_session_exits` | Counts in the open session. These gauges reset at session boundaries. |
| `attendance_session_needs_reconciliation` | A manual headcount is needed before trusting occupancy. |

Camera counters reset with the worker and stream counters with their exporter.
Stream counters count each packet once before fan-out. The viewer's **View**
rate measures rendering in the browser. Inference and detection samples are
omitted when stale. Session-specific values are omitted when no session is
open. When worker status is unavailable, only the stream counters and
`attendance_worker_up 0` are returned. Preserve missing samples as gaps.

## Reproduce the deployment

The [gateway setup](Gateway.md#reproduce-the-private-service) includes the
private exporter. For a fresh legacy bridge with metrics support, run the following as `p-attendance`
from the checkout after installing the [bridge](Transport.md). The drop-in
sets `ATTENDANCE_METRICS_SOCKET` and allows writes to the socket directory.
Without that environment variable the listener stays disabled.

```sh
install -d -m 0750 "$HOME/sockets"
install -Dm600 deploy/server/attendance-bridge.service.d/metrics.conf \
  "$HOME/.config/systemd/user/attendance-bridge.service.d/metrics.conf"
systemctl --user daemon-reload
systemctl --user restart attendance-bridge
curl -fsS --unix-socket "$HOME/sockets/attendance-metrics.sock" http://localhost/metrics
```

The socket mode is 0660. Keep this directory dedicated to monitoring sockets
and restrict access to the project group. There is no public metrics route on
Vercel or either TCP listener.
