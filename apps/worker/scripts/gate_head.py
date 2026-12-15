"""Specialize the pinned YOLOv8 head for the worker's confidence floor.

All class scores and all box computations that can reach the detector are
unchanged. Coordinates below the floor are unspecified. No model training,
quantization, cropping or resizing occurs here. Requires only onnx.
"""

import argparse
from hashlib import sha256
from pathlib import Path

import onnx
from onnx import TensorProto as T, helper as h

# Hash the graph including learned weights. Re-export dates are metadata.
GRAPH_SHA256 = "b927803dce6e3b4064e8dbe2a1fab36e612f2489599519a65f6bbe3a941f985b"
FLOOR = 0.15


def gate_head(source: Path, output: Path):
    model = onnx.load_from_string(source.read_bytes())
    graph = model.graph
    if [(op.domain, op.version) for op in model.opset_import] != [("", 17)] or sha256(
        graph.SerializeToString(deterministic=True)
    ).hexdigest() != GRAPH_SHA256:
        raise ValueError("Expected the pinned v8n-head-dynamic.onnx graph and weights")
    weights = {w.name: w for w in graph.initializer}

    # Move the independent classification path before the regressors. Preserve
    # the original order within each path, including all shape calculations.
    nodes = list(graph.node)
    start = next(i for i, n in enumerate(nodes) if n.name.startswith("/model.22/"))
    box, score = nodes[-1].input
    needed = {score}
    for node in reversed(nodes[start:-1]):
        if needed.intersection(node.output):
            needed.update(node.input)
    outer = nodes[:start] + [n for n in nodes[start:-1] if needed.intersection(n.output)]
    body = [n for n in nodes[start:-1] if not needed.intersection(n.output)]

    def conditional(name, value, prob, factor, branch):
        # Each empty branch supplies a placeholder tensor with the same
        # spatial dimensions as its class scores and the required channels.
        dims = [None, factor[1]] + [None] * (len(factor) - 2)
        output_info = h.make_tensor_value_info(name + "_zeros", T.FLOAT, dims)
        zero = h.make_graph(
            [
                h.make_node("Shape", [prob], [name + "_shape"]),
                h.make_node("Mul", [name + "_shape", name + "_factor"], [name + "_dims"]),
                h.make_node("ConstantOfShape", [name + "_dims"], [output_info.name]),
            ],
            name + "_skip",
            [],
            [output_info],
            [h.make_tensor(name + "_factor", T.INT64, [len(factor)], factor)],
        )
        params = [weights.pop(k) for n in branch for k in n.input if k in weights]
        branch[-1].output[0] = name + "_real"
        run = h.make_graph(
            branch,
            name + "_run",
            [],
            [h.make_tensor_value_info(name + "_real", T.FLOAT, dims)],
            params,
        )
        # Testing a logit against -2 is conservative. sigmoid(-2) ≈ 0.1192,
        # comfortably below the worker's minimum 0.15 even with FP32 rounding.
        limit = FLOOR if prob == score else -2.0
        cutoff = h.make_tensor(name + "_limit", T.FLOAT, [], [limit])
        return [
            h.make_node("Constant", [], [cutoff.name], value=cutoff),
            h.make_node("ReduceMax", [prob], [name + "_max"], keepdims=0),
            h.make_node("Less", [name + "_max", cutoff.name], [name + "_empty"]),
            h.make_node(
                "If", [name + "_empty"], [value], name=name, then_branch=zero, else_branch=run
            ),
        ]

    for level in range(3):
        reg = [n for n in body if n.name.startswith(f"/model.22/cv2.{level}/")]
        cls = [n for n in outer if n.name.startswith(f"/model.22/cv3.{level}/")]
        index = body.index(reg[0])
        body[index : index + len(reg)] = conditional(
            f"scale{level}", reg[-1].output[0], cls[-1].output[0], [1, 64, 1, 1], reg
        )
    # No accepted anchors anywhere means decoding the distances is unnecessary.
    body = conditional("decode", box, score, [1, 4, 1], body)

    del graph.node[:]
    graph.node.extend(outer + body + [nodes[-1]])
    del graph.initializer[:]
    graph.initializer.extend(weights.values())
    model.metadata_props.add(key="min_detection_threshold", value=str(FLOOR))
    onnx.checker.check_model(model)
    data = model.SerializeToString()
    with output.open("xb") as f:
        f.write(data)
    print(sha256(data).hexdigest(), output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    gate_head(args.source, args.output)
