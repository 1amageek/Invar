# Execute and confirm a project report in Explorer

## Bind the run

1. In Explorer, identify the workspace, indexed snapshot and exact entity for the reviewed subject. Use the selected system or container for an existing product and the Workspace entity for a source-free specification. Match the entity to the reviewed configuration's `project.subjectID`.
2. Use the subject's **Verify project** action or call `invar_plan` with the reviewed configuration and a stable request key. Match the MCP launch budget to the configuration. Poll the original planning operation and inspect `invar_plan_info` to confirm the workspace, captured snapshot, contract and scope.
3. Submit `invar_run` with `planID`, `snapshotID`, `entityID` and a separate stable request key. Supply the snapshot and entity explicitly, even when the configuration has a subject ID. The configuration selects the checker subject, and the run request supplies the publication binding. If the installed CLI run command lacks those inputs, submit through the target workspace's stdio MCP session or the subject's Explorer action.
4. Read the original `invar_operation` to completion. Use its run ID for `invar_report` and its operation ID for `invar_publication`. Reconcile an accepted request after a client disconnect. Preserve the operation, run, evidence and publication identifiers.

## Open the published report

1. Confirm publication is `committed`. Compare the original run and published binding using workspace, snapshot, subject and evidence identity. Check publication completeness and the technical verdict separately. A committed report can still describe an incomplete or failed workflow.
2. Open the same subject on the original snapshot. Look for its **Verification reports** or **Published evidence**. If the report is absent there, use **More actions → Extensions** and locate the Invar publication by the original run or operation and snapshot. Select the matching project report by its evidence ID and use **Open in Canvas**. This opens the published contribution as a Canvas session. Return to the subject and open that report from its verification list.
3. Verify the displayed requirement inventory, gates and verdict against the retained report. Follow a requirement to its recorded checker evidence and applicable implementation source. When a requirement uses multiple checkers, follow each planned obligation to its own displayed evidence or non-success reason and compare it with the original receipt. Record the subject, snapshot, run and publication identities and the report's display location. If the binding or display remains unavailable, record the retained verdict and the exact publication or display gap.

## Resolve failures at their owner

| Observed result | Action |
|---|---|
| The captured configuration or tools differ, or planning reports `INPUT_CHANGED_DURING_ANALYSIS` | Save and stabilize the reviewed files. Confirm Explorer has indexed the revised snapshot. Compare the named path, tool identities and launch budget with the plan and capture a new plan for the revised inputs. Keep the accepted original operations available for reconciliation. |
| A checker cannot run or a process reaches a deadline | Identify the failing command and whether the limit was in the checker, runner or Invar budget. Verify absolute launcher, dependency, SDK and checker paths against actual execution. Compare work performed, measured wall and CPU time, and applicable limits. Correct the prerequisite or the diagnosed budget and retry the affected check. |
| The implementation is outside the translation profile | Retain the diagnostic. Follow the implementation stage skill for a reviewed model of the supported behavior and record its exact source, obligations and bounds. Exercise relevant normal product paths with isolated inputs. Retain runtime results at their own scope and establish correspondence separately. |
| The checker succeeds and the workflow stays `incomplete` | Read `workflow.returnTo` and the gate reasons. Check named obligations, uncovered production inputs, missing correspondence and stale or missing reviews. Refresh the affected review against current inputs and rebuild the report. Reuse original receipts whose inputs and assumptions still match. |
| Publication is pending or the report is unavailable in the subject | Check the original publication, the selected snapshot and the published subject. Open the matching contribution from Extensions if it has the correct binding. If the accepted request originated at workspace scope and a subject-bound publication is required, submit a subject-bound run for the reviewed snapshot. Preserve the original result as evidence of its own scope. |
