# Padding-aware results summary (public)

Cohort: 96 recordings, 32 B32 / 64 C64, 72 Greek / 24 English, 38 opaque speaker clusters
(25 singletons; largest cluster 15; 9 clusters spanning splits), 1,657 reference words.

| System | Full MAE | Valid MAE | Padded MAE | Hidden rel-L2 (valid) | WER % | CER % | Greek macro WER % |
|---|---:|---:|---:|---:|---:|---:|---:|
| Desktop x86 | 0 | 0 | 0 | 0 | 7.6041 | 2.9942 | 10.2916 |
| Frozen physical | 7.757 | 6.067 | 8.028 | 0.4295 | 7.3024 | 2.8993 | 10.1058 |
| G2 physical | 7.727 | 6.223 | 7.962 | 0.4354 | 7.2420 | 2.8677 | 10.6656 |
| G4 physical | 6.721 | 5.596 | 6.839 | 0.3920 | 7.2420 | 2.7939 | 10.0390 |

Exact frozen->G4 full-tensor MAE decomposition (recording-equal): total reduction 1.03594
codes; valid contribution 0.06018 (5.81%); padded contribution 0.97576 (94.19%). Padded
share is 92.4-99.5% under alternative weightings and leave-one-cluster/dataset/recording
deletions. G4 valid MAE improves on 67/96 and worsens on 29/96; full-tensor MAE improves
on 91/96. G2 decomposes into valid contribution -0.0312 (valid mean worsens 0.155) and
padded contribution +0.0611, sum +0.0299.

G4 vs frozen recognition: pooled WER delta -0.06035 pp; canonical 95% CI
[-0.78569, +0.63858]; high-replication CI [-0.80108, +0.67615]; cluster 95% CI
[-0.870701, +0.842191]; exact sign-flip p = 1.0 (one net word edit; odd total absolute edit
changes 25); 9 improved / 77 tied / 10 regressed; transcripts changed 34/96 (15 with WER
tied). Leave-one-recording pooled delta range [-0.1828, +0.1232] pp; leave-one-cluster
range [-0.3463, +0.2918] pp. Non-significance is not equivalence; 80% MDE about 1.04-1.06
pp recording-level and 1.25-1.27 pp with cluster variability.

The final frozen attention mask yields zero quantized invalid-key probability across
32,640 probe rows and 71 physical block-0 fixtures. Softmax output encoding distortion
(mean TV 0.056, clipped mass 2.54%) is substantially larger and motivates G2.
