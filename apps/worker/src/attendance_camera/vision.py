"""ONNX head and person detectors with ephemeral ByteTrack association.

Tensor conventions follow Megvii's Apache-2.0 YOLOX ONNX deployment documentation.
See docs/software/Server.md for model provenance and the overhead-view limitations.
"""

import os
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort
import supervision as sv
from trackers import ByteTrackTracker


class PersonDetector:
    def __init__(self, model: Path, threads: int = 2):
        options = ort.SessionOptions()
        options.intra_op_num_threads = threads
        options.inter_op_num_threads = 1
        self.session = ort.InferenceSession(str(model), options, providers=["CPUExecutionProvider"])
        tensor = self.session.get_inputs()[0]
        self.input_name = tensor.name
        if len(tensor.shape) != 4 or tensor.shape[:2] != [1, 3]:
            raise ValueError("Expected a batch-1, three-channel YOLOX ONNX model.")
        self.height, self.width = map(int, tensor.shape[2:])
        grid, scale = [], []
        for stride in (8, 16, 32):
            for y in range(self.height // stride):
                for x in range(self.width // stride):
                    grid.append((x, y))
                    scale.append(stride)
        self.grid = np.asarray(grid, dtype=np.float32)
        self.scale = np.asarray(scale, dtype=np.float32)[:, None]

    def detect(self, frame: np.ndarray) -> sv.Detections:
        height, width = frame.shape[:2]
        ratio = min(self.height / height, self.width / width)
        resized = cv2.resize(frame, (int(width * ratio), int(height * ratio)))
        padded = np.full((self.height, self.width, 3), 114, dtype=np.uint8)
        padded[: resized.shape[0], : resized.shape[1]] = resized
        # This release expects BGR float32 0..255 with top-left letterboxing.
        tensor = np.ascontiguousarray(padded.transpose(2, 0, 1)[None], dtype=np.float32)
        predictions = self.session.run(None, {self.input_name: tensor})[0][0]
        return self.decode(predictions, ratio, width, height)

    def decode(self, predictions, ratio, width, height) -> sv.Detections:
        if predictions.shape != (len(self.grid), 85):
            raise ValueError("Expected the raw COCO YOLOX ONNX output (N, 85).")
        # COCO class zero is person. Keep weak detections for ByteTrack's second pass.
        scores = predictions[:, 4] * predictions[:, 5]
        keep = np.isfinite(predictions).all(axis=1) & (scores >= 0.1)
        keep &= predictions[:, 5:].argmax(axis=1) == 0
        if not keep.any():
            return sv.Detections.empty()
        values = predictions[keep]
        centers = (values[:, :2] + self.grid[keep]) * self.scale[keep]
        sizes = np.exp(np.clip(values[:, 2:4], -20, 20)) * self.scale[keep]
        boxes = np.concatenate((centers - sizes / 2, centers + sizes / 2), axis=1) / ratio
        boxes[:, [0, 2]] = np.clip(boxes[:, [0, 2]], 0, width)
        boxes[:, [1, 3]] = np.clip(boxes[:, [1, 3]], 0, height)
        good = (boxes[:, 2] > boxes[:, 0]) & (boxes[:, 3] > boxes[:, 1])
        detections = sv.Detections(
            xyxy=boxes[good],
            confidence=scores[keep][good],
            class_id=np.zeros(int(good.sum()), dtype=int),
        )
        return detections.with_nms(threshold=0.45)


def make_tracker(fps: float, confidence: float, *, fast_crossings: bool = False):
    return ByteTrackTracker(
        frame_rate=fps,
        lost_track_buffer=15 if fast_crossings else 30,
        track_activation_threshold=confidence,
        high_conf_det_threshold=confidence,
        # ByteTrack already waits for a second observation for a new ID.
        minimum_consecutive_frames=1 if fast_crossings else 2,
    )


def track_centers(tracker, detections, timestamp, width, height, *, recover_first=False):
    """Return current centers and the first observation of newly confirmed heads.

    ByteTrack assigns -1 on the first detection. Save its position only while
    updating the next frame and let ByteTrack itself decide the association.
    Never link two unconfirmed boxes by their shared -1 ID.
    """
    def center(key, box):
        return (int(key), float((box[0] + box[2]) / (2 * width)),
                float((box[1] + box[3]) / (2 * height)))

    pending = []
    if recover_first:
        pending = [(t, t.get_state_bbox().copy()) for t in tracker.tracks
                   if t.tracker_id < 0 and t.time_since_update == 0]
    tracked = tracker.update(detections, timestamp=timestamp)
    first = [center(t.tracker_id, box) for t, box in pending if t.tracker_id >= 0]
    current = [center(key, box) for key, box in zip(tracked.tracker_id, tracked.xyxy) if key >= 0]
    return current, first


class HeadModel:
    """Raw single-class YOLOv8 ONNX: RGB/255, centered letterbox, (1, 5, N).

    Extra padding makes the very large overhead heads closer to the model's
    training scale. Coordinates are mapped back before filtering or tracking.
    """

    def __init__(self, model: Path, threads: int = 3, input_size: int = 640,
                 input_height: int | None = None, *, fast_vga: bool = False, cpus: tuple[int, ...] = ()):
        options = ort.SessionOptions()
        options.intra_op_num_threads = threads
        options.inter_op_num_threads = 1
        if cpus:
            # ORT numbers CPUs from one. The caller takes the first CPU
            # and the remaining threads each get a separate one.
            options.add_session_config_entry(
                "session.intra_op_thread_affinities", ";".join(str(c + 1) for c in cpus[1:])
            )
        # Briefly spin between operators, then yield idle cores between frames.
        options.add_session_config_entry("session.intra_op.spin_duration_us", "50")
        self.session = ort.InferenceSession(str(model), options, providers=["CPUExecutionProvider"])
        tensor = self.session.get_inputs()[0]
        if len(tensor.shape) != 4 or tensor.shape[1] != 3:
            raise ValueError("Expected a three-channel head detection ONNX model.")
        self.input_height = input_height or input_size
        for actual, expected in zip(tensor.shape, [1, 3, self.input_height, input_size]):
            if isinstance(actual, int) and actual != expected:
                raise ValueError("Head model input dimensions do not match the configured shape.")
        self.input_name, self.input_size = tensor.name, input_size
        self.dynamic_width = not isinstance(tensor.shape[3], int)
        self.fast_vga = fast_vga and self.dynamic_width and not isinstance(tensor.shape[2], int)

    def detect(self, frame, rotation=0, image_scale=0.65, threshold=0.4):
        if rotation not in (0, 180):
            raise ValueError("Supported head model rotations are 0 and 180 degrees.")
        height, width = frame.shape[:2]
        rotated = cv2.rotate(frame, cv2.ROTATE_180) if rotation else frame
        # Choose per frame so reconnecting at HD never inherits the VGA geometry.
        # Both dimensions divide by five, preserving the whole view without padding.
        if (width, height) == (640, 480) and self.fast_vga:
            # At exactly 5:1 OpenCV's bilinear sample lands on the middle
            # pixel of each block. Gather it directly in the tensor copy below.
            canvas = rotated[2::5, 2::5]
            ratio, left, top = 0.2, 0, 0
        else:
            canvas, ratio, left, top = self.letterbox(rotated, image_scale)
        tensor = np.ascontiguousarray(canvas[:, :, ::-1].transpose(2, 0, 1)[None],
                                     dtype=np.float32)
        tensor /= 255
        predictions = self.session.run(None, {self.input_name: tensor})[0]
        return self.decode(predictions, ratio, left, top, width, height, rotation, threshold)

    def letterbox(self, rotated, image_scale):
        height, width = rotated.shape[:2]
        ratio = min(self.input_size / width, self.input_height / height) * image_scale
        rw, rh = max(1, round(width * ratio)), max(1, round(height * ratio))
        # Keep every resized pixel. Trim only complete 32-pixel stride blocks
        # of excess side padding on dynamic, full-scale inputs. Never mutate
        # the shared model when a reconnect changes the camera aspect ratio.
        canvas_width = self.input_size
        if image_scale == 1 and self.dynamic_width:
            canvas_width = min(canvas_width, max(192, (rw + 31) // 32 * 32))
        left, top = (canvas_width - rw) // 2, (self.input_height - rh) // 2
        canvas = np.full((self.input_height, canvas_width, 3), 114, dtype=np.uint8)
        cv2.resize(rotated, (rw, rh), dst=canvas[top:top + rh, left:left + rw])
        return canvas, ratio, left, top

    @staticmethod
    def decode(predictions, ratio, left, top, width, height, rotation, threshold):
        if predictions.ndim != 3 or predictions.shape[:2] != (1, 5):
            raise ValueError("Expected raw single-class YOLO head output (1, 5, N).")
        values = predictions[0].T
        values = values[np.isfinite(values).all(axis=1) & (values[:, 4] >= threshold)]
        if not len(values):
            return sv.Detections.empty()
        centers, half = values[:, :2], values[:, 2:4] / 2
        boxes = np.concatenate((centers - half, centers + half), axis=1)
        boxes = (boxes - [left, top, left, top]) / ratio
        if rotation == 180:
            boxes = np.column_stack((width - boxes[:, 2], height - boxes[:, 3],
                                     width - boxes[:, 0], height - boxes[:, 1]))
        np.clip(boxes, 0, [width, height, width, height], out=boxes)
        good = (boxes[:, 2] > boxes[:, 0]) & (boxes[:, 3] > boxes[:, 1])
        return sv.Detections(xyxy=boxes[good].astype(np.float32), confidence=values[good, 4],
                             class_id=np.zeros(int(good.sum()), dtype=int))


def suppress_heads(detected, threshold):
    """NMS for multiple boxes of the same head class at IoU 0.40 or 0.45."""
    # Every pair covers the common intersection and fits inside the envelope.
    # If that lower bound exceeds 0.5, only the best box can survive NMS.
    boxes = detected.xyxy.astype(np.float64)
    lo, hi = boxes.min(axis=0), boxes.max(axis=0)
    w, h = lo[2:] - hi[:2]
    width, height = hi[2:] - lo[:2]
    if threshold <= 0.45 and w > 0 and h > 0 and w * h > 0.5 * width * height:
        scores = detected.confidence
        best = scores.argmax()
        if np.count_nonzero(scores == scores[best]) == 1:
            return detected[best:best + 1]
    # Keep Supervision's exact tie-breaking, boundary handling and ordering.
    return detected.with_nms(threshold=threshold)


class HeadDetector:
    """One pass for live inference, or the original three-view ensemble.

    Size limits are camera calibration parameters, not a general solution to
    reflections/screens. Validate them again if the camera moves.
    """

    cpus = ()

    def __init__(self, settings):
        # Opt in only on a verified Linux mask with one CPU per physical
        # core. Leave the single-thread parallel session free to migrate.
        if (settings.inference_pin_threads and settings.detector == "head"
                and settings.inference_jobs == 1 and settings.inference_threads > 1
                and hasattr(os, "sched_getaffinity")):
            allowed = sorted(os.sched_getaffinity(0))
            if len(allowed) == settings.inference_threads:
                self.cpus = tuple(allowed)
        self.primary = HeadModel(settings.model_path, settings.inference_threads,
                                 settings.head_input_size, settings.head_input_height,
                                 fast_vga=settings.head_vga_fast, cpus=self.cpus)
        self.secondary = None
        if settings.detector == "head_ensemble":
            self.secondary = HeadModel(settings.head_secondary_model_path,
                                       settings.inference_threads, settings.head_input_size,
                                       settings.head_input_height)
        self.settings = settings

    def detect(self, frame):
        if not self.cpus:
            return self._detect(frame)
        # Restore the mask before capture or the fallback pool can start
        # new threads inheriting just the caller's CPU.
        os.sched_setaffinity(0, {self.cpus[0]})
        try:
            return self._detect(frame)
        finally:
            os.sched_setaffinity(0, self.cpus)

    def _detect(self, frame):
        s = self.settings
        detected = self.primary.detect(frame, 0, s.head_image_scale, s.confidence)
        if self.secondary is not None:
            detected = sv.Detections.merge([
                detected,
                self.primary.detect(frame, 180, s.head_image_scale, s.confidence),
                self.secondary.detect(frame, 0, s.head_image_scale, s.confidence),
            ])
        if not len(detected):
            return detected
        height, width = frame.shape[:2]
        sizes = detected.xyxy[:, 2:4] - detected.xyxy[:, :2]
        keep = ((sizes[:, 0] >= width * s.head_min_width)
                & (sizes[:, 1] >= height * s.head_min_height))
        if not keep.all():
            detected = detected[keep]
        if len(detected) < 2:
            return detected
        return suppress_heads(detected, 0.40 if s.detector == "head" else 0.45)


def make_detector(settings):
    if settings.detector in ("head", "head_ensemble"):
        return HeadDetector(settings)
    return PersonDetector(settings.model_path, settings.inference_threads)
