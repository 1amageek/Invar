---
name: generate-sequences
description: Author or review SEQUENCES.dsl whenever understanding a module or component requires the order of calls, handoffs, responses, failures or retries between architecture participants.
---

# Generate sequences

Start from the reader questions and required scenarios in the architecture review. Read the governing SPEC.md, design and root ARCHITECTURE.dsl. Return missing participants and connections to architecture design, then resume the scenario using the reviewed IDs. Preserve other scenarios in the root file.

For each significant outcome, trace the trigger to the terminal effect. Read both sides of handoffs, the effective binding, and the code that establishes order: awaiting a result, committing state, dispatching a job or handling a response. Inspect retry, idempotency, rejection, cancellation and recovery where they change the guarantee. Identify which work can overlap and what is still pending when a caller returns. Read the applicable tests. Give each material alternative its own view and a title that states its outcome. For a planned flow, mark the view title as planned and cite its requirement. Attribute observed executions and formal claims only to their original evidence.

## Write SEQUENCES.dsl

- Save the root file as a Structurizr workspace extending the sibling ARCHITECTURE.dsl. Define only a views block and named dynamic views. Reuse the base model's participant identifiers and static relationships. Use a named architecture scope when any participant is a container. Use the owning software system for interactions between an external actor and an internal container. The named scope itself is excluded from its participants. Use the unscoped form when all participants are people or software systems.
- Give each view a stable key and a readable title. Record requirement IDs as a space-separated invar.requirements property. List messages in execution order using the Structurizr source-to-target form, an operation label, and technology where needed to distinguish a static relationship. A response points in the reverse direction of its earlier request.
- Cite the material supporting each message immediately above it using a `// Source: path:line sha256=<digest>` comment. Use the full file's SHA-256 and a workspace-relative path. For an implemented message follow the active entry and guard to the statement that performs the operation, citing both ends when the handoff needs them. For planned or tested behavior cite the governing requirement or the specific assertion. Confirm each line against the exact bytes and keep stale or unavailable citations visible.
- Represent only established precedence in the ordered messages. For concurrent work, show supported causal paths separately and record the join condition or unknown ordering. Describe a repeated operation with its guard and bound when known. Keep any semantics the sequential profile cannot display explicit in the review.

Validate the file with an available Structurizr parser. From each relevant Map subject choose **Open sequences** and confirm its filtered list includes the required outcomes. Open each view and compare its ordered messages and terminal effect with the reviewed path. Select the messages that establish precedence, handoff or a different outcome. Check their DSL declarations, directed relationships, cited excerpts and snapshot. Return the view key, participants, requirement IDs, decisive steps and unresolved gaps to the workflow.
