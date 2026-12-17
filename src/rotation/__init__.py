"""Deterministic Hadamard rotation, FWHT and restoration helpers."""
from .hadamard import (
    dense_hadamard, fwht, fwht_blocks, restore_hidden, restore_hidden_dense,
    rotate_linear_pair, rotation_equivalence_error,
)
__all__ = [
    "dense_hadamard", "fwht", "fwht_blocks", "restore_hidden", "restore_hidden_dense",
    "rotate_linear_pair", "rotation_equivalence_error",
]
