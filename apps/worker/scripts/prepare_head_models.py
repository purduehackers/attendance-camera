"""Download pinned head weights and export the secondary model on a development machine.

Requires ultralytics and onnx in an isolated environment; production needs only
the existing ONNX Runtime dependencies. Never trains on the six evaluation images.
"""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import urllib.request


SOURCES = {
    "deepghs-n.onnx": {
        "url": "https://huggingface.co/deepghs/real_head_detection/resolve/"
               "24823ff906fe4daceec1413b3af8d3f36d9060f0/head_detect_v0_n/model.onnx",
        "sha256": "955b2aca0e3ff0ceb9a47c34b54dd9359bd1baa1f5b6e2b3a8782ef3ba4fdf3d",
    },
    "v8n-head.pt": {
        "url": "https://huggingface.co/wesjos/YOLO-head-detection/resolve/"
               "563f0f1fe4b3020fb109ced1648e5bbf6f7a554b/v8n-head.pt",
        "sha256": "72582443abdb4256e1472c8a6739ce8cab9054512fd19611c70e8786b6326d58",
    },
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def download(path, source):
    if path.exists() and digest(path) == source["sha256"]:
        return
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as output:
            temporary = Path(output.name)
            with urllib.request.urlopen(source["url"], timeout=60) as response:
                while chunk := response.read(1024 * 1024):
                    output.write(chunk)
        if digest(temporary) != source["sha256"]:
            raise RuntimeError("Head model checksum mismatch; refusing installation.")
        temporary.replace(path)
    finally:
        if temporary:
            temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("local/models"))
    parser.add_argument("--dynamic", action="store_true", help="Allow a smaller CPU input canvas")
    parser.add_argument("--input-size", type=int, default=640)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for name, source in SOURCES.items():
        download(args.output / name, source)
    import ultralytics
    from ultralytics import YOLO
    import onnx

    stem = "v8n-head-dynamic" if args.dynamic else "v8n-head"
    # Export in isolation so preparing the dynamic variant never overwrites a
    # previously installed and hash-verified static model.
    with tempfile.TemporaryDirectory(dir=args.output) as temporary:
        checkpoint = Path(temporary) / (stem + ".pt")
        shutil.copyfile(args.output / "v8n-head.pt", checkpoint)
        produced = Path(YOLO(checkpoint).export(
            format="onnx", imgsz=args.input_size, opset=17, simplify=False, dynamic=args.dynamic))
        onnx.checker.check_model(str(produced))
        exported = args.output / (stem + ".onnx")
        produced.replace(exported)
    manifest = {"sources": SOURCES, "ultralytics": ultralytics.__version__,
                "onnx": onnx.__version__, "export": {"imgsz": args.input_size, "opset": 17,
                "simplify": False, "dynamic": args.dynamic},
                "artifacts": {p.name: digest(p) for p in [args.output / "deepghs-n.onnx", exported]}}
    manifest_name = "head-models-dynamic-manifest.json" if args.dynamic else "head-models-manifest.json"
    (args.output / manifest_name).write_text(json.dumps(manifest, indent=2) + "\n")
    print("Prepared two ONNX models; copy them and the manifest to p-attendance local/models.")


if __name__ == "__main__":
    main()
