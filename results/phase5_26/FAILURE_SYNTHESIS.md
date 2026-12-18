# Rare decoder failures: public-safe synthesis (Phase 5.26)

**Primary cohort:** 2,048 recordings x 12 candidates = 24,576 candidate outputs; complete cohort remains primary. Failure-excluded analyses are sensitivity analyses, not a hypothetical failure-free population.

## Generation-limit frequency and primary influence

- Generation-limit events: **5/24,576 candidate outputs (0.020%)**, on **3/2,048 recordings (0.146%)**: VF-A (`VF-A`: S0_bp04/S0_bp06/S0_bp08), VF-B (`VF-B`: S0_b00/Frozen), VF-C (`VF-C`: S1_bm02). By Softmax family: S0 4/12,288 vs S1 1/12,288.
- The documented common-failure exclusion removes these three recordings from every candidate: N=2,045, reference words 32,986.
- The numerical optimum S0_bp06 and empirical WER best S1_bp06 differ by **123 word edits** on the complete cohort; after common failure exclusion the gap is **5 edits**. One recording (VF-A, `VF-A`) accounts for **113 of the 123 edits (91.9%)**.
- Candidate word-edit changes after exclusion range from 31 to 155 edits; full table in `FAILURE_CANDIDATE_INFLUENCE.csv`.

## Exact historical replay and controlled interventions (existing evidence)

Historical cases (outside the primary 2,048 cohort where noted): VF-A `VF-A` (S0_bp04), VF-B `VF-B` (Frozen), LS-A `LS-A` (S0_bp04; block B025). All **12/12** historical recording x candidate cells replayed exactly from stored physical hidden states with matching token sequences and flags (`matches_stored_decoded=true`). Failing cells hit the 256-token limit after 262 steps; healthy comparators reached EOS in 60-66 tokens. Forcing the healthy exit token broke the loop in all three cases; forcing the failing token into the healthy decoder did not induce failure; swapping encoder memory after the forced token reproduced the healthy sequence when swapping to healthy memory, and reproduced failure in two of three cases when swapping to failing memory. Interpolation was non-monotonic in two of three cases. Full public-safe aggregate intervention table: `FAILURE_INTERVENTIONS.csv`.

**Mechanistic limits:** three historical failure trajectories are too few for a predictive threshold or universal mechanism; first-divergence probability/entropy signals overlap matched controls; interventions are diagnostic counterfactuals from stored hidden states, not new physical executions; raw tokens/transcripts remain private; no attention tensors were saved.
