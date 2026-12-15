"""Explicit offline image evaluation. Never invoked by the live counting service.

uv run python apps/worker/scripts/evaluate_stills.py --config apps/worker/config/head-server.example.toml \
    --input local/head-evaluation/frames --output local/head-evaluation/onnx \
    --annotations local/head-evaluation/annotations.json
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import time

import cv2
import numpy as np

from attendance_camera.config import load_settings
from attendance_camera.overlays import annotate
from attendance_camera.vision import make_detector


def overlap(a, b):
    intersection = max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(
        0, min(a[3], b[3]) - max(a[1], b[1]))
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - intersection
    return intersection / union if union > 0 else 0


def match_boxes(boxes, scores, references, threshold=0.5):
    unmatched = set(range(len(references)))
    matches = []
    for index in np.argsort(-np.asarray(scores)):
        best = max(unmatched, key=lambda key: overlap(boxes[index], references[key]), default=None)
        if best is not None and overlap(boxes[index], references[best]) >= threshold:
            matches.append(float(overlap(boxes[index], references[best])))
            unmatched.remove(best)
    return {"true_positive": len(matches), "false_positive": len(boxes) - len(matches),
            "false_negative": len(unmatched), "matched_iou": matches}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--annotations", type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    settings = load_settings(args.config)
    detector = make_detector(settings)
    references = None
    if args.annotations:
        references = {r["file"]: r["heads"] for r in json.loads(
            args.annotations.read_text())["frames"]}
    files = sorted(p for p in args.input.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png"))
    if not files:
        parser.error("No input images found.")
    args.output.mkdir(parents=True, exist_ok=True)
    # Keep model startup outside the recorded per-image inference latency.
    detector.detect(np.full((720, 1280, 3), 114, dtype=np.uint8))
    rows, thumbnails = [], []
    for path in files:
        if references is not None and path.name not in references:
            raise ValueError(f"Missing annotation for {path.name}; refusing to assume no heads.")
        frame = cv2.imread(str(path))
        if frame is None:
            raise ValueError(f"Could not read {path}")
        height, width = frame.shape[:2]
        started = time.perf_counter()
        detected = detector.detect(frame)
        elapsed_ms = (time.perf_counter() - started) * 1000
        detected = detected[detected.confidence >= settings.confidence]
        row = {"file": path.name, "image_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
               "boxes_xyxy": detected.xyxy.tolist(), "confidence": detected.confidence.tolist(),
               "inference_ms": elapsed_ms}
        if references is not None:
            row.update(match_boxes(detected.xyxy, detected.confidence, references[path.name]))
        rows.append(row)
        label = "person" if settings.detector == "yolox_person" else "head"
        boxes = [(float(b[0] / width), float(b[1] / height), float(b[2] / width),
                  float(b[3] / height), float(score), label)
                 for b, score in zip(detected.xyxy, detected.confidence)]
        centers = [(i, (b[0] + b[2]) / 2, (b[1] + b[3]) / 2) for i, b in enumerate(boxes)]
        image = annotate(frame, settings.calibration, boxes, centers)
        image = cv2.copyMakeBorder(image, 48, 40, 0, 0, cv2.BORDER_CONSTANT, value=(39, 24, 17))
        cv2.putText(image, f"{path.stem} | {len(detected)} {label} detections", (16, 32),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 1, cv2.LINE_AA)
        cv2.putText(image, "Green: model boxes | Cyan: manual doorway | Yellow: line + buffer",
                    (16, image.shape[0] - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                    (220, 210, 200), 1, cv2.LINE_AA)
        if not cv2.imwrite(str(args.output / (path.stem + '.jpg')), image):
            raise RuntimeError("Could not write annotated image.")
        thumbnails.append(cv2.resize(image, (800, round(image.shape[0] * 800 / image.shape[1]))))
    th = max(im.shape[0] for im in thumbnails)
    sheet = np.full((64 + th * ((len(thumbnails) + 1) // 2), 1600, 3), (39, 24, 17), np.uint8)
    cv2.putText(sheet, "Actual predictions / provisional doorway / stills cannot establish direction",
                (18, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (235, 230, 220), 1, cv2.LINE_AA)
    for i, im in enumerate(thumbnails):
        y, x = 64 + (i // 2) * th, (i % 2) * 800
        sheet[y:y + im.shape[0], x:x + 800] = im
    cv2.imwrite(str(args.output / "all-six-frames.jpg"), sheet)
    model_paths = [settings.model_path]
    if settings.detector == "head_ensemble":
        model_paths.append(settings.head_secondary_model_path)
    report = {
        "scope": "Development examples used for model/threshold selection; NOT independent accuracy.",
        "doorway": "Manual fixed reference, not a learned door detector; direction unverified.",
        "configuration": settings.model_dump(mode="json", exclude={"token", "camera_url"}),
        "models": [{"file": p.name, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
                   for p in model_paths],
        "frames": rows,
        "median_inference_ms": float(np.median([r["inference_ms"] for r in rows])),
    }
    if references is not None:
        report["totals"] = {k: sum(r[k] for r in rows)
                            for k in ("true_positive", "false_positive", "false_negative")}
        overlaps = [iou for r in rows for iou in r["matched_iou"]]
        report["mean_matched_iou"] = float(np.mean(overlaps)) if overlaps else None
    (args.output / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k not in ("frames", "configuration")},
                     indent=2))


if __name__ == "__main__":
    main()
