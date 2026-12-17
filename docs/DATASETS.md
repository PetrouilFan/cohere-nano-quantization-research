# Datasets and evaluation corpora

No audio, reference transcripts, manifests, calibration data or raw predictions are redistributed
in this repository. Dataset names and licences below are recorded for provenance from the
project's dataset audits. Obtain any corpus directly from its distributor under its own terms.

| corpus | use | documented licence | redistribution in this repo |
|---|---|---|---|
| STOMA | adaptation and test | audio/author annotations CC BY 4.0; third-party prompt texts excluded; test speakers overlap adaptation speakers | none |
| FLEURS (`el_gr`) | adaptation and test | CC BY 4.0 | none |
| Common Voice 17 Greek | adaptation and test | CC0 1.0 | none |
| LibriSpeech (`train-clean-100`, test-clean/test-other) | English replay and evaluation | CC BY 4.0 | none |
| VoxForge Greek | evaluation only | GPL-3.0-or-later per project audits | none; never used for training |
| Speech Accent Archive (11-clip Greek-accented English diagnostic) | evaluation only | CC BY-NC-SA 4.0 | none; never used for training |

Public Hugging Face dataset identifiers referenced by the public model card metadata:
`aangelakis/STOMA`, `google/fleurs`, `mozilla-foundation/common_voice_17_0`,
`openslr/librispeech_asr`. Dataset names do not imply endorsement. Dataset acquisition steps
depend on each distributor's current tooling and terms; no signed URLs or private paths are
included here.

## Contamination / independence caveats

- Historical test sets are reused regression data, not a fresh blind benchmark.
- The upstream Cohere training corpus is unpublished; overlap with FLEURS/Common Voice/
  LibriSpeech/VoxForge/STOMA cannot be excluded at the upstream-pretraining level.
- STOMA shares speakers between adaptation and test audio (in-domain); the no-STOMA Greek mean is
  a cross-domain view, not proof every remaining speaker is unseen.
- FLEURS speaker identity metadata are unreliable and not used as speaker-disjoint guarantees.
- VoxForge is GPL-3.0 evaluation-only; Speech Accent Archive is CC BY-NC-SA evaluation-only.

## Acquiring audio for local evaluation

Users who re-run evaluation must obtain the corpora themselves and keep them outside this
repository under the relevant licences. The local evaluator in the public release accepts a
user-provided JSONL manifest with local audio paths and references; this repository only ships
the evaluation utilities and aggregate records.

## Acquisition starting points (user-side, subject to dataset terms)

The identifiers below are the ones recorded in the public model card metadata / dataset audits;
they are provided as starting points only. Dataset configurations, splits, revisions and access
conditions can change, and some corpora may be gated or require accepting terms. Always read the
dataset card and keep local audio outside this repository.

```python
# Illustrative only: verify split/config names and licence terms on each dataset card.
from datasets import load_dataset

# stoma = load_dataset("aangelakis/STOMA", split="test")
# fleurs = load_dataset("google/fleurs", "el_gr", split="test")
# cv = load_dataset("mozilla-foundation/common_voice_17_0", "el", split="test")
# libri = load_dataset("openslr/librispeech_asr", "clean", split="test")
```

For VoxForge Greek (GPL-3.0-or-later, evaluation only) and the Speech Accent Archive diagnostic
subset (CC BY-NC-SA 4.0, evaluation only), obtain the data from their respective public
distributors under their own terms; no URLs or redistribution permissions are assumed here.
