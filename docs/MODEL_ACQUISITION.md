# Model acquisition and provenance

This repository contains no model weights or compiled accelerator artifacts. To reproduce or
extend the work, obtain models from their public sources and respect their licences.

| model | identifier / source | revision (verified in project records) | licence |
|---|---|---|---|
| Cohere Transcribe 2.0 Nano (upstream base) | `CohereLabs/cohere-transcribe-2.0-nano` (https://huggingface.co/CohereLabs/cohere-transcribe-2.0-nano) | `5c711e69110b7a9759876fe2e1ad4d831ab7bdc8` | Apache-2.0 (model card) |
| Cohere Transcribe 2B (comparison) | `CohereLabs/cohere-transcribe-2.0` | revision recorded in historical benchmark records (compare model card for current revision) | see upstream model card |
| Greek Enhanced Nano release | `Petrouil/cohere-transcribe-2.0-nano-greek` (https://huggingface.co/Petrouil/cohere-transcribe-2.0-nano-greek) | v1.1.0 current public release (unchanged weights/ONNX; toolkit 1.2.0); v1.0.0 prior release preserved | Apache-2.0 with notices |
| onnx-melser Cohere Nano ONNX conversion (decoder/cache/tokenizer lineage) | `cstr/cohere-transcribe-2.0-nano-GGUF` (https://huggingface.co/cstr/cohere-transcribe-2.0-nano-GGUF) | `1ea4724e9732ff393f54a14063c70fe1641fd6a6` | Apache-2.0 |

## Historical private research artifacts

Calibrated W8A8/INT8 and rotated W8A8 graphs, LoRA adapters, training caches, optimizer states,
compiled accelerator contexts and board-specific deployment bundles are **not** redistributed.
Aggregate measurements and methodology configurations are included instead. Any future release
of a quantized research graph requires refreshed notices/change statements and verification of
source hashes.

## Public toolkit

`cohere-nano-asr` 1.2.0 (optional inference toolkit) is included in the public model repository
under `inference/`. It is local-directory-only and offline; it never downloads models or variants.
No Qualcomm SDK or accelerator runtime is required for CPU use.

## Verified acquisition commands (explicit download; research repo never downloads)

```python
from huggingface_hub import snapshot_download

# Upstream base model (Apache-2.0; licence card is on the upstream repository)
base = snapshot_download(
    "CohereLabs/cohere-transcribe-2.0-nano",
    revision="5c711e69110b7a9759876fe2e1ad4d831ab7bdc8",
)

# Public Greek Enhanced release (v1.1.0; standard checkpoint or self-contained INT4)
root = snapshot_download(
    "Petrouil/cohere-transcribe-2.0-nano-greek",
    revision="v1.1.0",
)
int4 = snapshot_download(
    "Petrouil/cohere-transcribe-2.0-nano-greek",
    revision="v1.1.0",
    allow_patterns=["onnx/int4/**"],
)
```

The optional inference toolkit wheel/source is under `inference/` in the public model release.
No research-only W8A8 graphs, adapters, compiled contexts or Qualcomm binaries are downloadable
from this research repository.
