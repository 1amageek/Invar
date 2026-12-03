# WG16-WG19 implementation routing scope

Specification gate: Invar run `BCCBAFBE-6D41-43C8-8281-15F7DBA668B0`, snapshot `A8F9D20E-1C2F-40CC-8B35-9B7794AFD766`; requirements and specification passed. The independent requirement model remains under `Verification/Specifications/ArchitectureExpectations`.

| Requirement | Concrete production decision | Model obligation |
|---|---|---|
| WG16 | Compare a sealed independent baseline with declared expected subjects/producer edges before integration. Missing baseline or send edge returns to requirements. | absentBaselineReturnsRequirements, absentEdgeReturnsRequirements |
| WG17 | Compare expected operation, ordered endpoints and exact source anchor; a different valid line in the same file is insufficient. | wrongOperationReturnsRequirements |
| WG18 | Compare the observed subject/requirement pair set with independent expected pairs; matching separate unions cannot substitute. | wrongPairReturnsIntegration, readyRequiresExactIndependentPairs, swappedWitness |
| WG19 | Compare selected document/acceptance sections with the independent closure and preserve known omitted requirements. | absentSpecificationReturnsRequirements |

`Routing.lean` is a manually derived model of the requirement-first classifier; it does not replace the independent specification model. Its executable `project` is the exact function checked by the named theorems and used for the finite comparison.

The planned finite domain is 256 vectors: two expected directed relationships associated with two requirements, all 16 observed pair subsets, and every combination of baseline present, producer edge present, operation anchor correct and subordinate specification selected. Other stage receipts, review binding, immutable snapshot/location validity and parsing are held valid. Expected counts are requirements=240, integration=15 and ready=1. The wrong-operation projection uses another existing line in the same file/digest. A missing document is also removed from the runner's own requirement rows/claims so that only the independent completeness baseline can detect it.

The comparison executes the actual Python builder and the unmodified native report assessment. Native exceptions are a distinct invalid result, never collapsed into an expected owner. Claims are limited to the first return owner in these concrete reviewed shapes, not arbitrary parser, filesystem, UI or multi-review equivalence. Final source/tool identities and native preparation will be sealed after implementation review settles.
