"""Score labeled stills and their synthetic H.264 replays at IoU >= 0.5.

These are development examples. They cannot measure real crossing accuracy.
"""

import argparse
import hashlib
import json
from pathlib import Path

import av
import cv2
import numpy as np

from attendance_camera.config import load_settings
from attendance_camera.vision import make_detector
from benchmark_pipeline import crop_bounds, fit_frame, make_packets, motion_transform
from evaluate_stills import match_boxes


def clip(boxes, width, height):
    boxes = np.clip(boxes, 0, [width, height, width, height])
    return boxes[(boxes[:, 2:] > boxes[:, :2]).all(axis=1)]


def stills(files, labels, width, height):
    for path in files:
        image = cv2.imread(str(path))
        if image is None:
            raise ValueError(f"Unreadable frame: {path.name}")
        x, y, rw, rh = crop_bounds(image, width, height)
        boxes = np.asarray(labels[path.name], dtype=float).reshape(-1, 4)
        boxes -= [x, y, x, y]
        boxes *= [width / rw, height / rh] * 2
        yield fit_frame(image, width, height), clip(boxes, width, height)


def motion(packets, references, width, height, fps):
    decoder = av.CodecContext.create("h264", "r")
    index = 0
    for packet in [*packets, None]:
        for frame in decoder.decode(av.Packet(packet) if packet is not None else None):
            source, pan = motion_transform(index, len(references), width, fps)
            boxes = references[source] + [pan, 0, pan, 0]
            if (boxes[:, 0] < 0).any() or (boxes[:, 2] > width).any():
                raise ValueError("Pan would wrap a labeled head across the frame edge")
            yield frame.to_ndarray(format="bgr24"), boxes
            index += 1
    if index != 2 * fps:
        raise ValueError(f"Decoded {index} frames, expected {2 * fps}")


def score(detector, frames):
    totals = dict(true_positive=0, false_positive=0, false_negative=0)
    overlaps = []
    digest = hashlib.sha256()
    count = 0
    for image, boxes in frames:
        predicted = detector.detect(image)
        # Include empty frames and ordering. Equal IoU averages can otherwise
        # hide a confidence change, a shifted box or a different NMS decision.
        digest.update(len(predicted).to_bytes(4, "little"))
        digest.update(predicted.xyxy.tobytes())
        digest.update(predicted.confidence.tobytes())
        result = match_boxes(predicted.xyxy, predicted.confidence, boxes)
        for key in totals:
            totals[key] += result[key]
        overlaps.extend(result["matched_iou"])
        count += 1
    return dict(frames=count, **totals, mean_matched_iou=np.mean(overlaps) if overlaps else None,
                detections_sha256=digest.hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frames", type=Path, help="Directory of original frame-*.png images")
    parser.add_argument("--annotations", type=Path, required=True, help="Original pixel labels")
    profile = Path(__file__).resolve().parents[1] / "config/head-live.example.toml"
    parser.add_argument("--config", type=Path, default=profile)
    parser.add_argument("--baseline", type=Path, help="Score another profile on identical packets")
    parser.add_argument("--require-identical", action="store_true",
                        help="Fail if any box or confidence differs from the baseline")
    parser.add_argument("--width", type=int, choices=[640, 1280, 1920], default=640)
    parser.add_argument("--height", type=int, help="Defaults to 480 for VGA and 16:9 for HD")
    parser.add_argument("--fps", type=int, default=90)
    args = parser.parse_args()
    if args.require_identical and not args.baseline:
        parser.error("--require-identical needs --baseline")
    w, h = args.width, args.height
    if h is None:
        h = 480 if w == 640 else w * 9 // 16
    if (w, h) not in {(640, 360), (640, 480), (1280, 720), (1920, 1080)} or not 30 <= args.fps <= 90:
        parser.error("Choose 640x360, 640x480, 1280x720 or 1920x1080 at 30–90 fps")

    files = sorted(args.frames.glob("frame-*.png"))
    rows = json.loads(args.annotations.read_text())["frames"]
    labels = {row["file"]: row["heads"] for row in rows}
    if not files or len(labels) != len(rows) or set(labels) != {p.name for p in files}:
        parser.error("Provide one annotation per frame, including empty frames")

    cv2.setNumThreads(1)
    originals = list(stills(files, labels, w, h))
    references = [boxes for _, boxes in originals]
    packets = make_packets(files, w, args.fps, h, motion=True)

    def evaluate(config):
        detector = make_detector(load_settings(config))
        replay = motion(packets, references, w, h, args.fps)
        return {"stills": score(detector, originals), "motion": score(detector, replay)}

    result = {
        "scope": "Development stills and synthetic motion only",
        "width": w, "height": h, "fps": args.fps, "iou_threshold": 0.5,
        "candidate": evaluate(args.config),
    }
    if args.baseline:
        result["baseline"] = evaluate(args.baseline)
    print(json.dumps(result, indent=2))
    if args.require_identical and result["candidate"] != result["baseline"]:
        raise SystemExit("Detection mismatch on identical frames")


if __name__ == "__main__":
    main()
