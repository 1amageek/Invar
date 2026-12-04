---
name: invar
description: Use Invar to analyze the architecture of a new or existing project, develop a product or behavior change, or verify a product. Start with the requirements, even in an empty workspace.
---

# Develop and verify with Invar

Verify that the product behaves as required. Own the workflow from the requirements baseline through the product evidence and final verdict. AGENTS.md owns global development rules. This skill owns the verification stages. Read the [manifest and evidence contract](references/project-verification.md) before producing or aggregating records.

If the user only selected the skill, acknowledge that the workflow is loaded and wait for the project request before changing workspace state.

## Use skills at the owning stage

Read the relevant skill when its result is needed. Resolve a relative skill link against the current MCP resource and read the destination through `resources/read`. If operating from the bundled files, resolve links in that same bundle. Give the specialist the scoped request, governing inputs, and applicable evidence. Use its output to make the stage decision and resolve findings at their owning stage.

| Skill | When to use it | What the workflow receives |
|---|---|---|
| [use-invar](../use-invar/SKILL.md) | When confirming the workspace, preparing check inputs or tools, or aligning Explorer with the chosen snapshot | Verified workspace identity, ready inputs and tools, and unresolved prerequisites |
| [requirements-engineering](../requirements-engineering/SKILL.md) | When requirements are missing, have changed, or leave an acceptance decision unresolved | A requirements baseline and decisions that still need review |
| [scope-analysis](../scope-analysis/SKILL.md) | When a scope or impact decision needs evidence | Findings on affected contracts, production paths, and relevant checks |
| [scope-management](../scope-management/SKILL.md) | When establishing or revisiting the authorized boundary of changes | A scope baseline and decisions needed before expanding work |
| [generate-architecture](../generate-architecture/SKILL.md) | When designing or reviewing how users explore the system, its modules and components | Reviewed declarations, source bindings, per-subject reader questions, view choices and required scenarios |
| [generate-sequences](../generate-sequences/SKILL.md) | Every new-project and existing-project analysis, including architecture-only work | Root `SEQUENCES.dsl` with requirement-linked C1 and C2 scenarios, operation coverage and evidence gaps |
| [verify-spec](../verify-spec/SKILL.md) | When defining and checking independent specification obligations | Named obligations, checker receipts, and uncovered conditions for the specification gate |
| [code-review](../code-review/SKILL.md) | When reviewing production behavior after applicable structural checks and tests | Findings and evidence tied to the exact implementation inputs |
| [formal-verification](../formal-verification/SKILL.md) | When checking production-derived models or their correspondence to source | Checker receipts, exact input bindings, and any unresolved correspondence |

## Choose the starting path

Resolve the requested product and inspect the target for production entry points. Choose the path before planning checks or creating their configuration.

| Starting point | First work | Verification sequence |
|---|---|---|
| Existing product | Compare the governing requirements with actual entry points, behavior, and current evidence. Resolve material gaps in expected behavior with the user. Use the captured production snapshot for the audit. | Review the acceptance conditions and necessary evidence, prepare missing inputs, then exercise the applicable product paths and collect the formal and runtime evidence. |
| No production implementation | Start with the user's intended outcomes, including when the repository does not exist yet. Establish requirements, acceptance conditions, and architecture. Create an empty target workspace when needed. | Verify the specification independently of production code. For authorized development, implement after the specification gate passes, then exercise the implemented product against the same acceptance conditions. |

## Open the workspace in Explorer

Resolve the target workspace from the requested project and use cwd when it belongs to that project. For a new project, create the empty workspace and initialize its repository when needed. Before submitting any MCP workspace operation, confirm the target binding through [Use Invar](../use-invar/SKILL.md#confirm-the-target-workspace). In Codex, open Architecture Explorer in the current chat’s in-app browser before planning or verifying. Run `invar --workspace <workspace-root> --codex-browser` using the same Invar installation as the MCP server. Use the in-app browser control to open the one-time local URL printed by the command in the current chat. Reuse a working Explorer tab already open for that workspace. Confirm the displayed workspace path and that the architecture diagram has rendered before planning or running verification. Use the C4 Map when available, or the recorded Modules graph for a workspace with indexed source. For other hosts, open Explorer through their supported browser route.

If a new workspace has neither an architecture declaration nor indexed source, open it in Explorer and establish the requirements and architecture below, then return to Explorer and confirm the diagram before verification. If the view fails to load, use the [connection recovery](../use-invar/SKILL.md#confirm-the-target-workspace) and report any remaining display blocker.

## Establish and review the requirements and architecture

Read applicable `SPEC.md` and `DESIGN.md` from cwd upward to the project root and inspect its root `ARCHITECTURE.dsl`. Fill gaps in the governing contracts before starting verification or changing production code in either a new or an existing project.

Use [use-invar](../use-invar/SKILL.md#prepare-project-verification-inputs) to inventory the workspace and identify inputs missing for the requested stage.

1. Establish the requirements baseline. Use [requirements-engineering](../requirements-engineering/SKILL.md) for missing, changed or ambiguous requirements. Reuse current authorized requirements when clear. When a decision needs technical evidence, obtain [scope-analysis](../scope-analysis/SKILL.md) findings and return those to the requirements review. Preserve the existing authority and requirement IDs. Bind the chosen behavior, rationale and source of authority to each governing SPEC.md ID in the requirements review. Keep affected work at requirements while an unresolved choice changes its acceptance result. If Explorer needs a root `SPEC.md` to show an existing specification elsewhere, create a root index that preserves that authority.
2. Before making implementation or architecture changes, use [scope-analysis](../scope-analysis/SKILL.md) to assess the authorized requirements against the affected code, contracts and tests. Pass its findings and the requirements baseline to [scope-management](../scope-management/SKILL.md) to establish the authorized work boundary. Reuse the same baseline and requirement IDs in subsequent reviews.

For an existing product, run scope-analysis from the real entry points even when auditing without a diff. Before verification, reconcile its expected operations with the requirements and architecture owners and capture the [independent architecture baseline](references/project-verification.md#independent-architecture-baseline). Route a missing specification section to requirements-engineering and a missing or misbound operation to generate-architecture, both at requirements. Return an incorrect observed requirement-to-subject pairing to integration.

As soon as the governing `SPEC.md` is complete and saved, open **Specification** from the Workspace in the same Explorer session and confirm that it shows the saved requirements. Do this in the requirements stage, before Specification Verification and production implementation. Explorer can display the specification in a workspace that has yet to add source code or a C4 model. Record any startup or specification display failure in the requirements review.

Use [generate-architecture](../generate-architecture/SKILL.md) to create a missing root `ARCHITECTURE.dsl` or review the existing model. Start from the decisions a reader needs to make for every in-scope module and component. Reconcile the resulting view choices with the architecture, source inventory and governing requirements. Preserve reviewed identities.

On both starting paths, invoke [generate-sequences](../generate-sequences/SKILL.md) during requirements and architecture review. A project analysis includes authoring its sequence diagrams. Create the root `SEQUENCES.dsl` if absent. If present, reconcile it with the independently inventoried C1 and C2 operations and fill gaps while preserving current views. For an explicitly read-only request, respect the write boundary and report uncovered operations as incomplete.

Before passing requirements, match each expected operation and material outcome to a scenario at its own level and a decisive message. Bind the review to the saved sequence model and its governing inputs. Return missing participants or relationships to architecture design, then resume sequence authoring. If an evidence or intent gap prevents a truthful diagram, complete the supported scenarios and keep the affected review open.

## Decide what establishes product correctness

For each in-scope acceptance condition, record its ID, the expected observable result, the actual or planned product entry point, and the check and evidence needed to support it. Identify material success, failure, and boundary cases. Bind this decision to the existing requirements and review records before submitting an Invar plan. Choose formal checks for the applicable properties and runtime checks through the product's normal entry points for observable behavior. Preserve evidence of the model property, source-to-model correspondence, and exercised product behavior at their respective scopes.

## Prepare the selected checks

A request to verify a project includes preparing the missing inputs needed to execute its checks. Apply the same rule to an existing project with no Invar configuration. A request explicitly limited to read-only inspection or diagnosis inventories gaps and runs existing checks within that limit. Preserve governing requirements and keep production remediation within the user's authorized scope.

After reviewing the requirements, architecture, and evidence needed for each acceptance condition, use [use-invar](../use-invar/SKILL.md#prepare-project-verification-inputs) to prepare the inputs and tools for the selected checks. Create missing architecture declarations from reviewed contracts and actual entry points. Configure the runner, manifest, tool paths and stage reviews. Author missing requirements-derived obligations from the governing specification. Prepare the production-model and correspondence inputs from the captured source with the applicable stage skill. Reuse existing inputs and receipts when their bindings are current.

Resolve preparation and execution failures within scope, then retry through Invar on the current inputs. Use an earlier gate's incomplete outcome to identify the next action. Continue independent checks when another gate is blocked, and preserve their evidence at its actual stage. Report a blocker when a required decision, permission, tool capability, or other prerequisite remains unavailable after the applicable preparation and recovery steps.

## Verify the specification and implementation

For a source-free project, report the result at the specification gate. Use the Workspace entity as the subject, capture the specification-only snapshot, and configure the reviewed check with `stage: greenfieldSpecification`. When production code already exists, capture the current project snapshot and use the regular project check with the reviewed contracts and existing source inventory.

Once the affected requirements and architecture have been reviewed and the intent records are current and resolved, use [verify-spec](../verify-spec/SKILL.md) to author the independent TLA+/Lean obligations from `SPEC.md`. Reuse receipts and reviews whose governing inputs are intact. Before planning the specification run, use [use-invar](../use-invar/SKILL.md#prepare-project-verification-inputs) to validate the configuration and exact checker inputs and [review their Explorer connections](../use-invar/SKILL.md#check-the-contracts-together-in-explorer). Use the same specification skill to run missing or outdated checks through Invar, inspect the checker evidence and bounds, and publish the reviewed specification assessment using the original receipt closure. Pass the requirements and specification gates before creating or changing production code.

After the applicable specification gate passes, perform the requested implementation work. For an existing-code audit, inspect the scoped implementation and evaluate what evidence is needed for the audit. Use the timing decisions below to run checks as their evidence becomes necessary. When implementation-model evidence is due, use [formal-verification](../formal-verification/SKILL.md) for Implementation Model Verification. After reviewing the implementation-model check, use it in correspondence mode to collect Source-to-Model Validation evidence against the same model and source bytes. Review each stage independently. Compare the `ARCHITECTURE.dsl` contract with the actual entry points, data ownership, dependencies and effective configuration via [generate-architecture](../generate-architecture/SKILL.md). Review any differences against the original intent and return to the owning stage to correct them. In integration, use [use-invar](../use-invar/SKILL.md#check-the-contracts-together-in-explorer) to check the links between the current specification, architecture, code and verification inputs. Record the reconciliation in the integration review and bind it to the exact DSL files and implementation evidence. Submit the implementation and integration workflow through Invar on the snapshot that contains the reviewed contracts and implementation.

### Reconcile checker obligations

Before planning a formal stage, record each required obligation in the target's existing verification records with its requirement ID, owning stage, checker, named property or theorem, and exact input. Use the stage skills to decide applicability. Give TLA+ model checks and Lean proofs separate entries when both apply to a requirement. For a requirement with a candidate Lean proof, record the contract-based reason if Lean is outside scope.

Compare this reviewed list with the sealed runner commands before submission and with the original checker receipts after execution. Repair a missing required command or tool and run the missing check through Invar. Keep independent checks and current receipts. Bind the stage review to the obligation list and receipts. When a required obligation still lacks a successful receipt, use the [evidence contract](references/project-verification.md#checker-receipts-and-claims) to retain its non-success on that requirement, keep its gate open, and return to its owning stage.

### Decide when to run checks

For each verification item, identify its owning contract, affected scope, and the next decision that needs its result. Use [use-invar to prepare applicable tools](../use-invar/SKILL.md#prepare-verification-tools) before a check needs them. Tool preparation can run independently of a preview or deferred check.

| Decision | Condition and action |
|---|---|
| Out of scope | The check does not apply to the changed contract or supported execution path. Record the reason. |
| Reuse | The original evidence still covers the required claim and its exact input closure and assumptions match. Reference the original record. |
| Run now | The result is needed for the next edit or is a prerequisite for advancing. Run the smallest check that can inform the decision. |
| Defer | The check is required later and work can proceed without its result. Record the check, owner, scope and the point at which it must run. |

While edits are provisional, prioritize the fix. Run focused reproduction or checks when their result changes the next decision. For user UI or UX feedback, open the target view and make the interaction reviewable. Present it as soon as it is ready for feedback. Treat the user's feedback as a design review and defer automated UI and regression checks until the interaction settles, unless a focused check is needed to make the preview usable.

When a component's changes are ready for review, reassess the combined diff and reconcile its deferred checks. Run necessary tests and structural checks that lack applicable evidence, then review the combined change with the code-review skill. Run the applicable implementation-model and correspondence checks on the reviewed inputs. If the project already uses STITCH++ for the affected operation-order contract, run [the bounded component check](references/component-stitch.md) at this point and bind its evidence to the implementation review. At integration, check changed cross-component contracts and the final composition, using still-applicable component evidence. A required check that remains deferred, unavailable or unresolved leaves its gate incomplete.

### Check implementation structure

For a Swift change or a project-wide Swift review, run [deslop](https://github.com/1amageek/deslop) before Implementation Model Verification. Run it for each Swift package or Xcode scheme in the reviewed scope. Use a fresh compiler index for the reviewed inputs and the relevant build configurations. Record any platform or conditional code outside that scope. For non-Swift code, use `deslop check --model` when the project has a frontend that produces a current deslop model for that scope. Record applicability in the implementation review.

Use `--allow <path>` when the repository has a reviewed allowlist. Preserve that baseline during the check. Bind the command, tool identity, build scope, exit status and retained diagnostics to the implementation review's exact inputs. Reuse a result only when those inputs, build configuration, tool and baseline still match.

| Result | Implementation review decision |
|---|---|
| Exit 0 | The structural check passes for the recorded scope. Continue with the implementation behavior review after applicable tests. |
| Exit 1 | Review the findings against the affected contracts. Record required changes with `returnTo: implementation`, fix the underlying structure and rerun the check. |
| Exit 2, missing tool or interrupted check | Keep the review incomplete. Resolve the execution prerequisite and rerun against the same inputs or capture the revised inputs. |

### Review the implementation behavior

After applicable structural checks and tests, use [code-review](../code-review/SKILL.md) before Implementation Model Verification. Provide the exact comparison or existing-code scope, the governing requirements and architecture, the affected production paths and the checks already run. Reuse matching check evidence and exercise material untested paths. The review is read-only. Save its result afterward as supporting evidence for the implementation-stage review.

Route blocking findings to the stage that owns their cause. Keep the gate incomplete when a material gap remains. Before passing integration, confirm the final inputs and relevant assumptions still match the implementation review. When they change, return to the owning stage and rerun the affected review and dependent checks.

## Execute the reviewed gates

| Stage | Responsibility and output | Pass condition | Return owner |
|---|---|---|---|
| requirements | Complete inventory, requirement-ID intent decisions and rationale, scope, `ARCHITECTURE.dsl` and a bound requirements review | Every requirement has a resolved intent judgment, and both contracts are consistent and reviewed over exact governing inputs | requirements |
| specification | Run [Specification Verification](../verify-spec/SKILL.md) to produce independent TLA+/Lean checks and receipts | Every required specification assessment has checker evidence and a current passed review | requirements for a wrong requirement, or specification for an incorrect or incomplete formalization |
| implementation | Review implementation structure and behavior, then run [Implementation Model Verification](../formal-verification/SKILL.md) against models from the captured production inputs | Applicable structural checks and the behavior review passed, actual named conditions were checked, and all required production inputs are covered | implementation for a code defect, specification for a missing or wrong formal condition, or requirements for a wrong governing requirement |
| correspondence | Run Source-to-Model Validation on the exact production sources and the same models used for Implementation Model Verification | Validated correspondence evidence and its review cover every requirement | correspondence for a transformation or validation defect, or implementation if the captured target is wrong |
| integration | Rebuild the complete report and review implementation and configuration against the architecture contract | All three assessments of every requirement, the architecture comparison, applicable Explorer trace reviews, and all five reviewed gates pass | The earliest owning stage identified by the finding |

Review each stage before using it as a passed prerequisite. Save review decisions, their exact input and receipt references, affected requirements and findings with their owning return stage.

Before passing integration, inventory all architecture objects and directed relationships in the captured root DSL through Explorer. Select each subject, trace its owned structure separately from outgoing dependencies, and follow the implementation or sourced boundary. Record the reviewed IDs, locations and governing requirements under the [architecture trace evidence contract](references/project-verification.md#architecture-trace-coverage). An empty, partial, stale or unbound trace leaves integration incomplete.

Use the [Explorer walkthrough](../use-invar/SKILL.md#check-the-contracts-together-in-explorer) to answer each planned question from its subject on the reviewed snapshot. Bind the observations and relevant view inputs to the integration review. Return omitted view choices, scenarios and incorrect modeled order to requirements for architecture or sequence authoring. Return a demonstrated implementation deviation to implementation. Keep unwalked routes, unavailable views and stale evidence incomplete at integration.

For each implemented C2 container in the reviewed scope with a source entry, open it in Explorer, enter C3, and follow the direct dependencies relevant to the reviewed contracts. Check their destinations and source evidence against the captured implementation and configuration. For a reference used in the review, follow it forward in Neighbors and back from its target in Impact. Confirm the same workspace, snapshot, original edge direction and source location throughout. Record the workspace and snapshot IDs, container, entry, dependency endpoints, evidence locations and observed result in the integration review. For an implemented container expected to have source but lacking a working entry, evidence path or available Explorer session, keep the review incomplete and identify the owner of the missing step. Record the applicable boundary and its basis for data stores, external containers and source entries with no relevant direct dependencies.

For new implementation, the necessary specification contracts and reviews must pass first. For an existing-code audit, downstream checks may collect diagnostics while an earlier gate is incomplete; keep those gates blocked and do not describe the audit as having passed the development flow.

For a scoped verification trial, keep the selected requirement and production boundary fixed. Use its stage skill to collect evidence and identify the first unmet stage for that requirement. Whole-project implementation or remediation requires its own task scope. If the selected scope is part of a project report, retain the complete inventory and report both the scoped finding and the project's earliest return owner.

Before passing integration, obtain [scope-analysis](../scope-analysis/SKILL.md) Verification Findings for the final diff and active baselines. Trace each in-scope requirement to its delivered behavior and each substantive change to an authorized requirement or preserved contract. Pass those findings to the [scope-management](../scope-management/SKILL.md) completion gate. Record its decision and the applicable evidence in the integration review. Keep the review incomplete when required evidence is stale, missing, or shows unauthorized changes. A scope completion decision supports the integration review. The Invar verdict still requires the checked evidence and reviews for all five gates.

## Continue through revisions

For authorized development or remediation, drive the loop in the active task. After a review or an Invar run, identify the earliest owning gate from the new findings or the latest valid report's `workflow.returnTo`. For each affected requirement, identify the failing behavior or missing evidence and take the next authorized corrective action in that gate. Treat an incomplete report (exit 6), a failed report (exit 5), or a published intermediate result as a reason to continue while a corrective action remains. Before production work begins, a source-free report with passed requirements and specification gates sends the Agent to implementation.

A revision reopens the owning gate and blocks dependent gates until their prerequisites pass again. Correct the cause while preserving the user's requirements. When captured inputs change, seal a new snapshot and bind the next run to it. Map the change to affected evidence before rerunning checks or reviews. Reuse each original receipt or scoped review whose claim, exact input closure and assumptions still match. Reopen only affected checks and review judgments, and preserve prior runs as history. Apply the [reuse rules](references/project-verification.md#evidence-reuse-after-revisions) when binding evidence into the next report. Read the resulting verdict and repeat, including when a later review reveals a problem in an earlier gate.

Reassess scope on a revision that changes an authorized outcome, a boundary, or an affected contract. Use `scope-management` for the scope decision. Continue necessary corrections within the authorized outcomes. Obtain the user's approval for an expansion before acting on the affected work.

Update the user in the active conversation at the start, when a gate passes or reopens, when new evidence changes the remaining work, and at completion or a blocker. Name the gate, the verified and outstanding requirements or coverage, and the current action while work is underway. Include the bound Explorer report when available.

Continue while an authorized action can advance a required gate. Retry with changed inputs, a different supported validation route, or evidence that a transient failure has cleared. If progress requires a prerequisite the Agent cannot obtain within scope, report the gate, affected requirements, last valid evidence, and the specific prerequisite needed to resume. Use the current verdict for an audit that is limited to diagnosis.

## Preserve the evidence meaning

Each passed formal claim needs an executed successful checker receipt, a named obligation and its exact checked input. A passed model check also needs explicit bounds. Record the reason for every assessment without evidence and every non-success claim. Implementation/correspondence evidence also binds production sources and model artifacts. Translation output is generation evidence; it does not establish an implementation property. Regression evidence keeps its test scope. Hashes and origin links establish identity, not semantic correspondence. Unsupported source, missing properties, exhausted resources and absent translation validation stay incomplete.

Store reviewed inputs and stage records in the target repository's Verification layout. Requirements-derived models remain separate from implementation-generated models. Use schema-2 manifests and receipts; [project_report.py](scripts/project_report.py) derives gates, production coverage, returnTo and the whole verdict. When using MCP, retrieve the helper with `resources/read` from this skill’s manifest, verify its digest, and save the exact bytes where the target project’s verification configuration references it. A review attests what was inspected. Checker receipts provide formal evidence.

## Execute and publish

Use the [Explorer completion procedure](references/explorer-completion.md) to submit a subject-bound run, recover from input or execution failures, and open the committed report from its original subject. Match the opened report to the retained operation and verify the displayed verdict.

A valid incomplete report can be published with its unmet gates visible. When a user decision blocks the requirements gate, publish the bound question and its rationale in an incomplete report. Use an empty receipt inventory if no checker has executed and leave the affected phases without claims. After the decision, capture the revised inputs and publish the new report. Missing receipts for reported claims, changed receipts, malformed bindings and inconsistent verdicts make the result invalid.

Report the workflow complete only when the final valid report has `workflow.outcome == passed`, all five gates pass, and the bound Explorer publication is confirmed. Report the full inventory, three assessment counts, gate status, earliest return stage if any, retained evidence and guarantee limits.

From the published report in Explorer, follow a reviewed intent decision to its SPEC.md requirement, checker result and implementation source. Confirm that **User acceptance** is displayed independently of the technical verdict. Record it only from an explicit user decision on the delivered result, bound to the exact integration reviews under the [evidence contract](references/project-verification.md#intent-and-user-acceptance). Continue technical work and evidence publication independently of whether the user has given an acceptance decision.
