#!/usr/bin/env python3
"""Switch an installed camera in place. Run on the Pi, dry-run by default."""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time

from render_config import camera_profile

CONFIG = Path("/etc/camera-feed/mediamtx.yml")
TUNNELS = ("camera-tunnel.service", "attendance-camera-tunnel.service")


def plan(text, profile, modes):
    """Change only capture fields in the installed single-camera template."""
    width, height, fps, mode = camera_profile(profile, modes)
    if text.count("    source: rpiCamera\n") != 1 or "  cam:\n" not in text:
        raise ValueError("Expected the attendance camera's single cam path")
    text = re.sub(r"^    rpiCameraMode: [^\n]*\n", "", text, flags=re.M)
    for key, value in (("Width", width), ("Height", height), ("FPS", fps), ("IDRPeriod", fps)):
        prefix = mode if key == "Width" else ""
        text, count = re.subn(
            rf"^    rpiCamera{key}: [0-9]+$",
            f"    {prefix}rpiCamera{key}: {value}",
            text,
            flags=re.M,
        )
        if count != 1:
            raise ValueError(f"Expected a single rpiCamera{key} in the installed template")
    address = re.findall(r'^rtspAddress: "?([0-9a-fA-F.:\[\]]+):8554"?$', text, re.M)
    if len(address) != 1:
        raise ValueError("Cannot determine the existing RTSP listener")
    return text, f"rtsp://{address[0]}:8554/cam", (width, height, fps)


def verify(data, target):
    width, height, fps = target
    stream = data["streams"][0]
    if (stream["width"], stream["height"]) != (width, height):
        raise ValueError("Unexpected camera dimensions")
    pts = [float(p["pts_time"]) for p in data["packets"] if "pts_time" in p]
    if len(pts) < 2 or pts[-1] - pts[0] < 4 or any(b <= a for a, b in zip(pts, pts[1:])):
        raise ValueError("Insufficient or non-advancing RTSP timestamps")
    rate = (len(pts) - 1) / (pts[-1] - pts[0])
    if not fps * 0.97 <= rate <= fps * 1.03:
        raise ValueError(f"Expected {fps} fps, measured {rate:.2f} fps")
    return rate


def probe(url, target):
    # Read packet timestamps only. No recoding, storage or second camera process.
    for attempt in range(3):
        time.sleep(2)
        try:
            data = subprocess.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-rtsp_transport",
                    "tcp",
                    "-select_streams",
                    "v:0",
                    "-read_intervals",
                    "%+6",
                    "-show_entries",
                    "stream=width,height:packet=pts_time",
                    "-of",
                    "json",
                    url,
                ],
                timeout=15,
            )
            return verify(json.loads(data), target)
        except (subprocess.SubprocessError, ValueError, IndexError, KeyError):
            if attempt == 2:
                raise


def active(unit):
    return subprocess.run(["systemctl", "is-active", "--quiet", unit]).returncode == 0


def replace_and_restart(path, text, tunnels):
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False) as tmp:
        tmp.write(text)
    try:
        shutil.copymode(path, tmp.name)
        os.chown(tmp.name, path.stat().st_uid, path.stat().st_gid)
        os.replace(tmp.name, path)
    finally:
        Path(tmp.name).unlink(missing_ok=True)
    subprocess.run(["systemctl", "restart", "camera-feed.service"], check=True)
    for unit in tunnels:
        subprocess.run(["systemctl", "start", unit], check=True)


def switch(path, profile, modes, apply):
    old = path.read_text()
    new, url, target = plan(old, profile, modes)
    print(f"Target {target[0]}x{target[1]} at {target[2]} fps")
    if not apply:
        print("Dry run. Use --apply during an idle window to change the feed.")
        return
    if not shutil.which("ffprobe") or not active("camera-feed.service"):
        raise RuntimeError("Need ffprobe and a running camera-feed service to verify the change")
    tunnels = [unit for unit in TUNNELS if active(unit)]
    if new != old:
        backup = path.with_name(f"{path.name}.backup-{time.time_ns()}")
        shutil.copy2(path, backup)
        print(f"Previous configuration saved at {backup}")
    try:
        if new != old:
            replace_and_restart(path, new, tunnels)
        rate = probe(url, target)
        print(f"Verified {rate:.2f} fps locally. Check the live page and calibration.")
    except BaseException:
        if new != old:
            print("Camera check failed. Restoring previous configuration.")
            replace_and_restart(path, old, tunnels)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "profile", choices=["vga90", "vga-max", "1080p30"], default="vga90", nargs="?"
    )
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    if args.apply and os.geteuid():
        parser.error("Run with sudo to apply a profile")
    try:
        modes = (
            None
            if args.profile == "1080p30"
            else subprocess.check_output(
                ["rpicam-hello", "--list-cameras"], text=True, stderr=subprocess.STDOUT, timeout=20
            )
        )
        switch(CONFIG, args.profile, modes, args.apply)
    except (ValueError, OSError, subprocess.SubprocessError, RuntimeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
