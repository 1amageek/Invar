# Project verification reports

| ID | Requirement | Acceptance condition |
|---|---|---|
| PV01 | Complete acceptance inventory | Every identifier extracted from the exact governing specification has exactly one report requirement. Missing, additional or duplicate identifiers reject aggregation. |
| PV02 | Specification Verification | Before planning, the Agent records the checker and named obligation for each applicable formal assessment. At review, each required obligation has an exact executed receipt or an explicit non-success claim on the same requirement. A TLC pass and a required Lean proof without a successful receipt leave the specification assessment incomplete. |
| PV03 | Implementation Model Verification | Each requirement retains verification conditions checked on models derived from exact production inputs. Unsupported, unknown and failed checks remain non-success outcomes. |
| PV04 | Source-to-Model Validation | Whole-project success requires evidence that the generated model preserves the source behavior relevant to every required claim. |
| PV05 | Phase ownership | A claim is usable only for its declared requirements and evidence domain. Regression evidence cannot replace specification, implementation or correspondence claims. |
| PV06 | Evidence identity | Exact specification, receipt inputs and receipt outputs are hash-checked within the selected repository before publication. Changed or missing bytes reject aggregation. |
| PV07 | Truthful completion | Every requirement needs successful specification, implementation and correspondence assessments. Empty inventories and missing evidence cannot yield a complete report. |
| PV08 | Observable whole-project result | Explorer displays the complete inventory and both verification phases with correspondence, including hidden or filtered unmet requirements. |

The execution authorities of existing tools remain their owners. The report builder consumes records and never executes workspace commands. Receipts preserve original commands, process outcomes, domains, scopes and hashes. The report integrity check does not certify an untrusted producer. The project workflow reviews requirements, Specification Verification, Implementation Model Verification, Source-to-Model Validation and integration evidence before publishing the whole result.

## Project verification action

| ID | Requirement |
|---|---|
| PA01 | A Map system/container starts the registered verify-project action, bound to one subject, workspace, snapshot and original manifest. The selected declaration directory owns Verification/Project/invar.json. Its project.subjectID must match the subject. |
| PA02 | A deliberate verification request runs against the configuration and inputs captured for its workspace snapshot. CLI, MCP and Explorer use the same execution rules. Edits can produce a new run without approval records or per-client permissions. |
| PA03 | The plan reads the complete captured input except its previous report and retained run output directory. A private writable copy owns execution; live repository sources are never used as execution inputs. Tool file identities are checked before and after. |
| PA04 | The project workflow runs Specification Verification and Implementation Model Verification, emits an immutable receipt manifest, and uses the report builder to validate the complete acceptance inventory, receipt hashes, domains and evidence for Source-to-Model Validation. Missing or unsupported evidence remains incomplete. |
| PA05 | A valid completed report with verdict passed/failed/incomplete corresponds to process exit 0/5/6. A nonmatching exit, absent report, changed receipt/input or empty inventory cannot produce a checked result. Process deadlines, cancellation and restart preserve non-success. |
| PA06 | The existing durable Action ledger, scheduler, process journal and publication outbox own at-most-once admission, execution, cancellation and original-snapshot publication. A retry of reading or returning to a view never starts work. |
| PA07 | The whole report is published as a graph contribution and an outcome annotation bound to the original subject. The report keeps all three assessments and the complete inventory. Explorer displays the outcome and can reopen the original evidence. |

The verification daemon serves the local OS user through private Unix sockets. Repository-defined commands run in an OS-confined worker over a private snapshot copy, with network access denied and writes restricted to the attempt. Checks bind their tools and inputs to evidence. Requirements models and verification inputs remain repository-owned.

## Project workflow gates

| ID | Requirement |
|---|---|
| WG01 | The MCP-distributed invar skill is the sole project workflow. It selects specialist skills for scoped work, supplies inputs, and consumes results or findings. Users invoke invar to run the workflow. Skills may depend on necessary artifacts and shared resource contracts. Global development rules are owned by AGENTS.md. |
| WG02 | Schema-2 project manifests retain the complete acceptance inventory, declared production inputs, checker receipts and stage reviews. The ordered stages are requirements, specification, implementation, correspondence and integration. Each gate needs its evidence and current review; a later observation cannot pass an earlier gate. |
| WG03 | A passed formal claim names an executed successful checker activity, its method and a nonempty named obligation bound to a checked input. Implementation and correspondence claims additionally bind exact production sources and model artifacts. Generation and regression records cannot supply a passed formal assessment. |
| WG04 | Implementation completion covers the entire declared production input inventory. Correspondence binds the same source/model inputs as implementation checking for each requirement. Hash identity alone does not establish semantic correspondence or certify a producer. |
| WG05 | Reviews bind exact governing inputs and relevant receipt references, cover declared requirements, record a decision and findings, and name the owning return stage. Missing review/evidence is incomplete; changed referenced bytes reject the result. Conflicting overlapping reviews are invalid rather than silently selected. |
| WG06 | A requested revision invalidates its owning gate and blocks dependent gates. The report preserves scoped observations and the earliest return stage. Existing-code audits may collect downstream diagnostics while gates remain blocked; implementation work cannot use such diagnostics to bypass the pre-implementation gate. |
| WG07 | Whole-project success requires every requirement's three assessments, complete production coverage and all five reviewed gates. The native assessment rejects absent or inconsistent claims, reviews and workflow gates. An incomplete valid report uses exit 6 and is never accepted as success. |
| WG08 | Requirements and design own the root `ARCHITECTURE.dsl` alongside `SPEC.md`. If absent, author it before proceeding, including in a source-free workspace. Both the requirements review and the integration review bind its exact captured declaration files. Integration compares that contract with production code and effective configuration. Missing architecture or applicable review keeps the project incomplete. |
| WG09 | For an authorized development or remediation task, the Agent resumes at the earliest owning stage from the latest report or a new review finding, corrects the cause, and reruns the affected checks and reviews. The Agent reuses evidence whose inputs and assumptions remain valid. The cycle continues while an authorized action can advance a required gate. Completion requires all gates to pass and the report to be confirmed at its bound Explorer snapshot. A blocked handoff identifies the unmet gate, affected requirements and the specific prerequisite to resume. |
| WG10 | invar invokes code-review for the reviewed production change or existing-code scope after applicable structural checks and tests and before Implementation Model Verification. Bind the review to exact inputs, comparison and material execution evidence. A blocking finding returns to its owning stage. A material verification gap keeps the relevant gate incomplete. Integration relies on the review only while its inputs and assumptions still match. |
| WG11 | The Agent reports progress in the active conversation at workflow start, when a gate passes or reopens, when evidence changes the remaining work, and at completion or a blocker. Each update identifies what has passed, what remains, and the current action when work is underway. |
| WG12 | For each applicable check, invar chooses execution now, deferral, or reuse. While edits are provisional or a user-facing preview is ready for feedback, defer checks whose results are unnecessary for the next decision. Reconcile deferred checks at their owning component or integration boundary. Required evidence must be current before its gate passes. |
| WG13 | When a reviewed project-local STITCH++ harness is applicable, invar runs its bounded component check after the affected changes are ready. Run on an isolated copy with a local Docker runtime. Retain the command, tool and image identity, execution counters and required Endpoint reachability. Findings or unavailable evidence keep the applicable review open. |
| WG14 | Agent preparation calls the installed Invar setup entry point for the applicable verification tools and resolves the returned absolute paths before planning. Preserve explicitly pinned project versions and report unavailable prerequisites. Tool preparation and user previews can advance independently of check execution. |

### Architecture trace coverage

| ID | Requirement |
|---|---|
| WG15 | Integration verifies the architecture against the implementation in the reviewed workspace and snapshot. Every declared system, actor, runtime, resource and directed relationship in scope has a reviewed path to its implementation or an evidenced boundary. Owned structure is distinct from outgoing dependencies. An implemented runtime resolves its typed entry to a unique indexed source and exposes its internal structure on selection. Missing, ambiguous, stale or misclassified evidence keeps integration incomplete. A source-free project can verify a planned specification before these implementation obligations become due. |

### Independent architecture expectations

| ID | Requirement |
|---|---|
| WG16 | Requirements review establishes an independent baseline of the subjects and directed relationships required by the selected specification scope. Each expected subject names its requirement IDs. Each expected relationship names its source, target, operation and exact implementation anchor when implemented. The baseline is reviewed independently of the architecture declarations and integration observations being checked, and is bound to the governing inputs. Compare the declared architecture against this baseline and an independently captured source index on the reviewed workspace and snapshot. An expected send relationship absent from the architecture keeps the project incomplete and returns to requirements for architecture correction through generate-architecture. An absent or unresolved baseline on existing implementation inputs keeps the applicable gates incomplete and returns to requirements. These implementation comparisons do not block source-free Specification Verification. |
| WG17 | An implemented architecture relationship must identify the baseline's expected operation through its exact implementation anchor, resolved against the independently captured index. An anchor for a different operation cannot satisfy the relationship even when the file, digest and declaration are otherwise valid. A mismatched operation or anchor keeps the project incomplete and returns to requirements for architecture correction through generate-architecture. |
| WG18 | Integration compares every observed subject-to-requirement association with the independent baseline's expected requirement IDs and the normalized specification inventory. An observed association to a different requirement, an absent expected association or an out-of-scope requirement cannot satisfy coverage. An incorrect observed requirement pair keeps integration incomplete and returns to integration; matching observed rows to one another does not establish the expected association. |
| WG19 | Requirements review establishes the complete applicable governing-specification closure for the selected scope, including subordinate specifications and their selected acceptance sections. Normalize that independently reviewed closure into the requirement inventory and compare it with the captured governing documents and selected sections. An omitted in-scope subordinate specification or selected acceptance section keeps the project incomplete and returns to requirements through requirements-engineering. An unavailable or unresolved closure remains incomplete; the current report's own inventory cannot serve as the independent completeness baseline. |

### Requirements intent and user acceptance

| ID | Requirement | Acceptance condition |
|---|---|---|
| RI01 | Resolve material ambiguity before formalization | The Agent checks the request and current governing requirements. Ask the user only when the unresolved choice changes an observable acceptance result. Record the selected behavior, rationale and authority under its stable SPEC.md requirement ID. An open choice blocks the affected requirements gate and its dependent work. |
| RI02 | Trace the judgment to verification | The published report connects the captured requirement and its recorded intent to its implementation sources and checker obligations and results. Missing intent coverage keeps the requirements gate incomplete. |
| RI03 | Report user acceptance independently | A user acceptance record cites an explicit user decision and binds the exact current integration reviews. Show unrecorded acceptance explicitly. Acceptance does not change the technical verdict. |
| RI04 | Publish a pending decision before checker execution | An incomplete requirements review with a recorded decision question and no checker receipts can publish to its Explorer subject and snapshot. Downstream gates remain blocked until the prerequisites pass. |

## Acceptance inventory and report validation

| ID | Acceptance condition |
|---|---|
| RV01 | A selected Markdown table contributes every ID in its first column. An ID with no requirement text rejects the inventory. Two-column requirement tables and tables with a separate acceptance column preserve their text. |
| RV02 | An explicit empty receipt list is valid when all assessments record why they have no claims. A review with an empty input list has incomplete binding. The builder and native assessment preserve these reports as incomplete with the earliest unmet stage. Missing referenced files and inconsistent evidence reject the report. |
| RV03 | The captured project configuration binds the report builder launcher and script digests. The backend invokes that launcher regardless of the workflow interpreter. Existing Python 3 configurations may use their already pinned Python 3 executable for both invocations. Other workflows must specify the report builder interpreter. |
| RV04 | A successful model-check assessment requires an explicit nonblank bounds description. When a previously successful checker receipt omits bounds, preserve its original outcome and assess the claim as notVerified with a reason. An assessment with no claims or a non-success claim must explain the gap in its assessment detail or claim reason. |

## Understanding a selected module or component

| ID | Acceptance condition |
|---|---|
| AV01 | The architecture review accounts for each in-scope module and component, including children reached only through source. For each subject, name the reader's question, its governing responsibility and the Explorer route that answers it. Reconcile coverage with the architecture and source inventories. Shared views may cover multiple subjects when each subject has a traceable role and entry route. |
| AV02 | Every new or existing project analysis creates a missing root `SEQUENCES.dsl` and completes missing scenarios in an existing one. C1 covers the system's externally observable operations and outcomes. C2 covers the boundary operations each in-scope container owns or participates in, including the handoffs that realize those outcomes. Review coverage against requirements and architecture independently of the existing diagrams. Before implementation use reviewed requirements and mark scenarios planned. For an existing product trace current entry points, bindings and outcomes. Keep planned, source-supported and observed behavior distinguishable. |
| AV03 | The visual form follows the question. Show composition and contracts for structural questions, producers and consumers for data, transitions and guards for state, and local decisions for algorithms. Use supported Explorer actions and source-linked views. An unavailable representation, missing evidence or ambiguous ordering remains visible at its owning stage. |
| AV04 | On the reviewed snapshot, open the C1 scenario from the system and the C2 scenario from each participating container. Locate the decisive message for the reviewed operation and outcome, its requirement and citation. Incidental participation or a diagram at another level leaves the operation uncovered. Check the chosen routes for source-only children and other subject views against the step, state, edge or declaration that answers their question. |

Architecture Explorer owns snapshot resolution and presentation. The interaction contract is the root `SEQUENCES.dsl`, extending the same architecture and using its participant and relationship identities. Each scenario identifies its governing requirements and cites the material supporting its actual ordering. Verification results retain the scope of their original execution.

## MCP skill distribution

| ID | Acceptance condition |
|---|---|
| SK01 | The Invar stdio server advertises the official Skills extension and exposes the bundled skills with their complete manifests. Invar MCP is the distribution entry point for skill content. |
| SK02 | An MCP client can read each skill and all linked guidance or helper files from the server. The bytes and digests agree with the bundled content. The catalog includes only shipped skill files. |
| SK03 | Skills are static installation data. An MCP connection can discover them alongside the existing verification tools. Workspace content never adds or replaces a catalog entry. |
| SK04 | A fresh Codex session with a configured Invar MCP server and a project-local AGENTS.md can open the verification skill, show the target architecture in the chat’s in-app browser, then execute a configured check and read the recorded result. |
| SK05 | MCP startup guidance points to the invar workflow. The workflow selects use-invar to prepare missing inputs and bind them to the same workspace, architecture subject, and requirement inventory. Project verification requires the agent to open the committed report from that subject on the original Explorer snapshot and match it to the retained run, with recovery guidance for execution, publication and display failures. |
| SK06 | Codex exposes the installed invar skill for explicit selection before any MCP call. The installed skill loads the invar workflow from the configured MCP server or that installation’s bundle. The installed skill passes the user’s request to the workflow, which waits if no project request was supplied. The workflow confirms the workspace and requires the applicable specification gate before production implementation. Unrelated chats do not activate the installed skill implicitly. |
| SK07 | A request to verify an existing project routes missing project-local verification inputs and tools to preparation, then executes applicable checks through Invar on the reviewed inputs. An explicit read-only or diagnosis-only limit prevents authoring project inputs. Independent checks can retain evidence when a different gate is incomplete. |
| SK08 | The workflow identifies whether production code exists before selecting checks. An existing product starts from reviewed requirements, observed product paths and current evidence. A project without production code can start with a product idea and no repository, then verifies the specification before implementation. |
| SK09 | Before planning execution, each in-scope acceptance condition identifies its expected result, the relevant product boundary and the required evidence. Product verification includes exercising applicable production entry points. A source-free specification result covers only the specification gate. |
