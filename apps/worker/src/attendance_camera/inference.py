"""Bounded ONNX concurrency with a single ordered consumer for tracking."""

from collections import deque
from concurrent.futures import ThreadPoolExecutor, wait
from contextlib import nullcontext
import time


def _detect(detector, image):
    started = time.monotonic()
    result = detector.detect(image)
    return result, (time.monotonic() - started) * 1000


def ordered_inference(capture, detector, settings, stop):
    """Yield (packet, detections, detector_ms, error) in capture order.

    Only independent model calls overlap. Leave the backlog in the bounded
    capture ring where it can evict old frames. A completed result wakes the
    reader even if the camera has stopped sending packets.
    """
    jobs = settings.inference_jobs
    pending = deque()
    deadline = time.monotonic()
    catch_up = 0.5 if settings.fps >= 30 else 0

    def wake_reader(_):
        with capture.ready:
            capture.ready.notify_all()

    # A single call already uses ONNX's intra-op threads. Keep its result on
    # this thread instead of handing every frame to an idle executor and back.
    executor = (
        ThreadPoolExecutor(max_workers=jobs, thread_name_prefix="onnx")
        if jobs > 1 else nullcontext()
    )
    with executor as pool:
        while not stop.is_set():
            oldest = pending[0][1] if pending else None
            if oldest and (oldest.done() or len(pending) >= jobs + 1):
                packet, future = pending.popleft()
                detections, duration = future.result()
                if not stop.is_set():
                    yield packet, detections, duration, None
                continue

            delay = deadline - time.monotonic()
            if delay > 0:
                if oldest:
                    wait([oldest], timeout=delay)
                else:
                    stop.wait(delay)
                continue

            packet, error = capture.read(until=oldest)
            if packet is None:
                if not pending:
                    yield None, None, 0, error
                continue

            now = time.monotonic()
            if now - packet.received > 3:
                # Discard older results too. Never replay them across a gap.
                while pending:
                    pending.popleft()[1].cancel()
                yield None, None, 0, "camera frames are stale"
                continue
            deadline = max(deadline, now - catch_up) + 1 / settings.fps
            if pool is None:
                detections, duration = _detect(detector, packet.image)
                if not stop.is_set():
                    yield packet, detections, duration, None
            else:
                future = pool.submit(_detect, detector, packet.image)
                future.add_done_callback(wake_reader)
                pending.append((packet, future))
