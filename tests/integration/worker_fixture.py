"""Local, synthetic attendance worker shared by both transport tests."""
import asyncio
from http.server import BaseHTTPRequestHandler
import json
import socket
import time

import httpx


def port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


class Backend(BaseHTTPRequestHandler):
    expected_auth = None
    mutations = 0
    available = True
    fresh = True
    session = None

    def log_message(self, *_):
        pass

    def do_GET(self):
        if self.expected_auth and (self.headers.get("Authorization") != self.expected_auth
                                   or self.headers.get("Cookie")):
            return self.send_error(401)
        if self.path.startswith("/internal/frame?"):
            time.sleep(1/30)
            frame = {"sequence": time.time_ns() // 1000, "captured": int(time.time()*1000)}
            body = json.dumps(frame).encode() + b"\n\xff\xd8fixture\xff\xd9"
            self.send_response(200)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if not Backend.available:
            self.send_error(503)
            return
        body = json.dumps({
            "source": "fixture", "path": self.path,
            "fresh": Backend.fresh, "calibrated": True, "frame_age_seconds": 0.04,
            "captured_frames": 125, "processed_frames": 120, "skipped_frames": 4,
            "inference_ms": 20.5, "detections": 2, "session": Backend.session,
            "detail": "sensitive-camera-url",
        }).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length", 0)))
        Backend.mutations += 1
        self.do_GET()

    do_PUT = do_POST


async def wait_ready(http, url):
    for _ in range(100):
        try:
            if (await http.get(url + "/healthz")).status_code == 200:
                return
        except httpx.TransportError:
            pass
        await asyncio.sleep(0.05)
    raise AssertionError(f"Service failed to start: {url}")
