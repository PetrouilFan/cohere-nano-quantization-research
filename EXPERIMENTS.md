# Experiments summary (v1.2.0)

- **Historical 96 recordings**: retrospective diagnostic; all 96 in local training/adaptation
  inventory (89/96 `adapt_all`); FP32 parent comparison is historical-96 only. Not independent
  confirmation.
- **Phase 5.23 expanded cohort**: 4,539 recordings (2,053 Greek/2,486 English; 99 metadata clusters;
  71,067 manifest words / 71,062 scoring-normalized words; 36 blocks), four physically executed
  candidates (Frozen, G2, G3, G4; 18,156 outputs). Primary results: WER Frozen 5.9568%, G2 5.7584%,
  G3 6.1158%, G4 5.5839%; valid-frame MAE 6.0846, 6.1868, 5.3950, 5.5124 codes; G4−Frozen −0.3729 pp
  WER [−0.7011, −0.1521]; G4−G3 −0.5319 pp [−1.4220, +0.0086]. Padding excess over proportional
  baseline modest (+4.506 pp G4; +3.653 pp G3); G2 full-tensor positive claim withdrawn.
- **Phase 5.24 physical candidate grid**: 12 configurations (2 Softmax × 6 bias levels; eight new
  compiled/executed, four reused after hash verification) on 2,048 recordings (blocks B000–B015;
  CV688/VF240/LS1120; 99 clusters; 3.82 h; 33,048 normalized words). 128/128 new cells and 16,384
  new outputs verified; 12/12 effective configurations distinct; decoder equivalence 178 paired
  tasks exact + 24 teacher-forced validation tasks exact.
- **Phase 5.24 selection experiment**: frozen protocol, 5 speaker-grouped folds, budgets 8–500,
  1,000 paired draws, 2,000 MC draws, methods S0–S9. Result Outcome B: no reliable
  reference-transcript-free selection proxy; primary S5−S4 at B=128 −0.110 pp [−0.876, +0.176];
  S5−S7 −0.017 pp [−0.780, +0.758]; oracle 5.492% vs best method points ~5.85–5.98%. Decoder-aware
  metrics cost ~30× encoder comparison. Exploratory duration budgets 60/180/600 s and sensitivity
  subsets show no stable advantage.
- **Failure/safeguard analysis**: three intensively analysed historical generation-limit cases;
  two G3 cases explain 363/378 (96.0%) of historical G3−G4 word-edit gap; common 4,536 sensitivity
  and bounded replay/interventions reported; exploratory offline repetition safeguard reduced
  Frozen/G3 WER without new empties but is not deployed or evaluated on new candidates.
Public aggregate outputs are in `results/phase5_24/`; full private evidence is in owner archives.

- **Final paired Softmax analysis (v1.2.0):** paired corrected-minus-original contrasts at six fixed bias levels, complete and failure-excluded cohorts; 20,000 shared dataset-stratified speaker-cluster bootstrap replicates; equal-weight average across levels, exploratory post hoc.
- **Final failure-sensitive rank analysis (v1.2.0):** 12 metrics vs candidate WER across 12 related configurations; full, fixed-exclusion, matched-exclusion, single-failure, single-cluster and dataset exclusion; 20,000 paired bootstrap replicates; all paired change intervals include zero and influence is failure/dataset-sensitive. Exploratory post hoc.
- **Final uncertainty/oracle audit (v1.2.0):** predictive vs mean-over-draw intervals, per-fold and global fixed empirical oracle comparisons with bootstrap recomputation, exact zero-exclusion accounting, CER audit and verified cost accounting.
