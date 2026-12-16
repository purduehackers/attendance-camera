import numpy as np
import supervision as sv

from attendance_camera.config import Calibration
from attendance_camera.counting import CrossingCounter
from attendance_camera.vision import PersonDetector, make_tracker


def test_head_decode_undoes_padding_rotation_and_clips_edge():
    from attendance_camera.vision import HeadModel

    # On a 200x100 image, 180-degree rotation maps this prediction back to
    # [170, 80, 210, 100], clipped at the right edge to [170, 80, 200, 100].
    values = np.array([[[30], [40], [80], [40], [0.8]]], dtype=np.float32)
    result = HeadModel.decode(values, 2, 10, 20, 200, 100, 180, 0.4)
    assert np.allclose(result.xyxy, [[170, 80, 200, 100]])
    assert np.allclose(result.confidence, [0.8])


def test_head_model_rejects_wrong_export_and_nonfinite_values():
    import pytest
    from attendance_camera.vision import HeadModel

    with pytest.raises(ValueError, match="single-class"):
        HeadModel.decode(np.zeros((1, 84, 8400)), 1, 0, 0, 100, 100, 0, 0.4)
    values = np.array([[[50, 50], [50, 50], [20, 20], [20, 20], [np.nan, 0.3]]])
    assert not len(HeadModel.decode(values, 1, 0, 0, 100, 100, 0, 0.4))


def test_head_model_uses_rgb_normalized_and_centered_padding():
    from attendance_camera.vision import HeadModel

    class Session:
        def run(self, _, inputs):
            tensor = inputs["images"]
            assert tensor.shape == (1, 3, 640, 640)
            assert np.allclose(tensor[0, :, 320, 320], [30 / 255, 20 / 255, 10 / 255])
            assert np.allclose(tensor[0, :, 0, 0], 114 / 255)
            return [np.zeros((1, 5, 1), dtype=np.float32)]

    model = HeadModel.__new__(HeadModel)
    model.session, model.input_name, model.input_size = Session(), "images", 640
    model.input_height = 640
    assert not len(model.detect(np.full((100, 200, 3), [10, 20, 30], dtype=np.uint8)))


def test_rectangular_live_model_maps_back_to_720p():
    from attendance_camera.vision import HeadModel

    class Session:
        def run(self, _, inputs):
            tensor = inputs["images"]
            assert tensor.shape == (1, 3, 128, 224)
            assert np.allclose(tensor[0, :, [0, -1], :], 114 / 255)
            assert np.allclose(tensor[0, :, 1:-1, :], 0)
            return [np.array([[[112], [64], [112], [63], [0.9]]], dtype=np.float32)]

    model = HeadModel.__new__(HeadModel)
    model.session, model.input_name = Session(), "images"
    model.input_size, model.input_height = 224, 128
    model.dynamic_width = True
    result = model.detect(np.zeros((720, 1280, 3), dtype=np.uint8), image_scale=1)
    assert np.allclose(result.xyxy, [[320, 180, 960, 540]])


def test_head_ensemble_removes_screen_and_merges_views():
    from attendance_camera.config import Settings
    from attendance_camera.vision import HeadDetector

    class Model:
        def detect(self, *args):
            return sv.Detections(
                xyxy=np.array([[350, 10, 700, 400], [360, 15, 690, 395], [520, 430, 590, 500]]),
                confidence=np.array([0.8, 0.7, 0.95]), class_id=np.zeros(3, dtype=int))

    model = HeadDetector.__new__(HeadDetector)
    model.primary = model.secondary = Model()
    model.settings = Settings()
    boxes = model.detect(np.zeros((600, 1000, 3), dtype=np.uint8))
    assert len(boxes) == 1
    assert np.allclose(boxes.xyxy[0], [350, 10, 700, 400])


def test_yolox_person_decode_and_nms():
    detector = PersonDetector.__new__(PersonDetector)
    detector.grid = np.array([[1, 1], [1, 1]], dtype=np.float32)
    detector.scale = np.array([[8], [8]], dtype=np.float32)
    predictions = np.zeros((2, 85), dtype=np.float32)
    predictions[:, 2:4] = np.log(4)
    predictions[:, 4:6] = 0.9
    detected = detector.decode(predictions, 1, 100, 100)
    assert len(detected) == 1
    assert detected.class_id[0] == 0
    assert np.allclose(detected.xyxy[0], [0, 0, 24, 24])
    predictions[:, 5] = 0
    assert len(detector.decode(predictions, 1, 100, 100)) == 0


def test_bytetrack_to_counting_pipeline_with_synthetic_boxes():
    tracker = make_tracker(10, 0.4)
    counter = CrossingCounter(Calibration())
    total = [0, 0]
    for index, y in enumerate(np.linspace(0.2, 0.8, 31)):
        detections = sv.Detections(
            xyxy=np.array([[40, y * 100 - 10, 60, y * 100 + 10]]),
            confidence=np.array([0.9]),
            class_id=np.array([0]),
        )
        tracked = tracker.update(detections, timestamp=index * 0.1)
        centers = [
            (int(key), float((b[0] + b[2]) / 200), float((b[1] + b[3]) / 200))
            for key, b in zip(tracked.tracker_id, tracked.xyxy)
            if key >= 0
        ]
        total = [a + b for a, b in zip(total, counter.update(centers, index * 0.1))]
    assert total == [1, 0]


def test_fast_head_crossings_in_both_directions():
    from pathlib import Path
    from attendance_camera.config import load_settings

    # Sparse observations with a partially clipped head at both edges.
    s = load_settings(Path(__file__).resolve().parents[1] / "config/head-live.example.toml")
    tracker = make_tracker(s.fps, s.confidence, fast_crossings=True)
    counter = CrossingCounter(s.calibration)
    total = [0, 0]
    for t, top, bottom in [(0, 0.5, 1), (0.13, 0.36, 0.94), (0.28, 0.08, 0.7),
                           (0.4, 0, 0.45), (2, 0, 0.36), (2.16, 0, 0.48),
                           (2.29, 0.13, 0.87), (2.43, 0.51, 1)]:
        d = sv.Detections(xyxy=np.array([[30, top*100, 68, bottom*100]]),
                          confidence=np.array([0.79]), class_id=np.array([0]))
        tr = tracker.update(d, timestamp=t)
        centers = [(int(k), 0.49, (top + bottom)/2) for k in tr.tracker_id if k >= 0]
        counts = counter.update(centers, t)
        total = [a + b for a, b in zip(total, counts)]
    assert total == [1, 1]


def test_fast_pass_keeps_the_only_observation_before_the_buffer(tmp_path):
    import time
    from pathlib import Path

    from attendance_camera.config import load_settings
    from attendance_camera.runtime import Runtime
    from attendance_camera.store import Store
    from attendance_camera.vision import track_centers

    s = load_settings(Path(__file__).resolve().parents[1] / "config/head-live.example.toml")
    tracker = make_tracker(s.fps, s.confidence, fast_crossings=True)
    store = Store(tmp_path / "test.sqlite3")
    try:
        run = Runtime(s, store)
        run.update_calibration(s.calibration)
        store.start(0)
        frame = np.zeros((100, 100, 3), np.uint8)
        now = time.monotonic()
        # Only the initial box lies above the buffer, before track confirmation.
        for index, y in enumerate([39, 49, 59, 69, 79]):
            t = index / 30
            d = sv.Detections(xyxy=np.array([[32, y-20, 68, y+20]], dtype=float),
                              confidence=np.array([0.8]), class_id=np.array([0]))
            current, first = track_centers(tracker, d, t, 100, 100, recover_first=True)
            assert len(first) == (1 if index == 1 else 0)
            run.process(current, frame, now + t, media_time=t, first_centers=first)
            assert store.active()["incoming"] == int(y >= 69)
        assert store.active()["outgoing"] == 0
    finally:
        store.close()


def test_first_points_follow_the_matched_track_when_detection_order_changes():
    from attendance_camera.vision import track_centers

    tracker = make_tracker(30, 0.3, fast_crossings=True)
    boxes = np.array([[10, 10, 40, 50], [60, 50, 90, 90]], dtype=float)
    for i in range(2):
        d = sv.Detections(xyxy=boxes if i == 0 else boxes[::-1],
                          confidence=np.array([0.9, 0.9]), class_id=np.array([0, 0]))
        current, first = track_centers(tracker, d, i/30, 100, 100, recover_first=True)
        if i == 0:
            assert not first and not current
    assert len(first) == 2
    assert np.allclose(sorted(first), sorted(current))


def test_vga_trims_only_padding_and_does_not_change_hd_or_fixed_inputs():
    from attendance_camera.vision import HeadModel

    widths = []

    class Session:
        def run(self, _, inputs):
            tensor = inputs["images"]
            widths.append(tensor.shape[-1])
            # A box covering the central half of the unpadded VGA picture.
            if tensor.shape[-1] == 192:
                assert np.allclose(tensor[0, :, :, :10], 114 / 255)
                assert np.allclose(tensor[0, :, :, 10:181], 0)
                assert np.allclose(tensor[0, :, :, 181:], 114 / 255)
                return [np.array([[[10 + 256 / 3], [64], [256 / 3], [64], [0.9]]])]
            return [np.zeros((1, 5, 1))]

    model = HeadModel.__new__(HeadModel)
    model.session, model.input_name = Session(), "images"
    model.input_size, model.input_height = 224, 128
    model.dynamic_width = True
    model.fast_vga = False
    vga = np.zeros((480, 640, 3), dtype=np.uint8)
    result = model.detect(vga, image_scale=1)
    assert np.allclose(result.xyxy, [[160, 120, 480, 360]])
    model.detect(np.zeros((720, 1280, 3), dtype=np.uint8), image_scale=1)
    model.dynamic_width = False
    model.detect(vga, image_scale=1)
    assert widths == [192, 224, 224]


def test_fast_vga_preserves_entire_view_and_switches_back_to_hd(monkeypatch):
    from types import SimpleNamespace

    from attendance_camera import vision

    shapes = []
    input_spec = SimpleNamespace(name="images", shape=["batch", 3, "height", "width"])

    class Session:
        def get_inputs(self):
            return [input_spec]

        def run(self, _, inputs):
            tensor = inputs["images"]
            h, w = tensor.shape[-2:]
            shapes.append((w, h))
            if (w, h) == (128, 96):
                # Edges survive resizing and RGB conversion, with no letterbox.
                assert np.allclose(tensor[0, :, 0, 0], [1, 0, 0])
                assert np.allclose(tensor[0, :, -1, -1], [0, 0, 1])
                return [np.array([[[64], [48], [64], [48], [0.8]]])]
            return [np.zeros((1, 5, 1))]

    monkeypatch.setattr(vision.ort, "InferenceSession", lambda *a, **kw: Session())
    model = vision.HeadModel("unused", 1, 224, 128, fast_vga=True)
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    frame[:5, :5, 2] = frame[-5:, -5:, 0] = 255
    hd = np.zeros((720, 1280, 3), dtype=np.uint8)
    for _ in range(2):
        result = model.detect(frame, image_scale=1)
        assert np.allclose(result.xyxy, [[160, 120, 480, 360]])
        model.detect(hd, image_scale=1)

    input_spec.shape = [1, 3, 128, 224]
    fixed = vision.HeadModel("unused", 1, 224, 128, fast_vga=True)
    fixed.detect(frame, image_scale=1)
    assert shapes == [(128, 96), (224, 128)] * 2 + [(224, 128)]


def test_fast_vga_requires_full_scale_single_model():
    import pytest

    from attendance_camera.config import Settings

    with pytest.raises(ValueError, match="head_vga_fast"):
        Settings(head_vga_fast=True, detector="head", head_image_scale=0.8)
    with pytest.raises(ValueError, match="head_vga_fast"):
        Settings(head_vga_fast=True, detector="yolox_person", head_image_scale=1)


def test_vga_pixel_gather_matches_bilinear_tensor_exactly():
    import cv2
    from attendance_camera.vision import HeadModel

    rng = np.random.default_rng(713)
    frame = rng.integers(0, 256, (480, 672, 3), dtype=np.uint8)[:, :640]
    model = HeadModel.__new__(HeadModel)
    model.input_name = "images"
    model.fast_vga = True

    class Session:
        def run(self, _, inputs):
            assert np.array_equal(inputs["images"], expected)
            return [np.zeros((1, 5, 1), dtype=np.float32)]

    model.session = Session()
    for rotation in (0, 180):
        source = frame[::-1, ::-1] if rotation else frame
        canvas = cv2.resize(source, (128, 96), interpolation=cv2.INTER_LINEAR)
        expected = np.ascontiguousarray(canvas[:, :, ::-1].transpose(2, 0, 1)[None], dtype=np.float32)
        expected /= 255
        model.detect(frame, rotation, image_scale=1)


def test_single_head_nms_matches_supervision():
    from attendance_camera.vision import suppress_heads

    # A cluster, tied winners, a second person, and the two IoU boundaries.
    for boxes, scores in [
        ([[0, 0, 20, 10], [1, 0, 20, 10], [1, 0, 19, 10]], [.3, .9, .7]),
        ([[0, 0, 20, 10], [1, 0, 20, 10]], [.9, .9]),
        ([[0, 0, 20, 10], [30, 0, 40, 10], [1, 0, 19, 10]], [.6, .9, .5]),
        ([[0, 0, 20, 10], [0, 0, 8, 10]], [.8, .6]),
        ([[0, 0, 20, 10], [0, 0, 9, 10]], [.8, .6]),
    ]:
        d = sv.Detections(xyxy=np.array(boxes, np.float32), confidence=np.array(scores, np.float32),
                          class_id=np.zeros(len(scores), dtype=int))
        for threshold in (0.4, 0.45):
            expected = d.with_nms(threshold=threshold)
            actual = suppress_heads(d, threshold)
            for key in ("xyxy", "confidence", "class_id"):
                assert np.array_equal(getattr(actual, key), getattr(expected, key))
