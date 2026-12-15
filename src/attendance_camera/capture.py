"""Decode the camera continuously, with a short in-memory jitter buffer."""

from collections import deque
import threading
import time
from typing import NamedTuple

import av
import numpy as np


class CameraFrame(NamedTuple):
    sequence: int
    generation: int
    received: float
    media_time: float
    image: np.ndarray


class LatestFrame:
    def __init__(self, url: str, *, max_width=None, capacity=1):
        self.url = url
        self.stop_event = threading.Event()
        self.ready = threading.Condition()
        self.max_width = max_width
        self.thread = threading.Thread(target=self._read, name="camera-capture", daemon=True)
        self.frames = deque(maxlen=capacity)
        self.sequence = 0
        self.generation = 0
        self.source_fps = None
        self.error = "connecting"

    def start(self):
        self.thread.start()

    def stop(self):
        self.stop_event.set()
        self.thread.join(timeout=12)

    def read(self, timeout=0.2, *, until=None):
        with self.ready:
            self.ready.wait_for(
                lambda: self.frames or self.stop_event.is_set() or (until and until.done()),
                timeout,
            )
            return self.frames.popleft() if self.frames else None, self.error

    def _push(self, image, received, media_time):
        with self.ready:
            self.sequence += 1
            self.frames.append(CameraFrame(self.sequence, self.generation, received, media_time, image))
            self.error = None
            self.ready.notify()

    def _read(self):
        while not self.stop_event.is_set():
            try:
                options = {"fflags": "nobuffer", "max_delay": "500000"}
                if self.url.startswith(("rtsp://", "rtsps://")):
                    options["rtsp_transport"] = "tcp"
                with av.open(
                    self.url,
                    timeout=(5, 5),
                    options=options,
                ) as source:
                    # The processing ceiling can exceed the actual camera rate.
                    # Keep ByteTrack on the source time scale after a reconnect.
                    video = source.streams.video[0]
                    rate = float(video.average_rate or getattr(video, "guessed_rate", None) or 0)
                    self.source_fps = rate if 1 <= rate <= 120 else None
                    self.generation += 1
                    previous_pts = None
                    for frame in source.decode(video=0):
                        if self.stop_event.is_set():
                            break
                        # RTSP over TCP often delivers several frames at once.
                        # Preserve their spacing for tracking, even during catch-up.
                        now = time.monotonic()
                        pts = frame.time if frame.time is not None else now
                        if previous_pts is not None and not 0 < pts - previous_pts <= 2:
                            self.generation += 1
                        previous_pts = pts
                        if self.max_width and frame.width > self.max_width:
                            height = max(1, round(self.max_width * frame.height / frame.width))
                            frame = frame.reformat(width=self.max_width, height=height, format="bgr24")
                        self._push(frame.to_ndarray(format="bgr24"), now, pts)
                if not self.stop_event.is_set():
                    raise EOFError("Stream ended")
            except Exception as exc:
                with self.ready:
                    self.frames.clear()
                    # Never put a URL or embedded credentials in the dashboard/log.
                    self.error = f"camera disconnected ({type(exc).__name__})"
                self.stop_event.wait(2)
