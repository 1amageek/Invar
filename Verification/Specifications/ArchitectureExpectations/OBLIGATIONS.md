# Independent architecture expectation obligations

Authority: `Sources/InvarSkills/SPEC.md`, Independent architecture expectations, WG16-WG19. The caller's four requested rejection criteria define the requirement intent. Existing WG15 remains the owner of unique same-snapshot typed navigation; these models add an independent completeness/meaning oracle.

| ID | Lean obligations | Required observation |
|---|---|---|
| WG16 | missingBaselineReturnsRequirements, readyRequiresIndependentComparisons, everyExpectedEdgeIsExact, missingExpectedEdgeReturnsRequirements | Existing inputs require a resolved independent baseline; expected directed send edges cannot be omitted. |
| WG17 | wrongOperationAnchorReturnsRequirements, everyExpectedEdgeIsExact | The exact operation/anchor pair must occur in the independently captured index; another operation at an otherwise valid anchor cannot substitute. |
| WG18 | wrongObservedPairReturnsIntegration, readyRequiresIndependentComparisons | Observed subject/requirement pairs equal the independent expectation and belong to the normalized inventory. |
| WG19 | missingSubordinateSpecificationReturnsRequirements, sourceFreeSpecificationUnaffected | The applicable subordinate document/section closure and its complete normalized requirement IDs are present. |

Lean is applicable because these changes define finite relational comparisons and a deterministic return owner. They do not introduce concurrency, schedules or liveness, so no TLA+ obligation is required. Natural numbers abstract exact stable IDs, directed endpoints, operations, anchors, document paths and section selectors. The source index, declared architecture, baseline, selected specification sections and observed pairs are separate inputs. Their capture/review authenticity and exact snapshot/digest binding remain owner assumptions under WG15 and PA02/PA03; the proof does not authenticate a malicious producer or validate the concrete parser.

The generic theorems quantify over arbitrary inputs. Five decidable witness theorems prove that a consistent nonempty baseline can pass and that each of the four requested corruptions produces its required return stage. `sourceFreeSpecificationUnaffected` proves that the new implementation comparisons leave source-free specification possible. Parent workflow owns the observed CLI/MCP/Explorer behavior after implementation.
