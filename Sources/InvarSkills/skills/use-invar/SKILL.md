---
name: use-invar
description: Connect Invar to the requested workspace and prepare missing execution inputs. Use for first use, connection problems, and preparation assigned by the invar workflow.
---

# Use Invar

## Confirm the target workspace

Resolve the repository from the requested target. Run `invar daemon identity --workspace <project-root>` and compare its workspace ID with the one returned by `invar_status`. If the binding differs, reconnect to the target or start the same installation's `invar mcp --workspace <project-root>` as a workspace-scoped stdio MCP session. Use the explicit-workspace CLI where it supports the operation. Verify the binding before submitting a plan, run, or other workspace operation.

For architecture browsing in Codex, open Explorer with the MCP installation’s `invar --workspace <workspace-root> --codex-browser` and open the returned local URL in the current chat. Reuse a working tab for the same workspace. If the page stays at **Connecting** while the daemon is ready, obtain a fresh launch URL and use another supported local browser. Confirm the workspace path and rendered graph. Use **Follow latest** when the view is pinned and you need the newest indexed snapshot. Keep the original snapshot when inspecting retained evidence.

## Prepare project verification inputs

Inventory these files against the requested subject and stage. Resolve referenced files and inspect their contents. For project verification or development, create or repair the execution configuration and runner within the requested scope and prepare the required tools. Route missing requirements, design, architecture and model inputs to the owning workflow for authoring before planning. Recheck the prepared inputs against the target snapshot so the caller can execute the check. For an explicitly read-only request, report each missing input and its owner.

| Input | If it is missing or unusable |
|---|---|
| Workspace-root `SPEC.md` and governing specifications | Locate existing requirements, including files referenced by the repository's design. Preserve the existing authority and requirement IDs. Identify requirements or acceptance conditions still needing a decision. For Explorer, require a root `SPEC.md` with the governing requirements or an accurate index to the existing authority so Explorer's Specification is usable. Bind the manifest inventory to each owning document and acceptance section, including scoped specifications reached through a root index. |
| Applicable `DESIGN.md` | Read existing design decisions and identify missing UI and interaction contracts relevant to the stage. |
| Root `ARCHITECTURE.dsl` and its local fragments | Identify missing declarations or fragments, mismatches with the governing requirements and unresolved links. Confirm the saved Map in Explorer. |
| Subject's `Verification/Project/invar.json` and the runner it references | Create or repair the configuration according to the [execution contract](../invar/references/project-verification.md#execution-transport). Use the indexed subject ID, reviewed runner argv, actual tool paths and digests, input contract paths, report location and a budget matching the MCP session. The runner must invoke the applicable checker and produce actual receipts. Retrieve the [report builder](../invar/scripts/project_report.py) over MCP and verify its digest when provisioning it. In a source-free workspace use the Workspace subject and the specification-only stage. |
| Stage-specific models, acceptance inventory and review inputs | Check that the required TLA+ or Lean inputs for the requested stage are available. Prepare the manifest inventory, architecture references and stage review inputs according to the [evidence contract](../invar/references/project-verification.md). Record checker receipts and outcomes when the checks actually run. |

## Prepare verification tools

For a check that requires tool preparation, run the MCP installation's `invar setup` with the selected workspace and only the profiles needed for the assigned verification scope. Use `--tools formal` for the managed Formal runtime, TLC or Lean. Use `--tools formal-cli` when an explicit project runner calls the standalone formal executable. Use `--tools deslop` for applicable Swift structure checks. Use `--tools stitch --stitch-language LANGUAGE` for an applicable reviewed STITCH++ harness, taking the language from its `stitch.toml`. Set up tools before planning the check that consumes them. For preview or architecture-only requests, open the requested view without waiting for tools.

Read the JSON readiness and use its absolute paths when preparing check inputs. `formalToolchain` is the installed runtime for the linked swift-formal engine. Use the separate `java` and `tlc` paths for scoped offline project TLC invocations. Use the reported `lean` and `lake` paths for project release pins. Preserve a governing project configuration's explicit tool identity and validate it before changing any binding. Treat an unavailable required profile or language image as a preparation gap. Tool preparation does not run a deferred check. For each applicable planned checker, confirm that the runner uses the resolved launcher and declared model or proof file. Diagnose missing Lean registration separately from an unavailable Lean executable or a failed Lean command.

## Check the contracts together in Explorer

Use one workspace and snapshot for the review. Trace the scoped acceptance IDs from the governing specification to the C1 system and C2 containers or relationships that own the behavior. Each in-scope behavioral declaration or relationship should cite the exact line of its governing requirement or design decision. Confirm the cited line and file digest against the same snapshot. Use the Map’s **Open components** action to follow each implemented runtime in scope through C3 to relevant C4 code and its source evidence. Review the actual binding and destination, even when the Map already renders. Return the exact unresolved or stale binding and its owner. Record the reason when a planned boundary, external service, or data store has no application entry.

When interaction scenarios are in scope, check that `SEQUENCES.dsl` extends the same architecture model and reuses its architecture IDs, relationship directions and governing requirement IDs. Open the scenario in Explorer and follow its evidence back to the same Map and source snapshot.

Set the verification configuration’s `project.subjectID` to the Explorer entity for the same architecture subject and bind the schema-2 manifest to the governing requirement IDs, architecture inputs and checked source/model bytes. If **Open components** is unavailable for an implemented container, check source indexing diagnostics first. Match the typed entry's path, declaration kind, UTF-8 byte range and digest to the indexed declaration on the same snapshot. After an authorized correction, capture the updated snapshot and reopen the entry. Use the [Explorer completion procedure](../invar/references/explorer-completion.md) for the published report.

Review prepared contracts, including the configured runner and named obligations, before handing off. If the requested stage needs an unavailable subject, tool, input or decision, identify the exact missing prerequisite and its owner and report the stage as incomplete. Use the current snapshot after changing governing inputs. Report the source and snapshot for each observed link, the inputs reused or created, and any link that still blocks the requested next stage.
