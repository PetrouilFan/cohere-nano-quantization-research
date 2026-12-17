"""QDQ, integer quantization and numerical error helpers."""
from .qdq import (
    quantize_uint8, dequantize_uint8, quantize_int8, dequantize_int8,
    symmetric_weight_scale, quantize_weights_symmetric, dequantize_weights_symmetric,
    qdq_uint8,
)
from .metrics import rel_l2, cosine_similarity, code_agreement_summary, centered_rel_l2
from .matmul_bits import quantize_int4_blocks, dequantize_int4_blocks, pack_int4_codes
try:
    from .onnx_transform import (
        audit_qdq_pairs, build_quantize_linear_model, graph_inventory, strip_stack_trace_metadata,
    )
except Exception:  # optional onnx dependency
    pass

__all__ = [
    "quantize_uint8", "dequantize_uint8", "quantize_int8", "dequantize_int8",
    "symmetric_weight_scale", "quantize_weights_symmetric", "dequantize_weights_symmetric",
    "qdq_uint8", "rel_l2", "cosine_similarity", "code_agreement_summary", "centered_rel_l2",
    "quantize_int4_blocks", "dequantize_int4_blocks", "pack_int4_codes",
]
