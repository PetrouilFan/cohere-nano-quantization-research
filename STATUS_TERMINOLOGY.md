# Deployment status terminology (revised copy — supersedes ambiguous DEP3/DEP4 wording)

Historical overnight reports and earlier manuscript text used **DEP3** for the strict
numerical-parity validator failure, while also calling recognition-level functional
deployment **DEP4 (recognition-level only)**. Those labels mixed two different questions and
appeared inconsistent across manuscript, deployment docs, board manifest and repository.
The revised manuscript/research copy uses explicit evidence categories:

| Category | Definition | Historical / Phase 5.12 | Phase 5.14 physical evidence |
|---|---|---|---|
| **E1 Host compilation** | Target-specific context compiles fallback-free (single EPContext partition) | Pass | Re-verified preflight 121/121 |
| **E2 Physical execution** | Graph executes on physical Q6A-class SoC Hexagon v68 HTP with deterministic outputs/EOS | Pass (Phase 5.12) | Pass (new physical runs) |
| **E3 Recognition-level functionality** | Task-level transcripts comparable on a defined cohort (not numerical equality) | Qualified (screening_80, n=80 single session) | Qualified/verified per cohort (see manuscript/report) |
| **E4 Strict numerical equivalence** | Code/hidden equivalence to CPU QDQ reference | **Fail**; strict `validate.py` reports **DEP3** (hidden rel L2 ~0.45 on tested row) | **Fail** (localization continues) |
| **E5 Production readiness** | Production SLA, sustained thermal/operational certification | **Not claimed** | **Not claimed** (CPU decoder bottleneck; 88 °C stop; non-blind cohorts) |

**Reading old text:** "DEP4 recognition-level only" = **E3 qualified**, never numerical
equivalence or production readiness. "validator reports DEP3" = **E4 strict numerical
equivalence FAIL**. No DEP5 is claimed. Historical measurement JSON files are preserved
unmodified; this document resolves terminology only.
