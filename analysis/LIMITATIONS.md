# Limitations of the secondary analysis

1. **Retrospective, exploratory and not preregistered.** All new analyses were designed after
   seeing the existing records; no p-values are confirmatory and no equivalence margins were
   pre-specified. The only previously fixed comparison (G4 canonical paired evaluation) was
   reproduced from stored code/data, not newly powered.
2. **Existing data only.** No new audio, inference, model training, quantization, physical
   hardware experiment or external replication was performed. Results cannot establish
   generalization to new checkpoints, languages, datasets or accelerators.
3. **Sample size and dependence.** n=96 recordings from 38 speaker clusters, with some speakers
   shared across splits; the canonical recording-level CI understates uncertainty if speaker
   clustering dominates, and cluster-bootstrap intervals are wider (ΔWER CI [-0.871,+0.842] pp
   vs [-0.786,+0.639] pp). Sparse subgroup counts make language/split/duration comparisons
   descriptive only. Leave-one-out changes the pooled ΔWER sign, showing sensitivity to single
   recordings.
4. **Reuse and selection.** The 96-recording cohort reuses evaluation/adaptation inventory and
   the 64-clip extension is not fully independent of earlier fixture pools. System/candidate
   histories differ and were not randomly assigned; candidate-level comparisons have n=3
   physical systems and cannot support rank-correlation inference.
5. **Outcome distributions.** Per-recording WER is zero-inflated (54/96 exact zero word edits)
   and discrete; small denominators produce extreme percentages; raw MAE is averaged over
   padded frames (padding fraction 0.35–0.94), so full-padded and valid-frame metrics differ.
   These features make correlation estimates noisy and sensitive to adjustment/suppression.
6. **Metric validity.** MAE, signed bias, centered relative L2, hidden relative L2 and exact-code
   agreement measure different aspects of numerical fidelity; none is task loss or mathematical
   ground truth. Desktop x86 ONNX Runtime is a reference implementation, not truth, and it
   actually has higher aggregate WER than the physical candidates on the 96 clips.
7. **Intervention scope.** G4 is a deterministic arithmetic correction; it changed 34/96
   transcripts and improved raw MAE on 91/96 clips, but the WER CI is compatible with both
   modest benefit and harm. The 5 numerically worsened clips are few; no causal mechanism is
   proven. No claim is made that G4 is generally beneficial or harmful.
8. **Cross-runtime attribution.** Matched 96 recordings isolate the encoder numerical path well,
   but historical matched450 full-pipeline comparisons confound frontend torch/transformers
   versions and input features; operator data are sparse (7 block-1 fixtures, 19/40 contexts
   skipped). Emulator modes approximate behavior empirically, not vendor specifications.
9. **Task/domain caveats.** Historical benchmarks reuse cohorts; STOMA is in-domain with
   speaker overlap; English data are limited and show different behavior; long-form memory peaks
   (~2.0–2.1 GB GPU allocated) and long-form audio are desktop-constructed scope, not native
   streaming/field validation. The board 180-minute workload is prerecorded loopback prototype
   validation with a client language-hint caveat, not live-microphone/unrestricted production.
10. **Privacy and release boundaries.** Raw audio/transcripts, speaker identifiers, private
    Qualcomm SDK/board artifacts and private reliability evidence are withheld. Published
    sanitized derivatives support aggregate reproduction (Level 2) but not full physical
    experiment reconstruction (Level 3).
11. **Multiple analyses.** Several numerical metrics and two recognition outcomes were explored;
    no family-wise correction is claimed because estimates are descriptive and CIs are wide.
    Exploratory findings (e.g., G2 hidden rel-L2 cluster CI above zero; partial Spearman
    suppression) must not be promoted as established effects without independent replication.
