# WG15 specification obligations

Authority: `Sources/InvarSkills/SPEC.md`, WG15. Requirements-derived models do not establish behavior of the report builder, source index, or Explorer.

| Checker | Named obligation | Contract |
|---|---|---|
| TLC | NoUncoveredIntegration | Every runtime, boundary and relationship has valid reviewed evidence before integration passes. Missing, ambiguous, stale and misclassified evidence are distinct initial states. |
| TLC | NoPlannedIntegration | Planned source-free specifications can advance separately but cannot pass integration. |
| TLC | CurrentReviewOnly | A new snapshot invalidates the earlier review. |
| Lean | everyDeclaredItemCovered | Quantify coverage over every declared item, including relationships. |
| Lean | staleBindingCannotPass | A different snapshot prevents integration success. |
| Lean | runtimeEntryMustBeUnique | An implemented runtime needs a matching typed entry and exactly one indexed match. |
| Lean | dependencyCannotMasqueradeAsOwnership | An outgoing dependency cannot be reviewed as owned containment. |
| Lean | sourceFreeCannotPassIntegration | Specification-only completion cannot become implementation completion. |

TLC bounds: three items representing implemented runtime, evidenced boundary and directed relationship; five evidence statuses per item; all review subsets; two snapshots; implementation absent/present. No fairness or pruning. Deadlock checking is disabled because completed gates may terminate. No liveness claim is made. Every initial evidence combination is explored independently of the acceptance predicate.

Vacuity checks must find reachable specification and integration passes by checking the deliberately false NeverSpecificationPass and NeverIntegrationPass invariants. A mutant that removes IntegrationPass coverage checks must violate NoUncoveredIntegration.

Lean domains are arbitrary natural-number identifiers and snapshots. The evidence booleans abstract truthful owner observations: these proofs do not authenticate a producer or prove that navigation was actually observed. Source-level behavior and concrete navigation remain post-implementation integration obligations. Boundary evidence and source digest observations must come from the responsible owner.
