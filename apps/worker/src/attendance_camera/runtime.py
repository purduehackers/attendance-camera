import json
import threading
import time

import cv2
import numpy as np

from .config import Calibration, Settings
from .counting import CrossingCounter
from .inference import InferenceFallback, ordered_inference
from .store import Store
from .overlays import annotate


class Runtime:
    def __init__(self, settings: Settings, store: Store):
        self.settings, self.store = settings, store
        self.lock = threading.RLock()
        self.frame_ready = threading.Condition(self.lock)
        self.encode_lock = threading.Lock()
        self.stream_epoch = 0
        self.capture = None
        self.fallback = None
        # Body centers and head centers need independently checked boundaries.
        # Preserve the legacy person's calibration for rollback, but never treat
        # it as validation of a newly enabled head backend.
        self.calibration_key = ("calibration" if settings.detector == "yolox_person"
                                else f"calibration_{settings.detector}")
        saved = store.get_setting(self.calibration_key)
        self.calibration = Calibration.model_validate(saved) if saved else settings.calibration
        self.calibrated = bool(saved) or settings.demo
        self.counter = CrossingCounter(self.calibration)
        self.stop_event = threading.Event()
        self.thread = None
        self.state = "demo" if settings.demo else "starting"
        self.detail = ""
        self.last_frame = None
        self.preview = None
        self.frame_data = None
        self.live_packet = None
        self.last_crossing = None
        self.processed = 0
        self.skipped = 0
        self.inference_ms = None
        self.detection_count = 0
        self.store.mark_gap()

    def start(self):
        self.thread = threading.Thread(target=self._run, name="attendance-worker", daemon=True)
        self.thread.start()

    def stop(self):
        self.stop_event.set()
        if self.thread:
            self.thread.join(timeout=20)

    def gap(self, detail):
        with self.lock:
            if self.state != "disconnected":
                self.store.mark_gap()
            self.counter.reset()
            self.preview = None
            self.frame_data = self.live_packet = self.last_crossing = None
            self.stream_epoch += 1
            self.detection_count = 0
            self.state, self.detail = "disconnected", detail
            self.frame_ready.notify_all()

    def update_calibration(self, value: Calibration):
        with self.lock:
            self.store.set_setting(self.calibration_key, value.model_dump())
            self.calibration, self.calibrated = value, True
            self.counter = CrossingCounter(value)
            self.last_crossing = None
            self.store.mark_gap()

    def status(self):
        with self.lock:
            age = time.monotonic() - self.last_frame if self.last_frame is not None else None
            fresh = self.state in ("running", "demo") and age is not None and age < 3
            parallel = self.fallback and self.fallback.active
            return {
                "mode": "demo" if self.settings.demo else "camera",
                "state": self.state,
                "detail": self.detail,
                "fresh": fresh,
                "frame_age_seconds": age,
                "processed_frames": self.processed,
                "captured_frames": self.capture.sequence if self.capture else self.processed,
                "skipped_frames": self.skipped,
                "inference_ms": self.inference_ms,
                "detector": self.settings.detector,
                "fps_limit": self.settings.fps,
                "inference_jobs": self.fallback.jobs if parallel else self.settings.inference_jobs,
                "inference_threads": 1 if parallel else self.settings.inference_threads,
                "inference_fallback_switches": self.fallback.switches if self.fallback else 0,
                "source_fps": self.capture.source_fps if fresh and self.capture else None,
                "detections": self.detection_count,
                "calibrated": self.calibrated,
                "calibration": self.calibration.model_dump(),
                "session": self.store.active(),
            }

    def process(self, centers, frame, captured_at, inference_ms=0, boxes=(), media_time=None,
                first_centers=()):
        with self.lock:
            if (
                self.last_frame is not None
                and captured_at - self.last_frame > self.calibration.max_gap_seconds
            ):
                self.counter.reset()
                self.store.mark_gap()
                first_centers = ()
            timestamp = captured_at if media_time is None else media_time
            # Only seed new IDs. The preview must show current centers only.
            if first_centers:
                self.counter.update(first_centers, timestamp)
            counts = self.counter.update(centers, timestamp)
            if self.calibrated:
                self.store.record(*counts)
                if any(counts):
                    self.last_crossing = (captured_at, counts)
            self.last_frame = captured_at
            self.processed += 1
            self.inference_ms = round(inference_ms, 1)
            self.detection_count = len(boxes)
            self.state, self.detail = ("demo" if self.settings.demo else "running"), ""
            self.preview = self.live_packet = None
            self.frame_data = (frame, centers, boxes, self.calibration, self.calibrated)
            self.frame_ready.notify_all()

    def image(self, live=False, after=None, wait=False):
        """Encode once per frame on demand. Every box travels with its own image."""
        if wait:
            with self.frame_ready:
                self.frame_ready.wait_for(
                    lambda: self.processed != after or self.frame_data is None, timeout=0.25
                )
        # Serialize encoders, never inference. Hold references to a single
        # immutable result while processing continues on newer frames.
        with self.encode_lock:
            with self.lock:
                if self.frame_data is None or time.monotonic() - self.last_frame >= 2:
                    return None
                if self.processed == after:
                    return b""
                cached = self.live_packet if live else self.preview
                if cached is not None:
                    return cached
                data, epoch, captured = self.frame_data, self.stream_epoch, self.last_frame
                frame, centers, boxes, calibration, calibrated = data
                if live:
                    crossing = None
                    if self.last_crossing and captured - self.last_crossing[0] < 2:
                        crossing = self.last_crossing[1]
                    meta = {
                        "sequence": self.processed,
                        "captured": round((time.time() - (time.monotonic() - captured)) * 1000),
                        "calibration": calibration.model_dump(), "calibrated": calibrated,
                        "boxes": boxes, "crossing": crossing, "inference_ms": self.inference_ms,
                    }
            if not live:
                frame = annotate(frame, calibration, boxes, centers, calibrated, width=800)
            ok, encoded = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 62 if live else 72])
            if not ok:
                return None
            packet = encoded.tobytes()
            if live:
                header = json.dumps(meta, separators=(",", ":"), allow_nan=False).encode()
                packet = header + b"\n" + packet
            with self.lock:
                if epoch != self.stream_epoch or time.monotonic() - captured >= 2:
                    return None
                if self.frame_data is data:
                    if live:
                        self.live_packet = packet
                    else:
                        self.preview = packet
                return packet

    def _run(self):
        if self.settings.demo:
            self._demo()
            return
        if not self.settings.camera_url:
            self.state, self.detail = "unconfigured", "Set ATTENDANCE_CAMERA_URL to connect the Pi."
            return
        if not self.settings.model_path.is_file():
            self.state, self.detail = "model_missing", "Run attendance-server fetch-model first."
            return
        if (self.settings.detector == "head_ensemble"
                and not self.settings.head_secondary_model_path.is_file()):
            self.state, self.detail = "model_missing", "Install both head detection ONNX models."
            return
        capture = None
        try:
            from .capture import LatestFrame
            from .vision import make_detector, make_tracker, track_centers

            fallback_jobs = self.settings.inference_fallback_jobs
            if self.settings.inference_jobs > 1 or self.settings.head_vga_fast or fallback_jobs:
                # Keep preprocessing from multiplying the ONNX concurrency.
                cv2.setNumThreads(1)
            detector = make_detector(self.settings)
            if fallback_jobs:
                single = self.settings.model_copy(
                    update={"inference_threads": 1, "inference_fallback_jobs": 0}
                )
                self.fallback = InferenceFallback(make_detector(single), fallback_jobs)
            # Buffer half a second at full rate to absorb TCP bursts. Slow
            # profiles still sample just the newest frame on each tick.
            full_rate = self.settings.fps >= 30
            capacity = int(self.settings.fps / 2) + 1 if full_rate else 1
            capture = LatestFrame(self.settings.camera_url, capacity=capacity,
                                  max_width=1280 if self.settings.detector == "head" else None)
            self.capture = capture
            capture.start()
            previous_sequence, previous_generation = 0, -1
            previous_time = None
            for packet, detections, detector_ms, error in ordered_inference(
                capture, detector, self.settings, self.stop_event, fallback=self.fallback
            ):
                started = time.monotonic()
                if packet is None:
                    if error is None and self.last_frame is not None and started - self.last_frame < 3:
                        continue
                    self.gap(error or "camera frames are stale")
                    previous_generation = -1
                    continue
                sequence, generation, captured_at, media_time, frame = packet
                self.skipped += sequence - previous_sequence - 1
                previous_sequence = sequence
                if started - captured_at > 3:
                    self.skipped += 1
                    self.gap("inference is too slow, newest frame is stale")
                    previous_generation = -1
                    continue
                if generation != previous_generation:
                    rate = min(capture.source_fps or 30, self.settings.fps)
                    tracker = make_tracker(rate, self.settings.confidence,
                                           fast_crossings=self.settings.detector == "head")
                    previous_time = None
                    with self.lock:
                        self.counter.reset()
                        if self.processed:
                            self.store.mark_gap()
                previous_generation = generation
                height, width = frame.shape[:2]
                centers, first = track_centers(
                    tracker, detections, media_time, width, height,
                    recover_first=(self.settings.detector == "head" and previous_time is not None
                                   and media_time - previous_time <= self.calibration.max_gap_seconds),
                )
                previous_time = media_time
                label = "person" if self.settings.detector == "yolox_person" else "head"
                boxes = [
                    (float(b[0] / width), float(b[1] / height), float(b[2] / width),
                     float(b[3] / height), float(score), label)
                    for b, score in zip(detections.xyxy, detections.confidence)
                    if score >= self.settings.confidence
                ]
                tracking_ms = (time.monotonic() - started) * 1000
                self.process(centers, frame, captured_at,
                             detector_ms + tracking_ms, boxes, media_time, first)
        except Exception as exc:
            self.gap(f"processing stopped ({type(exc).__name__}); check model and configuration")
            self.state = "error"
        finally:
            if capture:
                capture.stop()

    def _demo(self):
        # Synthetic rectangles only: no camera, model, real images or network access.
        index = 0
        while not self.stop_event.is_set():
            frame = np.full((450, 800, 3), 30, dtype=np.uint8)
            step = index % 120
            y = 0.15 + 0.7 * min(step, 120 - step) / 60
            centers = [(index // 120 + 1, 0.5, y)]
            cv2.rectangle(
                frame, (375, int(y * 450) - 20), (425, int(y * 450) + 20), (80, 140, 190), -1
            )
            cv2.putText(
                frame, "SYNTHETIC DEMO", (25, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (220, 220, 220), 1
            )
            self.process(centers, frame, time.monotonic())
            index += 1
            self.stop_event.wait(1 / self.settings.fps)
