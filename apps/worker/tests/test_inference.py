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
