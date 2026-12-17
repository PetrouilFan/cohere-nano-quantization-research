"""Small ONNX transformation/audit utilities used in the numerical workflows.

Requires the optional ``onnx`` package (`pip install .[onnx]`). Functions operate on tiny
synthetic models or local graphs; no network access and no model weights are included.
"""
from __future__ import annotations

from collections import Counter


def _require_onnx():
    try:
        import onnx
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError("onnx is required for quantization.onnx_transform") from exc
    return onnx


def build_quantize_linear_model(shape: tuple[int, ...] = (1, 16), *, dtype: str = "uint8",
                                opset: int = 19):
    """Build a tiny QuantizeLinear model with scalar scale and zero point inputs."""
    onnx = _require_onnx()
    from onnx import TensorProto, helper

    if dtype not in ("uint8", "int8"):
        raise ValueError("dtype must be 'uint8' or 'int8'")
    elem = TensorProto.UINT8 if dtype == "uint8" else TensorProto.INT8
    node = helper.make_node("QuantizeLinear", ["x", "scale", "zp"], ["y"])
    graph = helper.make_graph(
        [node], "quantize_linear_fixture",
        [helper.make_tensor_value_info("x", TensorProto.FLOAT, list(shape)),
         helper.make_tensor_value_info("scale", TensorProto.FLOAT, []),
         helper.make_tensor_value_info("zp", elem, [])],
        [helper.make_tensor_value_info("y", elem, list(shape))],
    )
    model = helper.make_model(graph, opset_imports=[helper.make_opsetid("", int(opset))])
    model.ir_version = 9
    return model


def strip_stack_trace_metadata(model):
    """Remove torch/onnx export stack-trace metadata properties containing local build paths.

    Returns (sanitized_model_copy, removed_count). Graph nodes, initializers, attributes and
    tensors are not modified. Useful before redistributing converted ONNX graphs.
    """
    onnx = _require_onnx()
    import copy

    m = copy.deepcopy(model)
    removed = 0

    private_prefixes = ("/" + "home" + "/", "C:" + chr(92), "/" + "tmp" + "/")

    def scrub(proto) -> None:
        nonlocal removed
        for key in list(proto.metadata_props):
            name = key.key.lower()
            val = key.value
            if ("stack_trace" in name or "pkg.torch" in name
                    or any(pref in val for pref in private_prefixes)):
                proto.metadata_props.remove(key)
                removed += 1

    scrub(m)
    scrub(m.graph)
    for node in m.graph.node:
        scrub(node)
    return m, removed


def graph_inventory(model) -> dict:
    """Return op-type counts, input/output names and external-data initializer count."""
    onnx = _require_onnx()
    g = model.graph
    op_counts = Counter(n.op_type for n in g.node)
    external = sum(1 for init in g.initializer
                   if init.data_location == onnx.TensorProto.EXTERNAL)
    return {
        "nodes": len(g.node),
        "initializers": len(g.initializer),
        "external_initializers": external,
        "ops": dict(sorted(op_counts.items())),
        "inputs": [i.name for i in g.input],
        "outputs": [o.name for o in g.output],
        "ir_version": int(model.ir_version),
        "opsets": [(o.domain, int(o.version)) for o in model.opset_import],
    }


def audit_qdq_pairs(model) -> dict:
    """Audit QuantizeLinear/DequantizeLinear counts and scale-initializer sharing."""
    onnx = _require_onnx()
    g = model.graph
    q_nodes = [n for n in g.node if n.op_type == "QuantizeLinear"]
    dq_nodes = [n for n in g.node if n.op_type == "DequantizeLinear"]
    init_names = {i.name for i in g.initializer}
    q_scales = Counter()
    dq_scales = Counter()
    for n in q_nodes:
        if len(n.input) > 1:
            q_scales[n.input[1]] += 1
    for n in dq_nodes:
        if len(n.input) > 1:
            dq_scales[n.input[1]] += 1
    positive_ok = True
    for scale_name in set(q_scales) | set(dq_scales):
        if scale_name in init_names:
            from onnx import numpy_helper
            import numpy as np
            arr = numpy_helper.to_array(next(i for i in g.initializer if i.name == scale_name))
            if arr.size and np.any(arr <= 0):
                positive_ok = False
    return {
        "quantize_linear_nodes": len(q_nodes),
        "dequantize_linear_nodes": len(dq_nodes),
        "scale_initializers_used": sorted(set(q_scales) | set(dq_scales)),
        "quantize_scales_shared_with_other_quantizers": sorted(
            k for k, v in q_scales.items() if v > 1),
        "scales_strictly_positive": positive_ok,
        "paired_node_counts_match": len(q_nodes) == len(dq_nodes),
    }
