"""Exercise every anchor of the pinned detector, including empty and mixed batches.

Use on the development machine with onnx installed. Feed the same artificial
classification logits into both graphs in memory. This forces the box decoder
to handle grid locations that may never occur in a small set of camera stills.
Also compare real, unmodified exports with benchmark_quality.py.
"""

import argparse
from pathlib import Path

import numpy as np
import onnx
from onnx import helper
import onnxruntime as ort

from gate_head import FLOOR


def controlled_session(path, threads):
    model = onnx.load(path)
    for level in range(3):
        name = f"/model.22/cv3.{level}/cv3.{level}.2/Conv"
        node = next(n for n in model.graph.node if n.name == name)
        logits = helper.make_tensor_value_info(
            f"logits_{level}", onnx.TensorProto.FLOAT, ["batch", 1, f"h{level}", f"w{level}"]
        )
        model.graph.input.append(logits)
        node.CopyFrom(helper.make_node("Identity", [logits.name], [node.output[0]]))
    options = ort.SessionOptions()
    options.intra_op_num_threads = threads
    options.log_severity_level = 3  # Classifier weights are unused in this test.
    return ort.InferenceSession(
        model.SerializeToString(), options, providers=["CPUExecutionProvider"]
    )


def verify(source, candidate, threads):
    reference = controlled_session(source, threads)
    trial = controlled_session(candidate, threads)
    rng = np.random.default_rng(4)
    cases = boxes = 0
    for batch, height, width in [
        (1, 96, 128),
        (1, 128, 192),
        (1, 128, 224),
        (3, 96, 128),
        (2, 128, 224),
        (1, 640, 640),
        (1, 160, 320),
    ]:
        images = rng.random((batch, 3, height, width), dtype=np.float32)
        for density in (1.0, 0.0, 0.001, 0.02, 0.32, 0.9):
            inputs = {"images": images}
            for level, stride in enumerate((8, 16, 32)):
                shape = (batch, 1, height // stride, width // stride)
                keep = rng.random(shape) < density
                inputs[f"logits_{level}"] = np.where(keep, 1, -8).astype(np.float32)
            original = reference.run(None, inputs)[0].transpose(0, 2, 1)
            optimized = trial.run(None, inputs)[0].transpose(0, 2, 1)
            eligible = original[:, :, 4] >= FLOOR
            if (
                original.shape != optimized.shape
                or original[:, :, 4].tobytes() != optimized[:, :, 4].tobytes()
                or original[eligible].tobytes() != optimized[eligible].tobytes()
            ):
                raise ValueError(f"Output changed for {images.shape}, {density=}, {threads=}")
            boxes += int(eligible.sum())
            cases += 1
    print(f"{threads} threads, {cases} cases, {boxes} retained boxes and all scores identical")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    for threads in (1, 6):
        verify(args.source, args.candidate, threads)
