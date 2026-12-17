# Numerical findings: QDQ, rotation, thresholds, physical divergence and corrections

Reusable numerical lessons only. Evidence origins are labelled; historical artifacts remain
unchanged and current values follow `docs/EVIDENCE_ERRATA.md`.

## 1. QDQ rounding order matters

ONNX Runtime `QuantizeLinear` computes `q = clip(round(x/s) + zero_point, qmin, qmax)`. A
legacy simulator computed `round(x/s + zero_point)`. With `zero_point = 128`, float32 addition
rounds `x/s` on the coarser ULP grid near magnitude 128, flipping ~5% of near-threshold values.
The corrected order agrees 100% with ORT on boundary-heavy and random values (400k+ values);
`src/quantization/qdq.py` and `tests/test_quantization.py` cover this.

## 2. Orthogonal rotation is exact in float64; float32 is not bit-exact

A normalized Hadamard transform `H` (3 blocks of 256 channels for hidden size 768) satisfies
`H @ H.T = I`. For a linear layer `y = x @ W`, rotating `x' = x @ H.T`, `W' = H @ W` preserves
`y` up to floating-point rounding (~1e-7 relative or better); dense and blockwise FWHT agree to
numerical precision (`src/rotation/hadamard.py`). The rotation itself is not the source of
large quantization error: it changes which coordinates are quantized and spreads outliers, but
cannot remove token-level massive norms.

## 3. Dense quantizer thresholds amplify 1-ULP kernel differences

The 24-block W8A8 graph has many dense quantizers. ONNX Runtime Conv/MatMul/RMSNorm/Softmax
kernels differ from PyTorch kernels by ~1 ULP for a noticeable fraction of elements; near
quantizer thresholds a single code flip can cascade through later blocks. Historical examples:
identical-input local block tests exact on one short row, free-running full-stack PyTorch vs
ORT agreement falling to ~11-19% final codes on longer rows (hidden rel-L2 ~0.27-0.62); one
input-code flip changed 84.5-91.3% of final residual codes in a measured test (conditional on
threshold crossing; later 64-row sweeps show wide spread by interface). Validation loss did
not reliably rank exported recognition WER.

**Consequence:** all reported recognition results come from saved/reloaded ONNX artifacts on the
documented runtime. Simulators are diagnostic/coarse filters, not promotion evidence.

## 4. Attention-mask leakage and current mask closure

Weak attention mask scales in an early configuration dequantized invalid positions to only
about -7, allowing padded tokens to influence outputs. The historical 15.77% invalid-mass
figure belongs to that earlier pre-fix configuration and is not a current claim. The frozen H5
mask sets all 24 mask scales to 0.5 (invalid -64), giving exact padding invariance at zero
runtime cost; mask fixing alone did not generalize on dev200, but its interaction with weight
adaptation yielded H5. Phase 5.17 WP4 instrumented the current frozen graph over 170 fixtures
(32,640 desktop probe rows) and 71 physical block-0 probes: **quantized invalid probability
mass is exactly zero**; float invalid mass is tiny (mean 4.53e-5, max row-mean 1.6166%, max
single query 3.10%). The dominant attention distortion is softmax output encoding clipping
(TV 0.0560 vs natural-8 0.0402; worst single query clip mass 99.995%). Mask M0 retained; no
mask candidate justified.

## 5. Activation outliers and residual massive tokens

Static W8A8 without mitigation collapsed on original-model SwiGLU activations because a few
channels carried extreme outliers. Exact algebraic folding of SwiGLU branches plus high-
percentile clipping reduced simulated error, but activation/residual quantization remained the
bottleneck. Rotation spreads channel outliers (max/median ratio ~80-101x down to ~3-5x), yet
massive token-norm outliers remain: late-block residual interfaces (block 19 spike) dominate
error, and per-tensor scales trade typical-token precision against clipping of rare huge tokens.
Phase 5.17 WP2 emulator (N2) captures block-level arithmetic tendencies (floor-like RMSNorm
rounding, natural-uint8 softmax intermediate, small negative projection bias) as **empirical
approximations**, not documented vendor specifications; E6 reduces whole-encoder MAE only 7.4%
on independent C64 (7.718 -> 7.144 codes) and 10.1% on D42 (8.525 -> 7.664), below the
predeclared 20% usefulness threshold, with no recognition/ranking gain.

## 6. Physical divergence and deterministic corrections

- **Phase 5.14 localization (N-C):** on 42 deterministic fixtures, physical S438 QNN vs desktop
  x86 CPU exact raw-code mean **6.12%**, within-±1 16.8%, MAE **8.52** codes, signed mean
  **-1.56**, centered rel-L2 0.421, restored hidden rel-L2 0.459 (0.337-0.890). Divergence
  begins inside block 1 at `b0_qn1_q` (RMSNorm1 output quantization: floor/truncation-like
  fit exact 59.21%, MAE 0.408, all mismatches -1), with softmax natural-uint8 intermediate
  (99.96% exact local replay), small negative Conv/MatMul bias (-0.04 to -0.06 code), and
  depth compounding to 24 blocks (6.12% exact, MAE 8.525, signed -1.560). Instrumentation
  effect is zero (multi-output boundary equals original single-output context 42/42); exact
  HTP fixed-point kernel is not bit-reproduced (~1.3 MAE residual block-1 emulator).
- **Phase 5.17 G4 (G2):** deterministic initializer-only corrections preserve trained weights,
  rotation, output quantizer and single-partition deployment. G4 folds `+0.04*s_out` into 312
  existing Conv biases and sets 24 softmax natural-uint8 initializers; on 96 physical
  recordings it reduces raw-code MAE vs desktop from **7.757 to 6.721 (-13.4%)**, signed bias
  **-1.594 to -0.487 (-69%)**, hidden rel-L2 0.4295 -> 0.3920, cosine 0.9073 -> 0.9222
  (closer on 91/96). Recognition is unchanged: WER 7.2420% vs frozen physical 7.3024% (Δ
  -0.0604 pp, 95% CI [-0.7857,+0.6386], p=1.0), Greek macro 10.0390% vs 10.1058%, CER 2.7939%
  vs 2.8993%, tokens 62/96, EOS 96/0/0. G2-only and G1 were rejected; G4 is diagnostic only
  and not promoted.
- **Graph optimization levels are not semantically neutral** for QDQ graphs. For the frozen
  cached decoder, ORT_ENABLE_BASIC is canonical; EXTENDED/ALL fuse QDQ into QLinear kernels,
  run faster but change tokens (board screening80 61/80 equal Basic; desktop screening80
  69/80; 1,200-row aggregate pass but Tier B 208 regression and ~20% token drift; physical 272
  Tier A-only pass; Extended optional D2, Basic canonical). For the W8A8 encoder canonical
  evaluation used ORT_DISABLE_ALL.

## 7. Cross-backend and statistical caveats

- **Functional recognition ≠ numerical parity.** Historical physical H5 screening80 WER
  7.9406% vs desktop 7.8115% (+0.129 pp, CI includes 0 in early analysis; canonical Phase 5.14
  CI [-0.7586,+1.0024]) with 80/80 token reproduction, while raw codes diverge materially
  (E4 fails). Phase 5.14 physical matched450 Q-B: complete/safe but non-inferiority margins
  (+0.30 pp pooled / +0.50 pp Greek macro) not established.
- **Invalid ordinary-bootstrap p-values** (Phase 5.14 scoring; early 992/audit192 aggregates)
  are removed from current claims; paired bootstrap CIs are retained and valid paired
  sign-flip randomization p-values (10,000 swaps) are reported separately.
- **Corrected 992 H5 vs KD5:** pooled WER H5 8.3227% vs KD5 8.2648% (KD5-H5 -0.0579 pp, 95%
  CI [-0.3672,+0.2684], valid p=.756); Greek4 macro H5 10.8304% vs KD5 10.9773% (+0.1469 pp,
  CI [-0.3600,+0.6634], p=.569). No robust KD5 gain.
- **Exact tables and evidence map:** `results/tables/`, `results/measurements/`, and
  `docs/EVIDENCE_INDEX.md`.
