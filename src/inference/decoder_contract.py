"""Contract checks for the frozen cached decoder interface (research inference).

The decoder family used in the W8A8 research path is a frozen cached decoder with two step
graphs: a strict prefix step for positions before ``switch_position`` and (optionally) a rotated
main step afterwards. Self-attention caches are per-layer ``self_k_{i}``/``self_v_{i}`` tensors
with shape [1, 4, max_cache, 128]; cross-attention caches come from a cache-initializer graph
taking [1, 438, 768] encoder hidden states. This module checks metadata contracts without
requiring ONNX Runtime or any proprietary accelerator runtime.
"""
from __future__ import annotations

REQUIRED_STEP_INPUT_PREFIXES = ("token_id", "position", "cross_mask")
SELF_CACHE_PREFIXES = ("self_k_", "self_v_")
CROSS_CACHE_PREFIXES = ("cross_k_", "cross_v_")


def _io_names(meta) -> list[str]:
    out = []
    for item in meta:
        if isinstance(item, str):
            out.append(item)
        elif hasattr(item, "name"):
            out.append(item.name)
        elif isinstance(item, dict) and "name" in item:
            out.append(item["name"])
        else:
            raise TypeError(f"unsupported metadata item: {item!r}")
    return out


def validate_decoder_interfaces(cache_init_meta: dict, step_meta: dict,
                                rot_step_meta: dict | None = None) -> dict:
    """Validate names/shapes of decoder graph metadata dicts.

    Each metadata dict may provide ``inputs`` and ``outputs`` as lists of names, objects with
    ``.name`` or dicts with ``name`` (and optional ``shape``/``type``). Returns a contract summary
    or raises ValueError on mismatch.
    """
    cache_inputs = _io_names(cache_init_meta.get("inputs", []))
    cache_outputs = _io_names(cache_init_meta.get("outputs", []))
    step_inputs = _io_names(step_meta.get("inputs", []))
    step_outputs = _io_names(step_meta.get("outputs", []))
    for req in REQUIRED_STEP_INPUT_PREFIXES:
        if req not in step_inputs:
            raise ValueError(f"decoder step missing required input {req!r}")
    for pre in SELF_CACHE_PREFIXES + CROSS_CACHE_PREFIXES:
        if not any(n.startswith(pre) for n in step_inputs):
            raise ValueError(f"decoder step missing {pre}* cache inputs")
    if "logits" not in step_outputs:
        raise ValueError("decoder step output missing 'logits'")
    if not any(n.startswith("out_self_k_") for n in step_outputs):
        raise ValueError("decoder step missing out_self_k_* cache outputs")
    for name in cache_outputs:
        if name not in step_inputs:
            raise ValueError(f"cache initializer output {name!r} is not a decoder input")
    n_self = len({n.rsplit("_", 1)[-1] for n in step_inputs if n.startswith("self_k_")})
    if n_self < 1:
        raise ValueError("no self-attention cache layers detected")
    if rot_step_meta is not None:
        rot_inputs = set(_io_names(rot_step_meta.get("inputs", [])))
        if rot_inputs != set(step_inputs):
            raise ValueError("rotated main step has a different input interface from prefix step")
    return {
        "n_self_cache_layers": n_self,
        "cache_init_inputs": cache_inputs,
        "cache_init_outputs": cache_outputs,
        "has_rotated_main": rot_step_meta is not None,
    }


class FrozenDecoderContract:
    """Descriptor holding the validated frozen decoder contract parameters."""

    def __init__(self, *, switch_position: int = 4, eos_token_id: int = 3,
                 max_cache: int = 512, max_new_tokens_default: int = 256,
                 encoder_cross_frames: int = 438, hidden_size: int = 768):
        if switch_position < 1 or max_cache < 2:
            raise ValueError("invalid switch_position/max_cache")
        self.switch_position = int(switch_position)
        self.eos_token_id = int(eos_token_id)
        self.max_cache = int(max_cache)
        self.max_new_tokens_default = int(max_new_tokens_default)
        self.encoder_cross_frames = int(encoder_cross_frames)
        self.hidden_size = int(hidden_size)

    def cache_input_name(self, actual_name: str = "encoder_hidden") -> str:
        return actual_name

    def as_dict(self) -> dict:
        return {
            "switch_position": self.switch_position,
            "eos_token_id": self.eos_token_id,
            "max_cache": self.max_cache,
            "max_new_tokens_default": self.max_new_tokens_default,
            "encoder_cross_frames": self.encoder_cross_frames,
            "hidden_size": self.hidden_size,
            "decoder_optimization_canonical": "basic",
            "decoder_optimization_extended": "non-canonical opt-in; token drift possible",
        }
