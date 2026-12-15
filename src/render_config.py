#!/usr/bin/env python3
"""Render the deployed camera configuration without committing device identity."""
import argparse
import ipaddress
from pathlib import Path
import re

TAILNET = ipaddress.ip_network('100.64.0.0/10')
TAILNET6 = ipaddress.ip_network('fd7a:115c:a1e0::/48')
PROJECT = Path(__file__).resolve().parents[1]
HERE = PROJECT / 'install'


def tailnet_v6(value):
    address = ipaddress.ip_address(value)
    if '%' in value or address.version != 6 or address not in TAILNET6:
        raise ValueError('Expected a single Tailscale IPv6 address.')
    return str(address)


PROFILES = ('1080p30', 'fast-720p', 'fastest', 'vga90', 'vga-max')


def camera_profile(profile, modes):
    """Select a real sensor mode listed for camera index 0, without upscaling."""
    if profile == '1080p30':
        return 1920, 1080, 30, ''
    if profile not in PROFILES or not modes:
        raise ValueError('Fast profiles need rpicam-hello --list-cameras output.')
    candidates = []
    camera = None
    for line in modes.splitlines():
        header = re.match(r'^\s*(\d+)\s*:', line)
        if header:
            camera = int(header[1])
        if camera != 0:
            continue
        for match in re.finditer(r'(\d+)x(\d+)\s+\[(\d+(?:\.\d+)?)\s+fps\b', line):
            width, height = int(match[1]), int(match[2])
            fps = int(float(match[3]))
            if profile in ('vga90', 'vga-max'):
                # Require the exact 4:3 mode on this camera. A high-rate
                # 640x360 crop or a second camera is not a substitute.
                if (width, height) == (640, 480):
                    candidates.append(min(90, fps))
                continue
            if width >= 1280 and height >= 720:
                out_width = 1280
            elif profile == 'fastest' and width >= 640 and height >= 360:
                out_width = 640
            else:
                continue
            if fps > 30:
                candidates.append((min(60, fps), out_width, -width * height, width, height))
    if profile in ('vga90', 'vga-max'):
        best = max(candidates, default=0)
        if best <= 30:
            raise ValueError('Camera 0 has no 640x480 sensor mode above 30 fps.')
        if profile == 'vga90' and best < 90:
            raise ValueError(f'Camera 0 only offers {best} whole fps at 640x480. '
                             'Use vga-max to accept that rate.')
        return 640, 480, best, 'rpiCameraMode: "640:480"\n    '
    if not candidates:
        raise ValueError('Camera 0 reports no suitable mode above 30 fps. Keep the current configuration.')
    fps, out_width, _, width, height = max(candidates)
    return out_width, out_width * 9 // 16, fps, f'rpiCameraMode: "{width}:{height}"\n    '


def render(tailscale_ip, service_user, tailscale_ipv6=None, rtsp_reader_ipv6=None,
           *, profile='1080p30', modes=None):
    address = ipaddress.ip_address(tailscale_ip)
    if address.version != 4 or address not in TAILNET:
        raise ValueError('Use this Pi\'s Tailscale IPv4 address, not a LAN or wildcard address.')
    if not re.fullmatch(r'[a-z_][a-z0-9_-]{0,31}', service_user):
        raise ValueError('Invalid Linux service user name.')
    width, height, fps, mode = camera_profile(profile, modes)
    names = ['mediamtx.yml', 'camera-feed.service']
    variables = dict(WIDTH=str(width), HEIGHT=str(height), FPS=str(fps), SENSOR_MODE=mode,
                     TAILSCALE_IP=str(address), SERVICE_USER=service_user,
                     RTSP_ADDRESS=f'{address}:8554', OTHER_READERS='', WAIT_FOR_IPV6='')
    if tailscale_ipv6 is not None or rtsp_reader_ipv6 is not None:
        camera, reader = tailnet_v6(tailscale_ipv6), tailnet_v6(rtsp_reader_ipv6)
        if camera == reader:
            raise ValueError('Camera and server must be distinct peers.')
        # The local socket proxy uses the Pi's own address as its source.
        variables.update(TAILSCALE_IPV6=camera, RTSP_ADDRESS=f'"[{camera}]:8554"',
                         OTHER_READERS=f', "{reader}/128", "{camera}/128"',
                         WAIT_FOR_IPV6=(
                             "ExecStartPre=/bin/sh -c 'until /usr/sbin/ip -6 -o address show dev tailscale0 "
                             f'2>/dev/null | /usr/bin/grep -Fq " {camera}/"; do /bin/sleep 1; done' + "'\n"
                         ))
        names += ['camera-rtsp4.socket', 'camera-rtsp4.service']
    result = {}
    for name in names:
        text = (HERE / (name + '.in')).read_text()
        for key, value in variables.items():
            text = text.replace(f'__{key}__', value)
        result[name] = text
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tailscale-ip', required=True)
    parser.add_argument('--capture-profile', choices=PROFILES, default='1080p30')
    parser.add_argument('--camera-modes', type=Path, help='Output from rpicam-hello --list-cameras')
    parser.add_argument('--tailscale-ipv6')
    parser.add_argument('--rtsp-reader-ipv6')
    parser.add_argument('--user', required=True, help='Existing local Linux account')
    parser.add_argument('--output', type=Path, default=HERE.parent / 'build' / 'config')
    args = parser.parse_args()
    modes = args.camera_modes.read_text() if args.camera_modes else None
    try:
        files = render(args.tailscale_ip, args.user, args.tailscale_ipv6, args.rtsp_reader_ipv6,
                       profile=args.capture_profile, modes=modes)
    except ValueError as exc:
        parser.error(str(exc))
    width, height, fps, _ = camera_profile(args.capture_profile, modes)
    print(f'Requested output {width}x{height} at {fps} fps. Verify the actual rate and doorway framing.')
    args.output.mkdir(parents=True, exist_ok=True)
    args.output.chmod(0o700)
    for name, text in files.items():
        path = args.output / name
        path.write_text(text)
        path.chmod(0o600)
    print(f'Rendered {len(files)} files in {args.output}')


if __name__ == '__main__':
    main()
