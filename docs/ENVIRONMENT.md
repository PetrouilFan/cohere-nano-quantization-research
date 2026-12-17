# Verified environment versions

## Reference desktop used for historical measurements

| component | version / details |
|---|---|
| CPU | AMD Ryzen 7 3700X (8 physical / 16 logical cores) |
| GPU | NVIDIA GeForce GTX 1080 Ti 11 GB (compute capability 6.1) |
| RAM | 31 GB |
| OS | Linux x86_64 |
| Python | 3.12.14 |
| PyTorch | 2.9.1+cu126 |
| Transformers | 5.27.0 |
| ONNX | 1.23.2 |
| ONNX Runtime | 1.32.0 (CPUExecutionProvider; CPU-only for public measurements) |
| NumPy | 2.5.5 |
| tokenizers | 0.23.3 |
| soundfile | 0.14.0 |
| soxr | 1.2.0 |
| matplotlib | 3.11.2 |
| jiwer | 4.0.0 |
| huggingface_hub | 2.6.0 |
| safetensors | 0.8.0 |
| SciPy | 1.18.1 |

## Clean-environment verifications performed during release preparation

1. **Public toolkit 1.2.0** (`cohere-nano-asr` wheel): isolated `uv venv` Python 3.12.14 with
   torch 2.15.0, transformers 5.27.1, onnxruntime 1.32.0, numpy 2.5.5, soundfile 0.14.0,
   soxr 1.2.0; wheel unit tests passed; offline local-directory INT4 transcription succeeded.
2. **Curated research repository**: isolated `uv venv` Python 3.12.14 with numpy 2.5.5,
   onnx 1.23.2, onnxruntime 1.32.0, matplotlib 3.11.2, pytest 9.2.0; installed package tests and
   `experiments/reproduce_qdq_rotation_fixture.py` passed. Exact command record is in
   `REPRODUCIBILITY.md`.

Hardware timing numbers are workstation-specific and are not universal guarantees for other CPUs,
GPUs, runtimes, thread counts or audio distributions. CPU and GPU speed ratios are never mixed.

## Curated research repository (Phase 5.18, 2026-12-17)

- Curated tree verified with Python 3.12.14, NumPy 2.5.5, ONNX 1.23.2, ONNX Runtime 1.32.0
  (CPUExecutionProvider), matplotlib 3.11.2, pytest 9.2.0; `pytest -q` 32 passed; quickstart
  NumPy-only (`examples/quickstart.py`); aggregate verifiers 39 + 70 checks pass.
- Minimal dependency matrix: Level 1 quickstart -> NumPy only; tests -> NumPy + pytest
  (+ ONNX/ONNX Runtime for quantizer-parity tests); Level 2 -> standard library for tables,
  NumPy + matplotlib for figures; Level 3 -> external datasets/model weights/hardware/SDK not
  redistributed (see `../REPRODUCIBILITY.md`).
- No GPU, board, network or private files are required for Levels 1–2.
