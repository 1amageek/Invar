---
name: generate-sequences
description: Create or complete the required C1 and C2 sequence diagrams for every new or existing project analysis. Trace additional order-dependent module or component behavior when relevant.
---

# Generate sequences

Read the governing `SPEC.md`, design, root `ARCHITECTURE.dsl` and the architecture review's operation inventory. Create a missing root `SEQUENCES.dsl`. Reuse valid scenarios by stable key and add or correct uncovered operations and outcomes in place. Preserve unrelated scenarios. Resolve missing participants or static relationships with architecture design before writing their messages.

At C1, show the system in scope, the people or external systems it interacts with, who initiates the exchange and its externally observable outcome. At C2, show which containers receive, dispatch, persist or complete the corresponding work. Also cover container boundary operations initiated internally. Relate the two levels by requirement and outcome and record their distinct view keys in the architecture review. A shared scenario covers a subject when a specific message shows its role in the required operation. Include data stores and queues through their actual readers, writers, publishers or consumers. An unrelated appearance in another scenario leaves that operation open.

For planned behavior, including a project without production code, derive participants, order and expected outcomes from reviewed requirements and design. Cite those inputs, mark the titles planned and revisit the views when implementation arrives. For an existing project, trace the active entry, effective configuration and both sides of each implemented handoff. Cite implemented steps at their source and distinguish source-supported behavior from a recorded execution. Resolve unknowns through the owning review before claiming coverage.

Trace each trigger to its terminal effect. Inspect retry, idempotency, rejection, cancellation and recovery where they change the guarantee. Identify work that can overlap and work still pending when a caller returns. Read applicable tests. Give each material alternative its own view and a title that states its outcome.

## Write SEQUENCES.dsl

- Save the root file as a Structurizr workspace extending the sibling `ARCHITECTURE.dsl`. Define only a views block and named dynamic views. Reuse the base model's participant identifiers and static relationships. Use `dynamic *` for C1 and include the system as a participant. For C2 use the owning software system ID as the dynamic view scope and its containers as participants. The named scope itself is excluded from its participants.
- Give each view a stable key and a readable title. Record requirement IDs as a space-separated `invar.requirements` property. List messages in execution order using the Structurizr source-to-target form. A response points in the reverse direction of its earlier request. Where several static relationships match the endpoints, use the exact operation label or an evidenced technology that uniquely identifies the relationship. If the message still binds ambiguously, preserve the modeled operations and return the unresolved binding to architecture review.
- Cite the material supporting each message immediately above it using a `// Source: path:line sha256=<digest>` comment. Use the full file's SHA-256 and a workspace-relative path. For an implemented message follow the active entry and guard to the statement that performs the operation, citing both ends when the handoff needs them. For planned or tested behavior cite the governing requirement or the specific assertion. Confirm each line against the exact bytes and keep stale or unavailable citations visible.
- Represent only established precedence in the ordered messages. For concurrent work, show supported causal paths separately and record the join condition or unknown ordering. Describe a repeated operation with its guard and bound when known. Keep any semantics the sequential profile cannot display explicit in the review.

Validate the file with an available Structurizr parser. From each relevant Map subject choose **Open sequences** and confirm its filtered list includes the required outcomes. Open each view and compare its ordered messages and terminal effect with the reviewed path. Select the messages that establish precedence, handoff or a different outcome. Check their DSL declarations, directed relationships, cited excerpts and snapshot. Return the view key, participants, requirement IDs, decisive steps and unresolved gaps to the workflow.
