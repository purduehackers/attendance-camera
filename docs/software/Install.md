# Camera feed

This captures the working Pi deployment as portable templates, with a new installer for reproducing it. The deployed configuration and binary were checked on 2026-11-08; the installer has not yet been exercised on a fresh Pi. See [verification](../verification.md).

MediaMTX is pinned to [v1.21.3](https://github.com/bluenviron/mediamtx/releases/tag/v1.21.3). The installer downloads the official ARM64 archive, verifies its SHA-256 and the extracted binary against [mediamtx-release.json](../../apps/camera/install/mediamtx-release.json), and installs the upstream license alongside it. No MediaMTX binary is vendored here.

## Configure and install

Run on the Pi from a checkout of this repository. Replace the shell variables with the Pi's Tailscale IPv4 address and an existing local account. Do not commit these values.

```sh
tailscale ip -4
export CAMERA_TAILSCALE_IP='replace-with-pi-tailscale-ip'
export CAMERA_SERVICE_USER='replace-with-existing-linux-user'

# Optional: inspect the rendered files before installation.
python3 apps/camera/src/render_config.py \
  --tailscale-ip "$CAMERA_TAILSCALE_IP" \
  --user "$CAMERA_SERVICE_USER"

sudo bash apps/camera/install/install.sh \
  --tailscale-ip "$CAMERA_TAILSCALE_IP" \
  --user "$CAMERA_SERVICE_USER"
```

The default renderer accepts an IPv4 address in Tailscale's `100.64.0.0/10` range. The installer also checks that the address is assigned to `tailscale0`. It installs:

| Location | Purpose |
|---|---|
| `/opt/camera-feed/mediamtx` | Pinned streaming server |
| `/opt/camera-feed/LICENSE` | MediaMTX upstream license |
| `/etc/camera-feed/mediamtx.yml` | Rendered camera configuration |
| `/etc/systemd/system/camera-feed.service` | Enabled boot service |

It backs up existing configuration and unit files with timestamp suffixes, saves the previous binary as `mediamtx.previous`, and restarts the camera service. Repeated installs replace that single previous-binary backup. Installation does not configure Wi-Fi, authenticate Tailscale or update the operating system.

The service waits for its configured Tailscale address before starting and restarts after failures. Changing the Pi's Tailscale address requires rendering and installing the configuration again.

## Higher frame rates

The server is configured to process up to 90 fps. Reconnecting the Pi
resumes its installed profile, last verified at 1080p30. The switch to VGA
requires a separate command. Run it during an idle window because the camera
and its active tunnel will restart.

From the Mac checkout use the same SSH destination you use to administer the
Pi. The first command checks camera 0 and the existing configuration. The
second applies the change. No checkout or model is needed on the Pi.

```sh
scripts/camera-profile.sh "$PI_SSH" vga90
scripts/camera-profile.sh "$PI_SSH" vga90 --apply
```

The helper transfers two Python files to a temporary directory. It requires
`rpicam-hello`, and uses sudo and `ffprobe` (from FFmpeg) for the switch.
When working directly on a Pi with a checkout, the equivalent command is
`sudo python3 apps/camera/src/switch_profile.py vga90 --apply`. A backup is saved beside
the existing MediaMTX configuration. The script preserves the listener, ACL,
encoder, bitrate and preview. It checks the dimensions and advancing RTSP
packet timestamps over six seconds, allowing a 3% rate tolerance. A failed
probe restores the old file and restarts the feed. The check does not measure
the number of unique exposures or the link to phack.sh.

| Profile | Behavior |
| --- | --- |
| `vga90` | Require a listed 640×480 sensor mode at or above 90 fps. Request 640×480 at 90 fps with a one-second keyframe interval. |
| `vga-max` | Request the best listed whole fps above 30 at 640×480, capped at 90. Use explicitly if the driver reports a lower maximum. |
| `1080p30` | Restore the original 1920×1080 at 30 fps with automatic mode selection. |

For a fresh installation use `--capture-profile vga90` with the installer
above. Its other profiles include `fast-720p` for 1280×720 and `fastest` for
1280×720 or 640×360, both capped at 60 fps. The installer validates the mode
list before replacing files. Use the in-place switch for automatic rollback.

After switching, compare **Input** and **Model** on the [live page](https://attendance.purduehackers.com/live)
for at least a minute. Confirm zero additional [skipped frames](Metrics.md).
The 4:3 sensor mode can change the field of view. Recheck both door edges,
the line and the deadband before counting. Test individual and paired passes
in both directions, including a pause and a turn-back. Reconcile the current
occupancy after any outage.

The [Raspberry Pi camera tools](https://www.raspberrypi.com/documentation/accessories/camera-software.html)
report mode rates and crops. The [pinned MediaMTX configuration](https://github.com/bluenviron/mediamtx/blob/v1.21.3/mediamtx.yml)
describes `rpiCameraMode` and `rpiCameraFPS`.

## Direct IPv6 RTSP

Use this mode when the server's system Tailscale interface has IPv6 only.
On the server get its address with `tailscale ip -6`. On the Pi confirm the
addresses using `tailscale ip`, then supply both optional flags together.

```sh
sudo bash apps/camera/install/install.sh \
  --user "$CAMERA_SERVICE_USER" --tailscale-ip "$(tailscale ip -4)" \
  --tailscale-ipv6 "$(tailscale ip -6)" --rtsp-reader-ipv6 "$SERVER_TAILSCALE_IPV6"
```

The renderer accepts distinct addresses in `fd7a:115c:a1e0::/48`. MediaMTX
listens for TCP RTSP only on the Pi's bracketed IPv6 address. The read ACL
adds the server and the Pi itself as individual IPv6 peers. The existing IPv4
WebRTC preview and ICE ports stay on the Pi's IPv4 address. A socket-activated
`systemd-socket-proxyd` forwards the old Tailscale IPv4 RTSP port to local
MediaMTX for the existing tunnel and IPv4 clients. The socket allows the
Tailscale IPv4 range. It runs only on the Pi. No extra tailscaled is needed.

The installer restarts an active camera tunnel after replacing the feed.
Use an idle window and check both address families and the WebRTC preview.
See the [server probe and migration steps](Gateway.md#cutover-and-rollback).
To restore the default configuration, rerun with only the original IPv4
and user arguments. This disables the IPv4 forwarding socket before restoring
MediaMTX's original listener. For a manual rollback, stop and disable
`camera-rtsp4.socket` and stop `camera-rtsp4.service` first.

## Maintenance

```sh
systemctl --no-pager --full status camera-feed.service
journalctl -u camera-feed.service -b --no-pager -n 100
sudo systemctl restart camera-feed.service
sudo systemctl disable --now camera-feed.service
```

For a rollback, stop the service, restore a matching saved unit/config pair and the previous binary, then run `sudo systemctl daemon-reload` and `sudo systemctl start camera-feed.service`. Check the journal after any change. Keep machine-specific diagnostics and generated files under the ignored `local/` or `build/` directories.
