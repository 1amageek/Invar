# Project verification execution

## Purpose and Scope

Execute a reviewed whole-project workflow over sealed repository inputs and retain its independently rebuilt acceptance report. Parent: [VerificationBackends](../DESIGN.md).

## Responsibilities and Boundaries

ProjectBackend copies each captured input to an attempt-owned workspace. It runs the declared argv in a bounded isolated process session and checks the configured tool and report-builder digests before and after execution. ProjectCheck resolves the report builder interpreter independently of the workflow. The configured tool digests include that interpreter. The workflow and report builder each receive an attempt-scoped macOS sandbox. Host I/O is limited to installed runtime resources and configured tool files. The workflow writes its private copy. The builder reads that copy and writes validation output in a separate directory. Nested tools must direct their temporary files to the attempt. For Java-based TLA+ checkers the sandbox also grants read access to the configured JDK configuration directory, which Java uses to initialize its security providers.

## Related Designs

| Design | Relationship | Contract Used | Summary | Cautions |
|---|---|---|---|---|
| [VerificationBackends](../DESIGN.md) | parent | BackendContext and evidence | Composition and execution owner | No independent daemon |
| [Provider actions](../../VerificationDaemon/ProviderActions/DESIGN.md) | caller | Original action binding | Admission and confirmation | Explorer owns confirmation |
| [Connection](../../VerificationExplorer/Connection/DESIGN.md) | input | ProjectArchitectureReading | Complete leased files and one subject | Structural graph remains partial |

## Architecture

```text
Sealed files + declared argv -> attempt workspace -> workflow receipts
    -> pinned report builder -> validated report + retained evidence archive
    -> publisher -> original Map subject / report Canvas
```

## Contracts and Invariants

The [workflow contract](../../../Sources/InvarSkills/SPEC.md#project-workflow-gates) adds schema-2 requirement/production inventories, typed checker activities, named obligations, exact source/model bindings and five reviewed gates. The report builder derives gate status and earliest return stage; it cannot promote generation to checking. Native ProjectReportAssessment independently rejects missing claim references, workflow/review records or a verdict inconsistent with evidence. Reviews are hash-bound Agent attestations. Formal claims require checker evidence.

```text
requirements -> specification -> implementation -> correspondence -> integration
    evidence + bound review at each gate -> pass
    missing evidence/review -> incomplete -> dependent gates blocked
    review finding -> owning gate invalidated -> affected review/check repeated
```

A workflow emits one JSON summary naming a repository-relative receipt manifest and the configured report. The pinned Invar report builder independently rebuilds the report from the manifest and validates the complete acceptance inventory and receipt hashes. Input mutation, an omitted receipt inventory, claims with missing receipts, exit/verdict disagreement and output escape fail explicitly. An explicit empty receipt inventory can publish an incomplete report before checker execution. Only exact complete coverage across specification, implementation and validated correspondence can be passed. Incomplete and failed reports remain displayable results.

Architecture declarations are accepted as exact references from the captured workspace, including before production code exists. The requirements and integration reviews bind those declarations. ProjectBackend rejects references to documents created or changed by the workflow in its private attempt. The archive retains the declarations. The integration review owns the comparison with actual implementation and configuration.

## State, Ownership, and Lifecycle

The attempt owns its writable workspace, process journal and report artifact. Scheduler timeout/cancellation kills its owned process session. Recovery uses the existing native-processes journal. The immutable input root and live repository are not modified. A separate project-evidence/1 artifact retains the validated receipt closure, specifications, source inputs and checker logs beyond attempt cleanup. The publisher consumes a project-report/1 JSON artifact and preserves all verdict fields; it does not reinterpret incomplete as success.

The archive also owns all schema-2 review files and their input closures, declared production sources and named-obligation/model references already retained through checker receipts. Old private artifacts are preserved; no legacy successful-report reader is retained in the new assessment contract.

There is no shared mutable stored state or platform conditional in this component. Mutable buffers and CPU accounting belong to one execute invocation. WorkspaceOperations owns lifecycle and applicability in its actor; the existing process-session journal owns child cleanup. The supported execution profile remains macOS 27 arm64; WASM and Embedded execution are not advertised.

## Verification and Change Impact

Tests exercise sandbox denial outside the attempt, real subprocess execution with nontrivial specification/code/correspondence outcomes, failure/timeout, changed inputs, receipt tampering, tool identity, subject binding and publication. UI checks exercise immediate destination, exact report, Back and absence of constant Map controls.

Capture the reviewed architecture baseline before the run. Compare its retained content, specification references and operation source digests with the sealed inputs before publication. The report carries the actual document sections used for extraction and the source location of each acceptance condition.
