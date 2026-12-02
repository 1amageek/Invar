# WG15 implementation-model obligations

This is a manually derived model of the current architecture integration eligibility guards. It is separate from the independent requirements model in `Verification/Specifications/ArchitectureTrace`.

| Production owner | Model abstraction | Checked obligation |
|---|---|---|
| `project_report.py`: `trace_observations` | Normalized row checks retain requirement scope, owned/dependency multisets, entry/endpoints, bound current location, runtime line overlap and implementation citations. | `runtimeRequiresResolvedEntry`, `dependencyCannotBecomeOwnership`, `relationshipRequiresDirectionAndImplementation` |
| `project_report.py`: `workflow` | Union of accepted current review observations must cover every indexed subject and every governing requirement ID. | `everyIndexedSubjectCovered`, `missingSubjectPreventsIntegration`, `everyGoverningRequirementObserved` |
| `ProjectArchitectureAssessment.swift`: `complete` and `matches` | Native validation reconciles normalized validated-subject IDs, exact review input references, typed ownership and directed endpoints. | The same eligibility conjunction and coverage obligations |
| `ProjectWorkflowAssessment.swift`: `outcome` | Architecture completeness is required at integration; earlier gates retain their independent assessments. | Scope of the integration eligibility model only |
| `ProjectBackend.swift` sealed-input trace check and native review reference check | A contributing observation file has an exact reference to pre-execution sealed bytes and bound review inputs. | `unsealedTraceCannotContribute` |
| Both review predicates | Workspace and snapshot equality are required before observations contribute. | `staleReviewCannotContribute`, `mismatchedWorkspaceCannotContribute` |

Domains: arbitrary natural-number subject identities, arbitrary finite lists of subjects, reviews and rows, and the recorded boolean results of the concrete guards. Independent reviews may observe the same subject for disjoint requirement scopes; row identity is unique within each review. The model concerns safety, with no bounded-search, liveness or resource claim.

Source-to-model limitation: JSON decoding, string/list normalization, source hashing and byte reads, source-line computation, trusted Explorer inventory capture, unique indexed-entry production, navigation and the semantic correctness of the boolean abstraction are not proved by these Lean theorems. The model check does not establish Source-to-Model Validation. Exact source/model references identify what was inspected; they do not remove that semantic gap. Runtime tests of the concrete paths support their observed scope separately.
