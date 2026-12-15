#!/usr/bin/env bash
# Install on the Pi only. Requires configured Tailscale and a working camera.
set -euo pipefail
project_install_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
service_user=""
tailnet_ip=""
tailnet_ipv6=""
reader_ipv6=""
capture_profile="1080p30"
while (($#)); do
  case "$1" in
    --capture-profile) capture_profile="${2:?Missing --capture-profile value}"; shift 2 ;;
    --user) service_user="${2:?Missing --user value}"; shift 2 ;;
    --tailscale-ip) tailnet_ip="${2:?Missing --tailscale-ip value}"; shift 2 ;;
    --tailscale-ipv6) tailnet_ipv6="${2:?Missing --tailscale-ipv6 value}"; shift 2 ;;
    --rtsp-reader-ipv6) reader_ipv6="${2:?Missing --rtsp-reader-ipv6 value}"; shift 2 ;;
    *) printf 'Usage: sudo %s --user USER --tailscale-ip IP [--capture-profile 1080p30|fast-720p|fastest|vga90|vga-max] [--tailscale-ipv6 PI --rtsp-reader-ipv6 SERVER]\n' "$0" >&2; exit 2 ;;
  esac
done
[[ $EUID -eq 0 ]] || { printf 'Run with sudo on the Pi.\n' >&2; exit 1; }
[[ "$(uname -s)" == Linux && "$(uname -m)" == aarch64 ]] || { printf 'Requires 64-bit ARM Linux.\n' >&2; exit 1; }
[[ -n "$service_user" && -n "$tailnet_ip" ]] || { printf 'Both --user and --tailscale-ip are required.\n' >&2; exit 2; }
for program in python3 curl sha256sum tar systemctl ip; do command -v "$program" >/dev/null; done
id "$service_user" >/dev/null
getent group video >/dev/null
getent group render >/dev/null
systemctl is-active --quiet tailscaled
grep -Fq " $tailnet_ip/" < <(ip -4 -o address show dev tailscale0) || { printf 'Address is not assigned to tailscale0.\n' >&2; exit 1; }

extra=()
if [[ -n "$tailnet_ipv6" || -n "$reader_ipv6" ]]; then
  tailnet_ipv6="$(python3 -c 'import ipaddress,sys; print(ipaddress.IPv6Address(sys.argv[1]))' "$tailnet_ipv6")"
  grep -Fq " $tailnet_ipv6/" < <(ip -6 -o address show dev tailscale0) || { printf 'IPv6 address is not assigned to tailscale0.\n' >&2; exit 1; }
  [[ -x /usr/lib/systemd/systemd-socket-proxyd ]] || { printf 'Install systemd-socket-proxyd for IPv4 compatibility.\n' >&2; exit 1; }
  extra=(--tailscale-ipv6 "$tailnet_ipv6" --rtsp-reader-ipv6 "$reader_ipv6")
fi

project_stage_dir="$(mktemp -d)"
trap 'rm -rf -- "$project_stage_dir"' EXIT
if [[ "$capture_profile" != 1080p30 ]]; then
  # Refuse unsupported modes before touching any running camera services.
  rpicam-hello --list-cameras > "$project_stage_dir/modes.txt" 2>&1
  extra+=(--capture-profile "$capture_profile" --camera-modes "$project_stage_dir/modes.txt")
fi
python3 "$project_install_dir/../src/render_config.py" --tailscale-ip "$tailnet_ip" --user "$service_user" --output "$project_stage_dir/config" "${extra[@]}"
readarray -t release < <(python3 - "$project_install_dir/mediamtx-release.json" <<'PY'
import json, sys
r = json.load(open(sys.argv[1]))
for key in ('url', 'sha256', 'deployed_binary_sha256'):
    print(r[key])
PY
)
curl --fail --location --proto '=https' --tlsv1.2 "${release[0]}" --output "$project_stage_dir/mediamtx.tar.gz"
printf '%s  %s\n' "${release[1]}" "$project_stage_dir/mediamtx.tar.gz" | sha256sum --check --status
tar -xzf "$project_stage_dir/mediamtx.tar.gz" -C "$project_stage_dir" mediamtx LICENSE
printf '%s  %s\n' "${release[2]}" "$project_stage_dir/mediamtx" | sha256sum --check --status

# Stage and verify everything before replacing the existing service files.
install -d -m 755 /opt/camera-feed /etc/camera-feed
for file in /etc/camera-feed/mediamtx.yml /etc/systemd/system/camera-feed.service /etc/systemd/system/camera-rtsp4.{socket,service}; do
  if [[ -f "$file" ]]; then cp -p -- "$file" "$file.backup-$(date +%Y%m%d-%H%M%S)"; fi
done
if [[ -f /opt/camera-feed/mediamtx ]]; then cp -p /opt/camera-feed/mediamtx /opt/camera-feed/mediamtx.previous; fi
active_tunnels=()
for unit in camera-tunnel.service attendance-camera-tunnel.service; do
  if systemctl is-active --quiet "$unit"; then active_tunnels+=("$unit"); fi
done
if [[ -f /etc/systemd/system/camera-rtsp4.socket ]]; then
  systemctl disable --now camera-rtsp4.socket
  systemctl stop camera-rtsp4.service
fi
if systemctl is-active --quiet camera-feed.service; then systemctl stop camera-feed.service; fi
install -m 755 "$project_stage_dir/mediamtx" /opt/camera-feed/mediamtx
install -m 644 "$project_stage_dir/LICENSE" /opt/camera-feed/LICENSE
install -m 644 "$project_stage_dir/config/mediamtx.yml" /etc/camera-feed/mediamtx.yml
install -m 644 "$project_stage_dir/config/camera-feed.service" /etc/systemd/system/camera-feed.service
if [[ -n "$tailnet_ipv6" ]]; then
  install -m 644 "$project_stage_dir"/config/camera-rtsp4.{socket,service} /etc/systemd/system/
fi
systemctl daemon-reload
systemctl enable --now camera-feed.service
if [[ -n "$tailnet_ipv6" ]]; then
  systemctl enable --now camera-rtsp4.socket
  printf 'Direct RTSP: rtsp://[%s]:8554/cam\n' "$tailnet_ipv6"
fi
for unit in "${active_tunnels[@]}"; do systemctl start "$unit"; done
systemctl --no-pager --full status camera-feed.service
printf '\nRTSP: rtsp://%s:8554/cam\nBrowser: http://%s:8889/cam\n' "$tailnet_ip" "$tailnet_ip"
