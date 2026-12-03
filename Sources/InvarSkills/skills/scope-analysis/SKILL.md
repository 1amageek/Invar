---
name: scope-analysis
description: Analyze task intent, justified boundaries, technical impact, and actual change evidence. Use before software changes, for read-only investigations, or when checking whether a diff is necessary and sufficient.
---

# Scope Analysis

Provide evidence-backed findings. Do not authorize, implement, revise requirements, or decide task completion.

## Workflow
Select only the phases needed. Reuse valid evidence supplied by the caller; reassess only when inputs or relevant code change.
1. [Intent analysis](references/intent-analysis.md): interpret the task mode, authorized outcome and constraints. Return material requirement ambiguities to the caller for resolution.
2. [Boundary analysis](references/boundary-analysis.md): identify necessary and sufficient candidate changes, exclusions and preserved contracts.
3. [Impact analysis](references/impact-analysis.md): inspect dependencies and affected behavior; refine the candidate boundary.
4. [Change verification](references/change-verification.md): compare actual changes and evidence with the current baseline; check forward and reverse traceability.

For an existing-product audit, start from the scoped routes, subscriptions, effective configuration and persistent effects even when there is no diff. Trace each operation forwards and backwards to its owner and resource. Return the expected subjects and directed operations with exact source anchors, governing requirement candidates, justified exclusions and unresolved behavior. Derive this inventory independently of the current diagram.

For an architecture review, inventory the scoped modules and their component boundaries from the design and package or source tree. Note which responsibilities depend on causal order, durable state or data ownership. Hand this inventory to architecture review so a child absent from the existing diagram still receives a view decision.

## Integration
Use the [shared contract](../scope-management/references/requirements-and-scope.md). Accept a Requirements Baseline or clearly authorized direct request, and a Scope Baseline for actual verification. Return Analysis Findings or Verification Findings. Return unresolved decisions to the caller.

When used independently, report findings without granting permission to edit. If evidence is incomplete, mark unknowns; no invented thresholds, requirements, test results or approvals. Investigation scope is not modification authority. Optimize for necessary and sufficient behavior, not minimum file count.

## Result
Report findings with baseline references, evidence, classification, relevant unknowns and affected contracts. Distinguish proposed checks from checks actually executed.
