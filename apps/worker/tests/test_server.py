import time

from fastapi.testclient import TestClient
import numpy as np
import pytest

from attendance_camera.app import create_app
from attendance_camera.config import Settings


def configured(tmp_path, **extra):
    return Settings(database=tmp_path / "counts.sqlite3", allowed_hosts=["testserver"], **extra)


def fresh(app):
    app.state.runtime.process([], np.zeros((100, 100, 3), dtype=np.uint8), time.monotonic())


def test_session_lifecycle_and_csv(tmp_path):
    app = create_app(configured(tmp_path), start_worker=False)
    with TestClient(app) as client:
        assert client.get("/readyz").status_code == 503
        assert client.post("/api/sessions", json={"occupancy": 0}).status_code == 409
        fresh(app)
        assert client.put("/api/calibration", json={}).status_code == 200
        assert client.get("/readyz").status_code == 200
        result = client.post("/api/sessions", json={"occupancy": 4})
        assert result.status_code == 201
        assert client.post("/api/sessions", json={"occupancy": 0}).status_code == 409
        app.state.store.record(2, 1)
        assert client.get("/api/status").json()["session"]["occupancy"] == 5
        assert client.post("/api/session/reconcile", json={"occupancy": 3}).json()["occupancy"] == 3
        export = client.get(f"/api/sessions/{result.json()['id']}/counts.csv")
        assert export.status_code == 200 and "incoming,outgoing,correction,occupancy" in export.text
        assert client.get("/api/preview.jpg").headers["cache-control"] == "no-store"
        app.state.runtime.gap("test disconnect")
        assert client.get("/api/preview.jpg").status_code == 503
        assert client.get("/readyz").status_code == 503
        assert client.get("/api/status").json()["session"]["needs_reconciliation"]
        client.post("/api/session/end")
        assert client.get("/api/status").json()["session"] is None


def test_auth_csrf_and_host_validation(tmp_path):
    token = "test-token-with-at-least-24-characters"
    app = create_app(configured(tmp_path, token=token), start_worker=False)
    with TestClient(app) as client:
        assert client.get("/healthz").status_code == 200
        for path in ("/", "/api/status", "/api/preview.jpg", "/openapi.json"):
            assert client.get(path).status_code == 401
        assert client.get("/api/status", auth=("organizer", "incorrect")).status_code == 401
        assert (
            client.get(
                "/api/status", headers={"Authorization": "Basic w7ZyZ2FuaXplcjp0ZXN0"}
            ).status_code
            == 401
        )
        assert client.get("/api/status", auth=("organizer", token)).status_code == 200
        assert (
            client.put(
                "/api/calibration",
                json={},
                auth=("organizer", token),
                headers={"Origin": "https://evil.example"},
            ).status_code
            == 403
        )
        assert (
            client.get(
                "/api/status", auth=("organizer", token), headers={"Host": "evil.example"}
            ).status_code
            == 400
        )


def test_remote_binding_requires_password():
    with pytest.raises(ValueError):
        Settings(host="0.0.0.0")


def test_head_backend_requires_secondary_model():
    with pytest.raises(ValueError, match="head_secondary_model_path"):
        Settings(detector="head_ensemble")


def test_switching_to_heads_does_not_reuse_person_calibration(tmp_path):
    person_settings = configured(tmp_path)
    first = create_app(person_settings, start_worker=False)
    with TestClient(first) as client:
        fresh(first)
        client.put("/api/calibration", json={"position": 0.6})
        client.post("/api/sessions", json={"occupancy": 3})
    head_settings = configured(tmp_path, detector="head_ensemble",
                               head_secondary_model_path=tmp_path / "head.onnx")
    second = create_app(head_settings, start_worker=False)
    with TestClient(second) as client:
        fresh(second)
        assert not client.get("/api/status").json()["calibrated"]
        assert client.get("/readyz").status_code == 503
        for step, y in enumerate([0.2, 0.2, 0.8, 0.8]):
            second.state.runtime.process([(1, 0.5, y)], np.zeros((100, 100, 3), np.uint8),
                                         time.monotonic() + step * 0.1)
        assert second.state.store.active()["incoming"] == 0
        client.put("/api/calibration", json={"position": 0.4})
        assert client.get("/api/status").json()["calibrated"]
    rollback = create_app(person_settings, start_worker=False)
    with TestClient(rollback) as client:
        assert client.get("/api/status").json()["calibration"]["position"] == 0.6


def test_preview_contains_detection_boxes_and_backend_status(tmp_path):
    import cv2
    app = create_app(configured(tmp_path), start_worker=False)
    with TestClient(app) as client:
        app.state.runtime.process([], np.zeros((100, 100, 3), dtype=np.uint8),
                                  time.monotonic(), boxes=[(0.2, 0.2, 0.4, 0.4, 0.9, "head")])
        image = cv2.imdecode(np.frombuffer(client.get("/api/preview.jpg").content, np.uint8), 1)
        assert image[240, 160, 1] > 150  # Left edge of green bounding box.
        status = client.get("/api/status").json()
        assert status["detections"] == 1
        assert status["detector"] == "yolox_person"


def test_http_camera_is_restricted_to_local_transport():
    assert Settings(camera_url="http://127.0.0.1:18555/cam.ts").camera_url
    assert Settings(camera_url="rtsp://camera.local:8554/cam").camera_url
    for url in (
        "http://example.com/cam.ts", "http://127.0.0.1/other",
        "http://127.0.0.1/cam.ts?url=remote", "file:///tmp/video.ts",
    ):
        with pytest.raises(ValueError):
            Settings(camera_url=url)


def test_restart_marks_existing_session_uncertain(tmp_path):
    settings = configured(tmp_path)
    first = create_app(settings, start_worker=False)
    with TestClient(first):
        first.state.store.start(7)
    second = create_app(settings, start_worker=False)
    with TestClient(second) as client:
        session = client.get("/api/status").json()["session"]
        assert session["occupancy"] == 7 and session["needs_reconciliation"]


def test_stream_pairs_image_with_detection_and_expires_on_gap(tmp_path):
    import json
    import cv2

    token = "test-only-private-worker-credential"
    app = create_app(configured(tmp_path, token=token), start_worker=False)
    with TestClient(app) as client:
        assert client.get("/internal/frame").status_code == 401
        client.auth = ("organizer", token)
        assert client.get("/internal/frame").status_code == 503
        runtime = app.state.runtime
        runtime.process([], np.full((90, 160, 3), 80, np.uint8), time.monotonic(),
                        boxes=[(0.2, 0.3, 0.7, 0.8, 0.85, "head")])
        packet = client.get("/internal/frame")
        header, image = packet.content.split(b"\n", 1)
        assert json.loads(header)["boxes"] == [[0.2, 0.3, 0.7, 0.8, 0.85, "head"]]
        assert cv2.imdecode(np.frombuffer(image, np.uint8), 1).mean() == 80
        assert client.get("/internal/frame?after=1").status_code == 204
        fresh(app)
        header = client.get("/internal/frame?after=1").content.split(b"\n", 1)[0]
        assert json.loads(header)["boxes"] == []
        runtime.gap("lost")
        assert client.get("/internal/frame").status_code == 503


def test_live_long_poll_wakes_for_the_next_frame(tmp_path):
    import json
    from threading import Timer

    app = create_app(configured(tmp_path), start_worker=False)
    with TestClient(app) as client:
        fresh(app)
        timer = Timer(0.05, fresh, args=(app,))
        timer.start()
        response = client.get("/internal/frame?after=1&wait=1")
        timer.join()
        assert response.status_code == 200
        assert json.loads(response.content.split(b"\n", 1)[0])["sequence"] == 2
        assert client.get("/internal/frame?after=2&wait=1").status_code == 204


def test_preview_encoding_does_not_block_detection_or_mix_frames(tmp_path, monkeypatch):
    import json
    import threading

    import cv2

    app = create_app(configured(tmp_path, fps=60), start_worker=False)
    with TestClient(app):
        runtime = app.state.runtime
        entered, release = threading.Event(), threading.Event()
        original = cv2.imencode

        def encode(*args):
            entered.set()
            assert release.wait(3)
            return original(*args)

        monkeypatch.setattr(cv2, "imencode", encode)
        fresh(app)
        output = []
        viewer = threading.Thread(target=lambda: output.append(runtime.image(live=True)))
        viewer.start()
        try:
            assert entered.wait(2)
            # Publish the next frame while the first JPEG is still encoding.
            assert runtime.lock.acquire(timeout=1)
            runtime.lock.release()
            runtime.process([], np.full((100, 100, 3), 80, np.uint8), time.monotonic())
        finally:
            release.set()
            viewer.join(3)
        for sequence, expected, packet in [(1, 0, output[0]), (2, 80, runtime.image(live=True))]:
            header, jpeg = packet.split(b"\n", 1)
            assert json.loads(header)["sequence"] == sequence
            assert cv2.imdecode(np.frombuffer(jpeg, np.uint8), 1).mean() == pytest.approx(expected, abs=2)


def test_disconnect_during_encoding_discards_packet(tmp_path, monkeypatch):
    import cv2

    app = create_app(configured(tmp_path), start_worker=False)
    with TestClient(app):
        runtime = app.state.runtime
        original = cv2.imencode

        def encode(*args):
            runtime.gap("lost")
            return original(*args)

        fresh(app)
        monkeypatch.setattr(cv2, "imencode", encode)
        assert runtime.image(live=True) is None
        assert runtime.live_packet is None
