"""Replay camera stills as paced in-memory H.264 through the actual worker.

Run in an isolated process. No camera connection, recording, production database,
HTTP listener or real attendance session. This tests throughput, not accuracy.
"""

import argparse
from contextlib import ExitStack
import csv
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import tempfile
import threading
import time
from types import SimpleNamespace
from unittest.mock import patch

import av
import cv2
import numpy as np

from attendance_camera import inference
from attendance_camera.config import load_settings
from attendance_camera.runtime import Runtime
from attendance_camera.store import Store


def crop_bounds(image, width, height):
    h, w = image.shape[:2]
    rw, rh = min(w, round(h * width / height)), min(h, round(w * height / width))
    return (w - rw) // 2, (h - rh) // 2, rw, rh


def fit_frame(image, width, height):
    """Crop to the requested aspect ratio, then scale without stretching heads."""
    x, y, rw, rh = crop_bounds(image, width, height)
    return cv2.resize(image[y : y + rh, x : x + rw], (width, height), interpolation=cv2.INTER_AREA)


def motion_transform(index, count, width, fps):
    """Source image and horizontal shift shared by the encoder and label scorer."""
    return index * count // (2 * fps), int(width * 0.04 * np.sin(np.pi * index / fps))


def make_packets(paths, width, fps, height=None, motion=False):
    """Encode two short GOPs once, reusing them to isolate decoder and worker CPU."""
    height = height or width * 9 // 16
    images = [fit_frame(cv2.imread(str(p)), width, height) for p in paths]
    encoder = av.CodecContext.create("libx264", "w")
    encoder.width, encoder.height = width, height
    encoder.pix_fmt = "yuv420p"
    encoder.bit_rate = 8_000_000
    encoder.thread_count = 2
    encoder.time_base = Fraction(1, fps)
    encoder.framerate = Fraction(fps, 1)
    encoder.options = {
        "preset": "ultrafast",
        "tune": "zerolatency",
        "profile": "baseline",
        "x264-params": f"keyint={fps}:scenecut=0:repeat-headers=1",
    }
    packets = []
    random = np.random.default_rng(123)
    for i in range(2 * fps):
        source, pan = motion_transform(i, len(images), width, fps)
        image = images[source]
        if motion:
            # Keep the decoder busy between scene changes. This is a load test,
            # never a simulation of real people crossing the threshold.
            noisy = np.roll(image, pan, axis=1).astype(np.int16)
            noisy += random.integers(-6, 7, size=(height, width, 1), dtype=np.int16)
            image = noisy.clip(0, 255).astype(np.uint8)
        frame = av.VideoFrame.from_ndarray(image, format="bgr24")
        frame.pts = i
        packets.extend(bytes(p) for p in encoder.encode(frame))
    packets.extend(bytes(p) for p in encoder.encode(None))
    assert len(packets) == fps * 2
    return packets


class PacedSource:
    def __init__(self, packets, fps, total, burst):
        self.packets, self.fps, self.total, self.burst = packets, fps, total, burst
        self.stop = threading.Event()
        self.streams = SimpleNamespace(video=[SimpleNamespace(average_rate=fps)])
        self.start = None

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def decode(self, video=0):
        decoder = av.CodecContext.create("h264", "r")
        decoder.thread_type = "SLICE"
        decoder.thread_count = 2
        self.cpu = time.process_time()
        self.epoch = time.time()
        self.start = time.monotonic()
        for index in range(self.total):
            if self.stop.is_set():
                return
            due = self.start + index / self.fps
            if self.burst and index == self.total // 2:
                due += self.burst
            self.stop.wait(max(0, due - time.monotonic()))
            packet = av.Packet(self.packets[index % len(self.packets)])
            packet.pts = packet.dts = index
            packet.time_base = Fraction(1, self.fps)
            yield from decoder.decode(packet)
        yield from decoder.decode(None)
        self.stop.wait(10)


class TimingTrace:
    """Record timings in memory, without retaining frames or writing during the run."""

    def __init__(self, runtime, source):
        self.runtime = runtime
        self.source = source
        self.detect = inference._detect
        self.pending = {}
        self.rows = []

    def timed_detect(self, detector, image):
        start = time.monotonic()
        cpu = time.thread_time()
        result = self.detect(detector, image)
        end = time.monotonic()
        fallback = self.runtime.fallback
        # The call triggering a switch still ran inline. Identify the actual
        # detector here, before the consumer updates the schedule.
        mode = "fallback" if fallback and detector is fallback.detector else "primary"
        self.pending[id(image)] = start, end, time.thread_time() - cpu, mode
        return result

    def record(self, image, received, pts, lag):
        start, end, cpu, mode = self.pending.pop(id(image))
        due = self.source.start + pts
        self.rows.append((
            round(pts * self.source.fps), round(self.source.epoch + pts, 6), mode,
            round(1000 * (received - due), 3), round(1000 * (start - received), 3),
            round(1000 * (end - start), 3), round(lag - 1000 * (end - due), 3),
            round(1000 * cpu, 3), round(lag, 3), int(lag >= 10),
        ))

    def write(self, file):
        output = csv.writer(file)
        output.writerow((
            "input_index", "due_unix_s", "mode", "delivery_decode_ms", "convert_queue_ms",
            "detector_ms", "ordered_result_tracking_count_ms", "caller_cpu_ms",
            "lag_ms", "missed_10ms",
        ))
        output.writerows(self.rows)


def run(args, threads, packets):
    settings = load_settings(args.config)
    settings.fps = args.ceiling or settings.fps
    settings.inference_threads = threads
    settings.inference_jobs = args.jobs or settings.inference_jobs
    if args.jobs is not None or args.threads is not None:
        # A fixed concurrency sweep must not silently change modes mid-run.
        settings.inference_fallback_jobs = 0
    settings.camera_url = "rtsp://127.0.0.1:1/benchmark"
    total = args.seconds * args.fps
    source = PacedSource(packets, args.fps, total, args.burst_ms / 1000)
    times, lag, completed, pts = [], [], [], []
    parallel_frames = 0
    results = hashlib.sha256()
    with tempfile.TemporaryDirectory() as tmp, ExitStack() as stack:
        stack.enter_context(patch("attendance_camera.capture.av.open", return_value=source))
        store = Store(Path(tmp) / "benchmark.sqlite3")
        runtime = Runtime(settings, store)
        runtime.update_calibration(settings.calibration)
        store.start(1)
        original = runtime.process
        trace = None
        if args.trace:
            trace = TimingTrace(runtime, source)
            trace_file = stack.enter_context(args.trace.open("x", newline=""))
            stack.enter_context(patch.object(inference, "_detect", trace.timed_detect))

        def process(*values):
            nonlocal parallel_frames
            original(*values)
            completed.append(time.monotonic() - source.start)
            pts.append(values[5])
            lag.append(1000 * (time.monotonic() - source.start - values[5]))
            if trace:
                trace.record(values[1], values[2], values[5], lag[-1])
            if runtime.fallback and runtime.fallback.active:
                parallel_frames += 1
            # Exclude wall time and JPEG metadata. Compare identical replays
            # on this host, including the centers supplied to the counter.
            results.update(json.dumps([values[0], *values[4:]], allow_nan=False).encode())
            # The main thread uses this length to decide when it can read
            # the trace and digest, including runs without a preview.
            times.append(runtime.inference_ms)

        runtime.process = process
        wall = time.monotonic()
        seen, last = 0, 0
        runtime.start()
        try:
            while time.monotonic() - wall < args.seconds + 12:
                if runtime.state in ("model_missing", "error", "disconnected"):
                    raise RuntimeError(runtime.detail)
                if source.start and time.monotonic() - source.start > args.seconds + 3:
                    raise TimeoutError("worker did not drain")
                if not runtime.processed:
                    time.sleep(0.005)
                    continue
                if not args.no_viewer:
                    frame = runtime.image(live=True, wait=True, after=last)
                    if frame:
                        last = json.loads(frame.split(b"\n", 1)[0])["sequence"]
                        seen += 1
                else:
                    time.sleep(0.002)
                if len(times) + runtime.skipped >= total and (args.no_viewer or last == len(times)):
                    break
            else:
                raise TimeoutError(f"worker stalled: {runtime.state} {runtime.processed}")
            elapsed = time.monotonic() - source.start
            assert runtime.capture.sequence == total == len(times) + runtime.skipped
            assert all(b > a for a, b in zip(pts, pts[1:])), "out-of-order tracking"
            under_10 = sum(ms < 10 for ms in lag)
            cpu_cores = (time.process_time() - source.cpu) / elapsed
            if trace:
                trace.write(trace_file)
            print(
                json.dumps(
                    {
                        "width": args.width,
                        "height": args.height,
                        "fps": args.fps,
                        "threads": threads,
                        "jobs": settings.inference_jobs,
                        "fallback_jobs": settings.inference_fallback_jobs,
                        "fallback_switches": runtime.fallback.switches if runtime.fallback else 0,
                        "fallback_active_frames": parallel_frames,
                        "packets_sha256": hashlib.sha256(b"".join(packets)).hexdigest(),
                        "results_sha256": results.hexdigest(),
                        "head_vga_fast": settings.head_vga_fast,
                        "ceiling": settings.fps,
                        "burst_ms": args.burst_ms,
                        "motion": args.motion,
                        "mbps": round(sum(map(len, packets)) * 8 / 2e6, 2),
                        "processed_fps": round(len(times) / elapsed, 2),
                        "last_second_lag_ms": round(float(np.median(lag[-args.fps :])), 1),
                        "completed_at_end": sum(t <= args.seconds for t in completed),
                        "drain_ms": round(max(0, completed[-1] - args.seconds) * 1000, 1),
                        "input": runtime.capture.sequence,
                        "processed": len(times),
                        "skipped": runtime.skipped,
                        "jpeg": seen,
                        "seconds": round(elapsed, 2),
                        "worker_step_ms_p50_p95": np.round(
                            np.percentile(times, [50, 95]), 3
                        ).tolist(),
                        "lag_ms_p50_p95_max": np.round(
                            np.percentile(lag, [50, 95, 100]), 3
                        ).tolist(),
                        "lag_ms_p99": round(float(np.percentile(lag, 99)), 3),
                        # Use the full input count so dropping frames cannot help the score.
                        "input_under_10ms": under_10,
                        "input_under_10ms_pct": round(100 * under_10 / total, 2),
                        "input_within_frame_interval_pct": round(
                            100 * sum(ms <= 1000 / args.fps for ms in lag) / total, 2
                        ),
                        "cpu_cores": round(cpu_cores, 2),
                    }
                ),
                flush=True,
            )
        finally:
            runtime.stop_event.set()
            source.stop.set()
            runtime.stop()
            store.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frames", type=Path)
    profile = Path(__file__).resolve().parents[1] / "config/head-live.example.toml"
    parser.add_argument("--config", type=Path, default=profile)
    parser.add_argument("--width", type=int, choices=[640, 1280, 1920], default=1280)
    parser.add_argument(
        "--height", type=int, help="Defaults to 16:9. Use 480 with --width 640 for VGA."
    )
    parser.add_argument("--fps", type=int, choices=range(30, 91), default=45)
    parser.add_argument(
        "--ceiling", type=int, choices=range(30, 91), help="Worker sampling ceiling"
    )
    parser.add_argument("--seconds", type=int, default=10)
    parser.add_argument("--threads", nargs="+", type=int, choices=range(1, 9), default=None)
    parser.add_argument(
        "--jobs",
        type=int,
        choices=range(1, 7),
        help="Concurrent ONNX calls, default from the worker configuration",
    )
    parser.add_argument("--burst-ms", type=int, default=0)
    parser.add_argument(
        "--motion", action="store_true", help="Add panning and noise before H.264 encoding"
    )
    parser.add_argument("--no-viewer", action="store_true")
    parser.add_argument("--trace", type=Path, help="Write per-frame timings to a new CSV file")
    args = parser.parse_args()
    if args.trace and args.threads and len(args.threads) > 1:
        parser.error("--trace needs a single thread configuration per output file")
    files = sorted(args.frames.glob("frame-*.png"))
    if not files or args.seconds < 2 or args.burst_ms < 0:
        parser.error("Expected frame-*.png, at least two seconds and a nonnegative burst.")
    cv2.setNumThreads(1)
    if args.height is None:
        args.height = args.width * 9 // 16
    if (args.width, args.height) not in {(640, 360), (640, 480), (1280, 720), (1920, 1080)}:
        parser.error("Choose 640x360, 640x480, 1280x720 or 1920x1080")
    packets = make_packets(files, args.width, args.fps, args.height, args.motion)
    for threads in args.threads or [load_settings(args.config).inference_threads]:
        run(args, threads, packets)
