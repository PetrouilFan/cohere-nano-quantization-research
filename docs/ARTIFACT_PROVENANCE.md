# Artifact provenance: historical measurements, staging builds and the final public release

The research repository contains measurements produced over several days before the public
release. Three different kinds of artifact therefore appear in the record. They are kept
separate so that a historical or staging byte count can never be mistaken for the published
v1.1.0 artifact.

| class | what it means | can it be cited as the public v1.1.0 artifact? |
|---|---|---|
| **Original benchmark artifact** | An artifact present for the original public v1.0.0 benchmark measurements. Its bytes may be byte-identical to v1.1.0 (model, tokenizer, ONNX INT4) or may have been superseded by a new toolkit build. | Only if the registry lists the same path/hash as published v1.1.0; for the toolkit 1.1.0 wheel, **no** |
| **Intermediate staging artifact** | A build made during pre-publication staging/review that was replaced before any public release. | **No** — never published, never used for a reported public measurement |
| **Final published artifact** | The exact bytes at immutable Hugging Face revision `6292f6a4e9ab65372546d8f537eeb91dded5f3ad`, tag `v1.1.0` (published 2026-12-17). | **Yes** |

The canonical machine-readable registry is [`results/published_artifacts.json`](../results/published_artifacts.json)
(schema 1.0). `benchmarks/verify_published_artifacts.py` validates it offline by default;
its optional `--remote` mode compares the registry with the live immutable Hugging Face
revision.

## Why the toolkit sizes differ

1. **Original public v1.0.0 toolkit wheel (1.1.0):** 1,983,714 bytes
   (`18acdb1af1ca8c2f211e339e2609eea144b71d486944d9f80e53b2ec14690979`). This is the
   source of the legacy `toolkit_wheel_bytes = 1983714` storage measurement in the original
   public benchmark record and the old `storage.csv` row. It is an historical v1.0.0
   artifact, not a 1.2.0 wheel.
2. **Intermediate staging toolkit 1.2.0 builds (never published):** wheel 2,008,832 bytes
   (`5b7f18cb...613a`) and sdist 2,003,713 bytes (`c20ae28d...3664`), built 2026-12-15.
   They were superseded before publication because they bundled the older 2,609-byte NOTICE
   (`b6d59819...`) rather than the approved 3,660-byte NOTICE (`52e66e9f...`). The frozen
   server staging tree is not the final published artifact. These measurements are retained
   only as provenance in `verified_benchmark_records.json` under
   `artifact_provenance.intermediate_staging_artifacts`; `published: false`.
3. **Final published v1.1.0 toolkit 1.2.0 distributions:** wheel **2,028,460 bytes**
   (`fa122f73cffbb4bace33a623695a0708e917951e51ffca97da5ee53b8d3df87d`) and sdist
   **2,020,458 bytes** (`fbc782462830d92019491dd703fce58a7d70e7fdf88b27c2b610ce0d845d7921`).
   They contain the approved NOTICE/LICENSE; rebuilding the wheel from the published sdist
   gives the same 2,028,460-byte wheel. They were built after the historical benchmark
   measurements and were verified for toolkit installation/examples and clean-environment
   execution; they are not the source of the historical WER/timing numbers.

## Model and ONNX artifacts

`model.safetensors` (912,085,110 bytes,
`4c7cbf02...d0f4bf`), the standard tokenizer/processor/configuration files, and the ONNX
INT4 encoder/decoder/cache graphs plus external-data blobs are byte-identical between the
original public v1.0.0 baseline and final v1.1.0 (the LFS pointers at tag `v1.0.0` carry the
same SHA-256 OIDs). The model release changed documentation and toolkit packaging, not
weights, tokenizers, processor configuration, ONNX graphs or external data. The ONNX INT4
paths are therefore both original benchmark artifacts and final published artifacts; the
registry records that relationship explicitly.

## Measurement mapping

`results/published_artifacts.json` records, for every listed artifact, its role, public
relative path, byte size, full SHA-256, immutable revision, public download URL, relationship
to historical benchmark artifacts, and whether it was directly used for a reported
measurement. `results/measurements/verified_benchmark_records.json` uses an explicit
`artifact_provenance` block and no longer has a key named `v1_1_artifacts` or an ambiguous
`storage.toolkit_wheel_bytes`. `benchmarks/build_tables.py` generates `results/tables/storage.csv`
from those two records, emitting separate rows for the historical benchmark wheel, the
unpublished staging builds and the final published distributions.
