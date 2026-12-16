"""Bounded ONNX concurrency with a single ordered consumer for tracking."""

from collections import deque
from concurrent.futures import ThreadPoolExecutor, wait
from contextlib import nullcontext
import time


def _detect(detector, image):
    started = time.monotonic()
    result = detector.detect(image)
    return result, (time.monotonic() - started) * 1000


class InferenceFallback:
    """Switch to independent single-threaded calls when CPU contention stalls a frame."""

    def __init__(self, detector, jobs):
        self.detector = detector
        self.jobs = jobs
        self.active = False
        self.slow = 0
        self.fast = 0
        self.retry_at = 0.0
        self.probe_after = 0.0
        self.cooldown = 0.0
        self.switches = 0

    def observe(self, now, received, duration_ms, fps):
        interval = 1 / fps
        # A TCP burst can fill the queue even when the detector has ample
        # capacity. Require sustained slow inference AND actual backlog.
        self.slow = self.slow + 1 if duration_ms > 1000 * interval else 0
        if self.slow >= 3 and now - received > 2 * interval:
            self.active = True
            # Two nearby stalls need not mean lasting contention. Back off
            # only after a failed retry, up to the old two-second limit.
            if self.switches and now - self.retry_at < 0.5:
                self.cooldown = min(2.0, max(0.1, 2 * self.cooldown))
            else:
                self.cooldown = 0.0
            self.probe_after = now + self.cooldown
            self.switches += 1
            self.retry_at = now + 60
            self.slow = 0
            self.fast = 0

    def observe_parallel(self, now, received, duration_ms, fps):
        # With four one-thread calls, finishing within two frame intervals
        # leaves ample capacity. Retry sooner once the queue has also cleared.
        if now >= self.probe_after and now - received < 3 / fps and duration_ms < 2000 / fps:
            self.fast += 1
            if self.fast >= 2:
                self.retry_at = now
        else:
            self.fast = 0


def ordered_inference(capture, detector, settings, stop, *, fallback=None):
    """Yield (packet, detections, detector_ms, error) in capture order.

    Only independent model calls overlap. Leave the backlog in the bounded
    capture ring where it can evict old frames. A completed result wakes the
    reader even if the camera has stopped sending packets.
    """
    jobs = settings.inference_jobs
    pending = deque()
    deadline = time.monotonic()
    catch_up = 0.5 if settings.fps >= 30 else 0

    def source_rate():
        return min(capture.source_fps or settings.fps, settings.fps)

    def wake_reader(_):
        with capture.ready:
            capture.ready.notify_all()

    # A single call already uses ONNX's intra-op threads. Keep its result on
    # this thread instead of handing every frame to an idle executor and back.
    workers = fallback.jobs if fallback else jobs
    executor = (
        ThreadPoolExecutor(max_workers=workers, thread_name_prefix="onnx")
        if workers > 1 else nullcontext()
    )
    with executor as pool:
        while not stop.is_set():
            oldest = pending[0][1] if pending else None
            # Periodically retry the low-latency path. Stop submitting and
            # drain in order before changing sessions, even across reconnects.
            retry = fallback and fallback.active and time.monotonic() >= fallback.retry_at
            if oldest and (retry or oldest.done() or len(pending) >= workers + 1):
                packet, future = pending.popleft()
                detections, duration = future.result()
                if fallback:
                    fallback.observe_parallel(
                        time.monotonic(), packet.received, duration, source_rate()
                    )
                if not stop.is_set():
                    yield packet, detections, duration, None
                continue
            if retry:
                fallback.active = False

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
            if jobs == 1 and not (fallback and fallback.active):
                detections, duration = _detect(detector, packet.image)
                if fallback:
                    fallback.observe(time.monotonic(), packet.received, duration, source_rate())
                if not stop.is_set():
                    yield packet, detections, duration, None
            else:
                model = fallback.detector if fallback else detector
                future = pool.submit(_detect, model, packet.image)
                future.add_done_callback(wake_reader)
                pending.append((packet, future))
