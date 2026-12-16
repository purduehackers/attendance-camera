import os
from types import SimpleNamespace

import pytest

from attendance_camera import vision
from attendance_camera.config import Settings


def test_pin_helper_threads_and_restore_caller_even_on_error(monkeypatch):
    calls = []
    allowed = {0, 2, 4}
    monkeypatch.setattr(os, "sched_getaffinity", lambda _: allowed, raising=False)
    monkeypatch.setattr(os, "sched_setaffinity", lambda tid, cs: calls.append((tid, set(cs))),
                        raising=False)
    spec = SimpleNamespace(name="img", shape=["n", 3, "h", "w"])
    options = []

    def session(model, opts, providers):
        options.append(opts)
        return SimpleNamespace(get_inputs=lambda: [spec])

    monkeypatch.setattr(vision.ort, "InferenceSession", session)
    settings = Settings(detector="head", inference_threads=3, inference_pin_threads=True)
    detector = vision.HeadDetector(settings)
    assert options[0].get_session_config_entry("session.intra_op_thread_affinities") == "3;5"

    def fail(_):
        assert calls == [(0, {0})]
        raise RuntimeError("detector failed")

    monkeypatch.setattr(detector, "_detect", fail)
    with pytest.raises(RuntimeError, match="detector failed"):
        detector.detect(None)
    assert calls == [(0, {0}), (0, allowed)]
    # A fallback worker has one thread. Never narrow that thread's mask.
    for change in ({"inference_threads": 1}, {"inference_threads": 4}, {"inference_jobs": 2},
                   {"inference_pin_threads": False}):
        model = vision.HeadDetector(settings.model_copy(update=change))
        assert not model.cpus
