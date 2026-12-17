"""Reference knowledge-distillation/auxiliary loss functions (numpy implementation)."""
from .losses import (
    log_softmax, kl_divergence_temperature, hidden_mse, cosine_loss,
    cross_entropy_from_logits, combined_distillation_loss,
)
__all__ = [
    "log_softmax", "kl_divergence_temperature", "hidden_mse", "cosine_loss",
    "cross_entropy_from_logits", "combined_distillation_loss",
]
