# Project verification evidence contract

[invar](../SKILL.md) is the single owner of stage order, pass conditions and return behavior. verify-spec and formal-verification execute their assigned stages. This reference owns the data exchanged with the report builder and native assessment.

## Schema-2 manifest

The target repository owns the manifest, governing specifications, production inputs, models, conditions and reviews. Required fields are schemaVersion=2, title, inventory, productionInputs, requirements and receipts. reviews is an array of exact review references; absence means no reviewed gates. inventory identifies the primary governing source and selected acceptance sections across the scoped documents. Table inventories use first-column IDs. They accept an ID and requirement column, with optional acceptance columns. The requirement text supplies the acceptance condition in a two-column table. Bullet inventories use a declared prefix and one-based position. The extracted IDs must have unique requirement rows. When execution omits a reviewed specification section, retain its available requirements as uncovered and return to the requirements stage. productionInputs is the complete declared production-source inventory, using repository-relative path/SHA-256 references; an empty inventory cannot complete implementation checking. governingDocuments retains additional exact authorities.

Each requirement has three assessments. The field names identify their stages in the manifest and report.

`architectureInputs` records exact path/SHA-256 references for root `ARCHITECTURE.dsl` and any local DSL fragments it uses. Supply the root even when the project has zero production sources. Absent architecture is incomplete at requirements. The verification run checks the references against its sealed inputs. The requirements review binds the architecture design and its validation. The integration review binds those declaration bytes plus production and relevant configuration references and reviews their correspondence. Specification checker receipts remain independently reusable when their requirements and model inputs have not changed.

| Field | Verification stage |
|---|---|
| `specification` | Specification Verification |
| `implementation` | Implementation Model Verification |
| `correspondence` | Source-to-Model Validation |

`claims` names unique receipt claims. Absent claims require an explicit uncovered reason. Requirement IDs, original statements and unmet entries remain in the final report. Grouping or filtering cannot change the inventory or verdict.

## Checker receipts and claims

Every receipt has schemaVersion=2, activity, command argv, executed, exitCode, inputs, outputs and claims. References contain path and sha256; absolute paths, repository escape, duplicate references and changed bytes reject the record. Receipts preserve actual process results and original checker artifacts.

| activity | method | Evidence meaning | Permitted checked phase |
|---|---|---|---|
| specificationCheck | modelCheck / proof | Independently specified TLA+/Lean obligation | specification |
| implementationCheck | modelCheck / proof | Named property checked on production-derived models | implementation |
| correspondenceCheck | translationValidation | Semantic relation of those same sources and models | correspondence |
| modelGeneration | generation | Model-generation observation, including unsupported inputs | Only a non-passed implementation observation |
| regression | test | Supporting test result | No formal phase |

Claims retain id, requirements, domain, outcome, scope and method. A passed formal claim additionally names one or more obligations: exact checked-input path/sha256 plus a nonempty selector for its theorem/property. Its receipt must have executed successfully with nonempty checked inputs and outputs. A successful translation command cannot establish an implementation check. A passed model-check claim includes a nonblank `bounds` string that describes the explored limits. The builder marks a claim with missing bounds `notVerified` and preserves its checker outcome as `reportedOutcome` in the report.

Represent an unavailable required checker as a separate claim in the owning assessment, alongside any successful independent claims. Use the intended checker activity and method, name the missing property or theorem in its reason, and retain its identified inputs. For a checker that never started, record the intended argv, `executed: false`, a null exit code, any actual diagnostic outputs, and a `notVerified` claim. For a started checker, preserve its actual exit code and output and assign the observed non-success outcome. Keep the original obligation until its receipt is replaced by an actual successful check or reviewed out of scope.

Specification domains start specification.; implementation domains start generatedModel. or source.; passed correspondence uses exactly translation.validated. Implementation/correspondence claims also name sourceInputs and modelInputs. Source references must belong to productionInputs and be actual receipt inputs; model references must be actual receipt inputs or outputs and distinct from the sources. For each requirement, correspondence must bind the same source/model sets as implementation checking. Passed implementation claims together cover the full production inventory.

Non-success outcomes are failed, unsupported, unknown, or notVerified. A non-success claim includes a reason or is referenced by an assessment with a reason. The builder includes claim reasons in the assessment detail shown in Explorer. Missing properties or unsupported translation remain incomplete. A failed proof tactic alone is not a counterexample. A real violating witness belongs to the checker evidence. Receipt integrity, activity labels and review attestations do not certify a malicious producer; project workflows and checkers remain host-reviewed trust inputs.

## Stage review records

Each review reference identifies a JSON record with schemaVersion=1, stage, requirements, decision, summary, inputs and findings. Stages are requirements, specification, implementation, correspondence and integration. Decisions are passed, changesRequested or incomplete. Requirements are a nonempty subset of the inventory; overlapping reviews of the same stage/requirement reject aggregation rather than choosing a winner.

inputs binds the exact evidence inspected. All stages include the selected governing specification sources and governingDocuments. Specification includes its relevant checker receipts. Implementation includes productionInputs and its relevant receipts. Correspondence includes productionInputs and both implementation/correspondence receipts. Integration includes productionInputs, every checker receipt and all lower-stage review references. Hash binding makes later edits invalidate the review. Missing basis or review coverage makes the gate incomplete. An empty review input list has incomplete binding.

For the implementation stage, retain the code review's comparison, inspected inputs, coverage, checks, verdict and findings as supporting review evidence. Bind its record and any retained check outputs used for the decision in `inputs`. A blocking defect maps to `changesRequested` and the owning return stage. A material verification gap maps to `incomplete`. A supported review with no blocking findings can contribute to `passed` after the applicable formal assessments and other implementation prerequisites pass. Retain advisories in the supporting review evidence. Reuse the implementation review in integration only while its comparison, reviewed inputs and relevant assumptions still match.

A passed review has no findings. changesRequested has at least one finding containing requirementID, returnTo and reason. The return owner must be the reviewed stage or an earlier stage. A requested revision invalidates that owning gate and blocks its dependent gates. A review is an Agent attestation over recorded inputs. Formal claims require checker receipts.

## Architecture trace coverage

Integration compares the actual Explorer inventory of the captured root DSL with observations made while navigating it. The source authority supplies the workspace, snapshot, declared subjects and directed relationships, resolved runtime entries, owned children and outgoing dependencies. Only recorded containment or declared system membership establishes ownership. A dependency can lead to another runtime without becoming part of its internal structure.

Read the subject IDs from the original project's published report under `metadata.verificationReport.architectureIndex`. If this is the first capture, run the configured project check with an empty observation file, then open its incomplete report in Explorer. Use its workspace and snapshot for the navigation review. Open the final publication from the same snapshot's Models menu, select the reviewed runtime and follow Open source back to the recorded declaration.

Before planning, save the observed trace in a project verification file listed in `project.contracts`. The integration review binds its path and SHA-256 as `architectureTrace` and includes that reference in `inputs`. The sealed file contains `workspaceID`, `snapshotID` and `observations`. Each observation identifies the selected `id`, governing `requirements`, exact `owned` and `dependencies` ID lists and the inspected `location` (repository-relative path, SHA-256 and one-based line). Record the resolved `entryID` for a runtime or the ordered `source` and `target` for a relationship. Bind every cited location to the review inputs. If saving metadata would change the source snapshot, keep the trace in a verification sidecar captured as a contract and outside source indexing. A runner-created observation file cannot establish a passed integration gate. Record boundary evidence for people, external systems and stores. An application with an unresolved entry stays incomplete. Select each object and check containment, dependency direction and the implementation location in the same Explorer snapshot before recording it.

The observed subject/requirement pairs must equal the independently reviewed pairs; overlapping review scopes may attest the same subject for different requirements. The project backend supplies the independently captured index to the runner and validation builder at the read-only JSON file path in `INVAR_ARCHITECTURE_INDEX`. Missing, unsupported, empty or stale projections cannot pass integration. Earlier source-free specification gates remain usable. Retain trace evidence at its navigation and architecture scope independently of formal correspondence.

### Independent architecture baseline

For existing products, capture a JSON sidecar in `project.contracts` before execution. Reference its path and SHA-256 in `manifest.architectureBaseline` and in the inputs of the requirements and integration reviews. Derive expectations independently from the reviewed requirements, production entry points and effective configuration. Use the Explorer index to resolve stable IDs. Review missing operations before recording the observed trace.

The sidecar has `schemaVersion: 1`, `specifications` and `subjects`. Each specification selection holds an exact `source` reference and the `sections` used for acceptance extraction. The manifest's actual selections are `inventory.source`, `inventory.sections` and optional `inventory.documents` (additional selections of the same shape). A root index can use empty sections when a selected child supplies the acceptance inventory. Bind every selected document as a governing input.

Each expected subject has a stable `id` and unique governing `requirements`. A directed relationship also has its ordered `source` and `target`, the `operation` displayed by the index, and `location` with repository-relative path, SHA-256 and one-based line. Establish the anchor by inspecting the actual operation and its effective resource binding. Verify both endpoints of asynchronous delivery using the respective relationship anchors. Name missing in-scope operations during requirements review even when the map has no corresponding edge yet.

At integration select the subject in the same Explorer snapshot, open its linked report, read the governing acceptance condition and its exact specification location, follow the implementation location and inspect the recorded assessment or checker result. An expected association remains labeled until the observed trace validates it. Supporting test results link to the requirements they exercised and retain their scope and outcome independently of the three formal assessments. Compare the observed requirement associations and locations with the sealed expectations.

Retain the per-subject [view choices](../../generate-architecture/references/subject-views.md) and the expected C1 and C2 operations in the architecture review. Bind root `SEQUENCES.dsl`, the review and cited inputs by path and digest. For each required operation and outcome identify the requirement, subject, level, stable view key and decisive message. At integration record the actual walkthrough against the same subject and snapshot. A missing model, uncovered operation, wrong level or incorrect modeled order produces a `changesRequested` finding for the affected requirement with `returnTo: requirements`. A matching view that cannot be opened or whose cited evidence cannot be read on this snapshot leaves integration `incomplete`. The reviewer judges semantic coverage.

## Intent and user acceptance

A requirements review adds an `intent` array. Each entry has `requirementID`, `basis` (`request`, `existingSpecification`, `userDecision` or `pending`), `decision`, `rationale` and `source`. Use a locator to the governing request, specification or user decision as `source`. For `pending`, record the unresolved question as the decision and the differing observable outcomes in the rationale. Use one entry per reviewed SPEC.md ID. Exact specification and review references bind the wording and judgment. The requirements gate needs resolved entries for all covered requirements before it can use a passed review. Preserve historical reviews without intent as incomplete evidence until re-reviewed.

The manifest may reference an explicit user acceptance record as `userAcceptance` using its path and SHA-256. The record contains `schemaVersion: 1`, `decision` (`accepted` or `changesRequested`), `source` (locator to the explicit user response), `summary`, and `integrationReviews` (the exact current integration review references). Save the user decision in an existing evidence directory and capture a snapshot containing it before publication. Carry forward the reviewed technical evidence when its inputs are unchanged. Without a current decision the report displays **Not recorded**. A decision bound to superseded reviews is stale and is omitted. Never infer acceptance from a passed checker, an Agent review, silence, or the original request to implement.

Explorer shows intent, requirements, checked evidence and source bindings on the report Canvas. User acceptance has its own node, with an independent status and a link to the integration review gate.

## Evidence reuse after revisions

Compare the actual evidence closure with the next captured inputs. Include the governing requirement, relevant production files and dependencies, harness or model, configuration, tool and applicable execution assumptions. When the closure or coverage is uncertain, recheck the affected claim. A change outside the closure can preserve the original evidence. Reuse the original bytes and path/digest references, including checker receipts and supporting outputs. Preserve their original execution context in the new review.

Bind new or recomposed stage reviews to all evidence required by the current manifest. An implementation, correspondence or integration review that binds the entire production inventory must be refreshed when that inventory changes. Carry forward its unaffected scoped evidence and update the affected observations and final review decision. The report builder rejects a retained reference with changed bytes. A focused review or a user preview can inform progress. A required check awaiting execution still lacks the evidence needed for a passed stage review.

## Derived report and completion

project_report.py independently validates references, producer activities, named obligations, production/model binding and review basis. It derives the five gates from evidence and accepted reviews. Earlier incomplete gates block later gate passage while preserving their observations. Missing data is incomplete; explicit failed obligations take precedence. The earliest unmet or revision owner is workflow.returnTo.

The standard Canvas document contains metadata.verificationReport with schemaVersion=2, the complete inventory/assessments, normalized evidence and reviews, productionInputs and derived workflow gates. Workflow-gate nodes expose blockers and return owners through the generic Canvas. Native ProjectReportAssessment recomputes claim outcomes, complete coverage, gate progression and the final verdict instead of trusting display labels.

While a user decision is pending, publish the incomplete requirements review over the captured inputs using an explicit empty `receipts` array if no checker has run. Leave the unexecuted phases without claims and record the reason. After the decision, capture the revised specification and publish checker evidence on the new snapshot.

Exit 0 requires every requirement's specification, implementation and validated correspondence assessment, full production coverage and all five current reviewed gates. Exit 5 retains failed obligations. Exit 6 retains an incomplete report and its return stage. Invalid/mutated evidence rejects publication and preserves the prior report. Runtime attempt copies, receipt/review closures and checker logs remain private retained evidence.

## Execution transport

Set `reportBuilderInterpreter` to an absolute launcher path and include its digest and the report script digest in `toolDigests`. If the field is absent, the workflow can reuse its pinned `python3` or `python3.<minor>` executable. Other workflows require an explicit interpreter. If the report script changes, refresh its digest and capture a new plan.

A selected C4 subject owns Verification/Project/invar.json beside its declaration directory. The verification configuration binds the subject, argv, tool digests, governing inputs, report location and operational budget. Explorer enters the destination before availability reads; its confirmed action seals inputs, executes on a private copy and publishes to the original snapshot/subject.

Agent MCP uses invar_plan with that configuration and budget, then invar_run with the returned plan/snapshot/subject. Read the original operation, report and publication to completion. Reopening a report or reconnecting a client reads the original operation.

Use the Explorer Workspace entity as the project subject when starting a new project. Specification Verification uses a reviewed `SPEC.md` and `ARCHITECTURE.dsl` together with captured model/checker inputs. The optional `project.stage` value `greenfieldSpecification` requires a sealed input with no Swift or Rust sources and an empty production inventory in its report. After the independent evidence and specification review pass, integrate those receipts with a new implementation snapshot. The Workspace may show a valid incomplete project report before any production input exists.
