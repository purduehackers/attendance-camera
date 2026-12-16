import threading
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from attendance_camera.capture import LatestFrame
from attendance_camera.config import Settings, load_settings
from attendance_camera.inference import ordered_inference


def test_live_profile_and_legacy_defaults():
    settings = load_settings(Path(__file__).resolve().parents[1] / "config/head-live.example.toml")
    assert (settings.fps, settings.inference_jobs, settings.inference_threads) == (90, 1, 6)
    assert settings.head_vga_fast and not Settings().head_vga_fast
    assert Settings().inference_jobs == 1
    for invalid in ({"fps": 91}, {"inference_jobs": 0}, {"inference_jobs": 7}):
        with pytest.raises(ValueError):
            Settings(**invalid)


def test_single_job_runs_inline_and_preserves_sequence_and_generation():
    capture = LatestFrame("unused", capacity=4)
    stop = threading.Event()
    caller = threading.get_ident()

    def detect(image):
        assert threading.get_ident() == caller
        return image + 1

    for i in range(3):
        capture.generation = int(i > 1)
        capture._push(i, time.monotonic(), i / 90)
    stream = ordered_inference(capture, SimpleNamespace(detect=detect), Settings(fps=90), stop)
    try:
        for i in range(3):
            packet, result, elapsed, error = next(stream)
            assert (packet.sequence, packet.generation, result) == (i + 1, int(i > 1), i + 1)
            assert elapsed >= 0 and error is None
    finally:
        stop.set()
        stream.close()


def test_parallel_completion_cannot_reorder_images_or_cross_reconnects():
    settings = Settings(fps=90, inference_jobs=4, inference_threads=1)
    capture = LatestFrame("unused", capacity=8)
    stop = threading.Event()
    release = threading.Event()
    finished = []

    def detect(image):
        if image == 1:
            assert release.wait(2), "the first call ran alone"
        finished.append(image)
        if image == 4:
            release.set()
        return image * 10

    for i in range(1, 7):
        capture.generation = int(i >= 4)
        capture._push(i, time.monotonic(), (i - 1) % 3 / 90)
    results = ordered_inference(capture, SimpleNamespace(detect=detect), settings, stop)
    with_results = []
    try:
        for _ in range(6):
            frame, detections, duration, error = next(results)
            assert error is None and duration >= 0
            with_results.append((frame.sequence, frame.generation, detections))
    finally:
        stop.set()
        results.close()
    assert finished.index(4) < finished.index(1)
    assert with_results == [(i, int(i >= 4), 10 * i) for i in range(1, 7)]


def test_lone_result_wakes_reader_and_errors_reach_consumer():
    capture = LatestFrame("unused")
    entered = threading.Event()
    original = capture.read

    def read(*, until):
        if until:
            entered.set()
        return original(timeout=2, until=until)

    def detect(image):
        assert entered.wait(1)
        raise ValueError("bad tensor")

    capture.read = read
    capture._push(1, time.monotonic(), 0)
    results = ordered_inference(
        capture, SimpleNamespace(detect=detect), Settings(fps=90, inference_jobs=2), threading.Event()
    )
    before = time.monotonic()
    with pytest.raises(ValueError, match="bad tensor"):
        next(results)
    assert time.monotonic() - before < 1.5


def test_stale_capture_is_dropped_before_model_call():
    capture = LatestFrame("unused")
    capture._push(1, time.monotonic() - 4, 0)
    stream = ordered_inference(capture, None, Settings(), threading.Event())
    assert next(stream) == (None, None, 0, "camera frames are stale")
    stream.close()


def test_fallback_requires_slow_calls_and_backlog_at_the_source_rate():
    from attendance_camera.inference import InferenceFallback

    profile = Settings(detector="head", fps=90, inference_threads=6, inference_fallback_jobs=4)
    for invalid in (
        {"inference_jobs": 2}, {"inference_threads": 3}, {"inference_fallback_jobs": 1},
        {"fps": 12}, {"detector": "yolox_person"},
    ):
        with pytest.raises(ValueError):
            Settings(**(profile.model_dump() | invalid))

    fallback = InferenceFallback(None, 4)
    for _ in range(5):
        fallback.observe(1, 0.8, 8, 90)  # Fast inference during a TCP burst.
        fallback.observe(1, 0.8, 20, 30)  # A slower source still has time to spare.
    assert not fallback.active
    for _ in range(4):
        fallback.observe(1, 0.986, 14, 90)  # Over budget, no backlog.
    assert not fallback.active
    fallback.observe(1, 0.9, 7, 90)
    for _ in range(2):
        fallback.observe(1, 0.9, 20, 90)
    assert not fallback.active
    fallback.observe(1, 0.9, 20, 90)
    assert fallback.active and fallback.switches == 1
    assert fallback.retry_at == 61
    for i in range(1, 9):
        now = 1 + i / 90
        fallback.observe_parallel(now, now - 0.02, 18, 90)  # Too early.
    assert fallback.retry_at == 61
    for i in range(10, 17):
        now = 1 + i / 90
        fallback.observe_parallel(now, now - 0.02, 18, 90)
    fallback.observe_parallel(1.2, 1.1, 18, 90)  # Backlog resets the streak.
    for i in range(1, 9):
        assert fallback.retry_at == 61
        now = 1.2 + i / 90
        fallback.observe_parallel(now, now - 0.02, 18, 90)
    assert fallback.retry_at == now


def test_fallback_delays_repeated_retries_while_contention_persists():
    from attendance_camera.inference import InferenceFallback

    fallback = InferenceFallback(None, 4)
    for start, delay in [(10, 0.1), (11, 2), (14, 2), (21, 0.1)]:
        fallback.active = False
        for i in range(3):
            now = start + i * 0.03
            fallback.observe(now, now - 0.06, 30, 90)
        assert fallback.active
        assert fallback.probe_after == pytest.approx(now + delay)
        for i in range(10):
            t = now + delay + i / 90
            fallback.observe_parallel(t, t - 0.03, 28, 90)
        assert fallback.retry_at == now + 60


def test_fallback_drains_in_order_before_returning_to_inline(monkeypatch):
    from attendance_camera import inference

    profile = Settings(detector="head", fps=90, inference_threads=6, inference_fallback_jobs=2)
    capture = LatestFrame("unused", capacity=10)
    capture.source_fps = 90
    main = threading.get_ident()
    stop = threading.Event()
    released = threading.Event()
    for i in range(1, 11):
        capture.generation = int(i > 4)
        capture._push(i, time.monotonic() - 0.1, i / 90)

    def detect(model, image):
        if model == "inline":
            assert threading.get_ident() == main
            return model, 25 if image <= 3 else 5
        assert threading.get_ident() != main
        if image == 4:
            assert released.wait(2)
        elif image == 5:
            released.set()
        return model, 32

    monkeypatch.setattr(inference, "_detect", detect)
    fallback = inference.InferenceFallback("parallel", 2)
    stream = ordered_inference(capture, "inline", profile, stop, fallback=fallback)
    results = []
    try:
        for _ in range(10):
            packet, model, _, error = next(stream)
            assert error is None
            results.append((packet.sequence, packet.generation, model))
            if packet.sequence == 4:
                fallback.retry_at = time.monotonic() - 1
    finally:
        stop.set()
        stream.close()
    assert fallback.switches == 1 and not fallback.active
    assert [(i, gen) for i, gen, _ in results] == [(i, int(i > 4)) for i in range(1, 11)]
    modes = [model for _, _, model in results]
    assert modes[:5] == ["inline"] * 3 + ["parallel"] * 2
    assert modes[6:] == ["inline"] * 4
