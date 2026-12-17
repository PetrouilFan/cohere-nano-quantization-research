"""Feature/mask construction for fixed-bucket Conformer encoder ONNX graphs.

Shapes follow the released frozen contract: 3,500 input feature frames (35 s at 100 fps),
8x subsampling to 438 encoder frames. Two graph layouts appear in the research record:

* ``calibrated``: host-computed float sub-sampling masks plus boolean attention/FFN masks;
* ``rotated``: uint8 quantized runtime masks (attention scale 0.5, zp 128; conv mask 255/128).
"""
from __future__ import annotations

import numpy as np

VALID_GRAPH_MODES = ("rotated", "calibrated")
FRAMES = 3500
SEQ_LEN = 438


def feature_masks(num_frames: int, *, frames: int = FRAMES, seq_len: int = SEQ_LEN) -> dict:
    """Return padding, sub-sampling and valid length metadata for ``num_frames`` features."""
    t = int(num_frames)
    if not 1 <= t <= frames:
        raise ValueError(f"num_frames {t} outside 1..{frames}")
    l1 = (t - 1) // 2 + 1
    l2 = (l1 - 1) // 2 + 1
    l3 = (l2 - 1) // 2 + 1
    if l3 > seq_len:
        raise ValueError(f"valid encoder length {l3} exceeds seq_len {seq_len}")
    attn = np.zeros((frames,), dtype=bool)
    attn[:t] = True
    s1 = np.zeros((1, 1, frames // 2, 1), dtype=np.float32); s1[:, :, :l1] = 1.0
    s2 = np.zeros((1, 1, frames // 4, 1), dtype=np.float32); s2[:, :, :l2] = 1.0
    s3 = np.zeros((1, 1, seq_len, 1), dtype=np.float32); s3[:, :, :l3] = 1.0
    return {
        "num_frames": t,
        "valid_rows": int(l3),
        "input_attention_mask": attn,
        "stage1_mask": s1,
        "stage2_mask": s2,
        "stage3_mask": s3,
        "l1": l1, "l2": l2, "l3": l3,
    }


def build_encoder_feed(features, *, graph_mode: str = "rotated", frames: int = FRAMES,
                       seq_len: int = SEQ_LEN) -> tuple[dict[str, np.ndarray], int]:
    """Pad [T,128] or [1,T,128] processor features and build the graph input feed."""
    if graph_mode not in VALID_GRAPH_MODES:
        raise ValueError(f"graph_mode must be one of {VALID_GRAPH_MODES}")
    f = np.asarray(features, dtype=np.float32)
    if f.ndim == 3:
        if f.shape[0] != 1:
            raise ValueError("batch size must be 1")
        f = f[0]
    if f.ndim != 2 or f.shape[1] != 128:
        raise ValueError(f"features must be [T,128], got {f.shape}")
    t = f.shape[0]
    masks = feature_masks(t, frames=frames, seq_len=seq_len)
    pad = np.zeros((1, frames, 128), dtype=np.float32)
    pad[0, :t] = f
    feed: dict[str, np.ndarray] = {
        "input_features": pad,
        "input.attention_mask": masks["input_attention_mask"][None, :],
        "stage1_mask": masks["stage1_mask"],
        "stage2_mask": masks["stage2_mask"],
        "stage3_mask": masks["stage3_mask"],
    }
    l3 = masks["valid_rows"]
    if graph_mode == "rotated":
        am = np.zeros((1, 1, seq_len, seq_len), dtype=np.uint8)
        am[..., :l3] = 128
        cm = np.full((1, 1, seq_len), 128, dtype=np.uint8)
        cm[..., :l3] = 255
        feed["attn_mask_q"] = am
        feed["conv_mask_q"] = cm
    else:
        feed["attn_valid_mask"] = (np.arange(seq_len) < l3)[None, :]
        feed["ffn_invalid_mask"] = (np.arange(seq_len) >= l3)[None, None, :]
    return feed, int(l3)
