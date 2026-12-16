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


def sparse_decode(model):
    """Decode only eligible anchors, keeping all scores in the original layout."""
    score = model.graph.node[-1].input[1]
    gate = next(n for n in model.graph.node if n.name == "decode")
    graph = next(a.g for a in gate.attribute if a.name == "else_branch")
    old = list(graph.node)

    def index(name):
        return next(
            i for i, n in enumerate(old) if n.output[0] == "/model.22/" + name + "_output_0"
        )

    # The input graph is checked by digest. Keep the three scale gates
    # and concatenate their regression logits in original anchor order.
    logits = old[index("Concat_3")]
    nodes = old[: index("Concat_3") + 1]

    def const(name, value, dtype=T.INT64):
        shape, values = ([len(value)], value) if isinstance(value, list) else ([], [value])
        graph.initializer.append(h.make_tensor(name, dtype, shape, values))
        return name

    def op(kind, out, *args, **kwargs):
        nodes.append(h.make_node(kind, list(args), [out], **kwargs))
        return out

    # Distribution Focal Loss decodes each anchor separately. Retaining
    # the union across the batch preserves batch shape and every candidate.
    best = op("ReduceMax", "per_anchor", score, axes=[0, 1], keepdims=0)
    keep = op("GreaterOrEqual", "keep", best, const("min_score", FLOOR, T.FLOAT))
    keys = op("NonZero", "keys", keep)
    idx = op("Squeeze", "indices", keys, const("axis0", [0]))
    taken = op("Gather", "selected_logits", logits.output[0], idx, axis=2)
    dfl = old[index("dfl/Reshape") : index("dfl/conv/Conv") + 1]
    dfl[0].input[0] = taken
    dfl[0].input[1] = const("dist_shape", [0, 4, 16, -1])
    nodes.extend(dfl)
    distances = op("Reshape", "distances", dfl[-1].output[0], const("box_shape", [0, 4, -1]))
    nodes.append(
        h.make_node(
            "Split", [distances], [old[index(x)].output[0] for x in ("Slice", "Slice_1")], axis=1
        )
    )

    # Feature map dimensions halve twice. That gives 16:4:1 anchor
    # counts for strides 8, 16 and 32. Recover each retained integer
    # grid position from its row-major index, then add half a cell.
    shape = op("Shape", "score_shape", score)
    count = op("Gather", "count", shape, const("axis2", 2))
    unit = op("Div", "unit", count, const("parts", 21))
    p4 = op("Mul", "p4_start", unit, const("sixteen", 16))
    p5 = op("Mul", "p5_start", unit, const("twenty", 20))
    first = op("Less", "first", idx, p4)
    mid = op("Less", "mid", idx, p5)
    start = op("Where", "start", first, const("zero", 0), op("Where", "tail_start", mid, p4, p5))
    tail_step = op("Where", "tail_step", mid, "sixteen", const("thirty_two", 32))
    step = op("Where", "step", first, const("eight", 8), tail_step)
    feature = next(n.output[0] for n in nodes if n.name == "scale0")
    width = op("Gather", "width", op("Shape", "first_shape", feature), const("axis3", 3))
    cols = op("Div", "cols", op("Mul", "pixels", width, "eight"), step)
    rel = op("Sub", "relative", idx, start)
    x = op("Mod", "x", rel, cols)
    y = op("Div", "y", rel, cols)
    xy = op("Cast", "xy", op("Concat", "coords", x, y, axis=0), to=T.FLOAT)
    centers = op("Add", "centers", xy, const("half", 0.5, T.FLOAT))
    op("Reshape", old[index("Unsqueeze_15")].output[0], centers, const("center_shape", [1, 2, -1]))
    boxes = old[index("Sub") :]
    boxes[-1].input[1] = op("Cast", "strides", step, to=T.FLOAT)
    boxes[-1].output[0] = "selected_boxes"
    nodes.extend(boxes)

    # Restore the original output tensor. Only the below-floor XYWH
    # slots are unspecified, just as in the existing gated model.
    dims = op("Mul", "full_dims", shape, const("channels", [1, 4, 1]))
    zeros = op("ConstantOfShape", "zero_boxes", dims)
    expanded = op("Expand", "expanded", idx, op("Shape", "selected_shape", "selected_boxes"))
    op("ScatterElements", graph.output[0].name, zeros, expanded, "selected_boxes", axis=2)
    del graph.node[:]
    graph.node.extend(nodes)


def gate_head(source: Path, output: Path, *, sparse=False):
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
    if sparse:
        sparse_decode(model)
    onnx.checker.check_model(model)
    data = model.SerializeToString()
    with output.open("xb") as f:
        f.write(data)
    print(sha256(data).hexdigest(), output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--sparse",
        action="store_true",
        help="Skip distance decoding for anchors below the confidence floor",
    )
    args = parser.parse_args()
    gate_head(args.source, args.output, sparse=args.sparse)
