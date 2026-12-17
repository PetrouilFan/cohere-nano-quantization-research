# Five-minute CPU-only example

`examples/quickstart.py` runs with **NumPy only** (no audio, weights, SDK, GPU, network or
private files) and uses the deterministic synthetic fixture
`examples/fixtures/quickstart_fixture.json`.

```bash
python examples/quickstart.py
# or from an installed package checkout:
python examples/quickstart.py --output /tmp/quickstart_result.json
```

It checks in a few seconds:

1. ORT-compatible UINT8 QDQ: `round(x/s) + zero_point` then clip, with dequantization;
2. Hadamard rotation equivalence on a linear layer and dense-vs-FWHT hidden restoration;
3. symmetric per-output-channel INT8 weight quantization and merged rank-4 code correction;
4. corpus WER aggregation distinguishing pooled, per-group macro, and Greek-only macro
   (explicitly excluding `ls_clean` English groups);
5. one published aggregate table row from `results/tables/matched450_recognition.csv`.

Expected final line: `Quickstart OK`. For the ONNX Runtime `QuantizeLinear` boundary-parity
test (requires optional `onnx` + `onnxruntime`), run
`python experiments/reproduce_qdq_rotation_fixture.py` and `pytest -q tests`.
