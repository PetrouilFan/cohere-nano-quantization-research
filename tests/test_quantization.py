from __future__ import annotations

import numpy as np
import pytest

from quantization import (
    centered_rel_l2, code_agreement_summary, cosine_similarity, dequantize_int4_blocks,
    dequantize_uint8,
    dequantize_int8, dequantize_weights_symmetric, pack_int4_codes, qdq_uint8,
    quantize_int4_blocks, quantize_int8, quantize_uint8, quantize_weights_symmetric,
    rel_l2,
)


def test_quantize_uint8_clip_and_zero_point():
    x = np.array([-2.0, 0.0, 1.28, 10.0], dtype=np.float32)
    q = quantize_uint8(x, 0.01, 128)
    assert q.dtype == np.uint8
    assert q[0] == 0 and q[2] == 255
    dq = dequantize_uint8(q, 0.01, 128)
    assert np.allclose(dq[0], -1.28, atol=1e-6)


def test_weight_quantization_error_small():
    rng = np.random.default_rng(0)
    w = rng.standard_normal((8, 32)).astype(np.float32)
    codes, scale = quantize_weights_symmetric(w, axis=1)
    assert codes.dtype == np.int8 and codes.shape == w.shape and scale.shape == (8,)
    dq = dequantize_weights_symmetric(codes, scale, axis=1)
    assert rel_l2(dq, w) < 0.01
    assert cosine_similarity(dq, w) > 0.999


def test_per_channel_int8_scales_are_independent():
    w = np.array([[1.0, -1.0], [0.01, -0.02]], dtype=np.float32)
    codes, scale = quantize_weights_symmetric(w, axis=1)
    assert codes[0, 0] == 127
    assert abs(codes[1, 1]) == 127
    assert scale[0] / scale[1] > 10


def test_code_agreement_metrics():
    a = np.array([[128, 130, 127]], dtype=np.uint8)
    b = np.array([[128, 132, 128]], dtype=np.uint8)
    s = code_agreement_summary(a, b)
    assert s["n"] == 3 and s["exact"] == 1
    assert s["within_1_fraction"] == pytest.approx(2 / 3)
    assert s["max_abs_codes"] == 2
    assert centered_rel_l2(a, b) > 0


def test_int4_block_quantization_and_packing():
    rng = np.random.default_rng(1)
    w = rng.standard_normal((4, 70)).astype(np.float32)
    codes, scales = quantize_int4_blocks(w, block_size=32, qmax=7)
    assert codes.dtype == np.int8 and codes.shape == (4, 96)
    assert codes.min() >= -7 and codes.max() <= 7
    assert scales.shape == (4, 3)
    dq = dequantize_int4_blocks(codes, scales, block_size=32, original_last_dim=70)
    assert dq.shape == w.shape
    # 4-bit error is expected to be a few percent but should preserve direction
    assert rel_l2(dq, w) < 0.15
    packed = pack_int4_codes(codes[..., :70])
    assert packed.dtype == np.uint8 and packed.shape[-1] == 35


@pytest.mark.parametrize("dtype_name", ["uint8", "int8"])
def test_qdq_matches_onnxruntime_quantize_linear(dtype_name):
    onnx = pytest.importorskip("onnx")
    ort = pytest.importorskip("onnxruntime")
    from onnx import TensorProto, helper, numpy_helper

    rng = np.random.default_rng(42)
    scale = 0.01
    # include exact half-integer thresholds and values just around them
    k = np.arange(-20, 20, dtype=np.float32)
    near = np.concatenate([(k + 0.5) * scale + eps for eps in (-1e-5, 0.0, 1e-5)]).astype(np.float32)
    rand = rng.uniform(-2.0, 2.0, size=20000).astype(np.float32)
    x = np.concatenate([near, rand])[None, :]  # [1, N]
    if dtype_name == "uint8":
        zp = np.array(128, dtype=np.uint8)
        q_sim = quantize_uint8(x, scale, 128)
        np_dtype, elem = np.uint8, TensorProto.UINT8
    else:
        zp = np.array(0, dtype=np.int8)
        q_sim = quantize_int8(x, scale, 0, axis=1)
        np_dtype, elem = np.int8, TensorProto.INT8
    node = helper.make_node("QuantizeLinear", ["x", "scale", "zp"], ["y"])
    graph = helper.make_graph(
        [node], "ql",
        [helper.make_tensor_value_info("x", TensorProto.FLOAT, x.shape),
         helper.make_tensor_value_info("scale", TensorProto.FLOAT, []),
         helper.make_tensor_value_info("zp", elem, [])],
        [helper.make_tensor_value_info("y", elem, x.shape)],
    )
    model = helper.make_model(graph, opset_imports=[helper.make_opsetid("", 19)])
    model.ir_version = 9
    sess = ort.InferenceSession(model.SerializeToString(),
                                providers=["CPUExecutionProvider"])
    out = sess.run(None, {"x": x, "scale": np.array(scale, dtype=np.float32), "zp": zp})[0]
    assert out.dtype == np_dtype and out.shape == x.shape
    assert np.array_equal(out, q_sim), f"mismatches: {int(np.sum(out != q_sim))}"


def test_onnx_transform_fixture_metadata_and_inventory():
    onnx = pytest.importorskip("onnx")
    from quantization.onnx_transform import (
        audit_qdq_pairs, build_quantize_linear_model, graph_inventory,
        strip_stack_trace_metadata,
    )

    model = build_quantize_linear_model((1, 8), dtype="uint8")
    inv = graph_inventory(model)
    assert inv["nodes"] == 1 and inv["ops"] == {"QuantizeLinear": 1}
    assert inv["inputs"] == ["x", "scale", "zp"] and inv["outputs"] == ["y"]
    audit = audit_qdq_pairs(model)
    assert audit["quantize_linear_nodes"] == 1 and audit["dequantize_linear_nodes"] == 0
    assert audit["paired_node_counts_match"] is False
    # metadata with local build path is removed; benign metadata is preserved
    entry = model.metadata_props.add()
    entry.key = "pkg.torch.onnx.stack_trace"
    entry.value = "export at synthetic/build/export.py"
    keep = model.metadata_props.add()
    keep.key = "author"
    keep.value = "research"
    cleaned, removed = strip_stack_trace_metadata(model)
    assert removed >= 1
    kept = {p.key: p.value for p in cleaned.metadata_props}
    assert "pkg.torch.onnx.stack_trace" not in kept and kept.get("author") == "research"
    assert len(cleaned.graph.node) == len(model.graph.node)
