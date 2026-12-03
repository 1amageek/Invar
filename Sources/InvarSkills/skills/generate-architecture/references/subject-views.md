# What should a reader learn from this subject?

Start with the decision a reader needs to make after selecting the subject. Read the governing requirement and follow its public entry, owned effects and consumers. Use the reader's vocabulary for the action and its observable outcome in titles and relationship labels.

## Account for the subjects

Reconcile the selected Map scope with its implementation modules and their owned components, recursively. Use the package/module definitions, component contracts and source entries to find children absent from the Map. For a planned product start with the boundaries in the reviewed design. Keep distinct responsibilities within a module visible. Record the following in the existing architecture review for each subject.

- The subject identity and owning Map participant or source entry.
- The reader's question and the governing requirement or design clause.
- The minimum view or combination of views that answers it, its entry route and the step, edge, state or declaration that supplies the answer.
- The source or planned authority, and any missing evidence or navigation.

Make the primary answer discoverable in Explorer. Describe the observable responsibility in the Map description where one exists. Name views by the outcome the reader is looking for, and label messages and edges with the operation and its effect. A shared view can serve several participants when each can reach it and see its own part. A child can use its parent's view when the review identifies its own operation, corresponding step and source. Reconcile the reviewed subjects with the original inventory before marking the review complete.

## Choose by responsibility

| What the reader needs to understand | What to show in Explorer |
|---|---|
| Who owns this capability and what it exposes | Map ownership and directed boundaries. Open components through the typed entry, then inspect the relevant C3/C4 declarations and their contract. Use Modules for source-only scopes. |
| What a caller or end user can do, and how they know it worked | Show the public action, input, visible success or refusal and the component responsible for the result. Follow its boundary in the Map and open the governing acceptance condition. |
| Who initiates work, what must happen first, and when the caller or worker is finished | A named scenario for the principal path and each alternative that changes the guarantee. Show the trigger, handoffs, consequential operations, replies and terminal effect. An asynchronous acknowledgement and completion are distinct events. |
| What state can change, who can change it, and what survives failure | The states, transition owner, guards and durable writes. Follow the transition through its declaration and storage operation. Use a state-transition Canvas when an available bound view carries these facts. |
| Where data comes from, how it changes and who can consume it | Trace inputs, transformations, persisted outputs and readers using directed relationships and source evidence. Use a bound data-flow Canvas when the indexed links omit a material transformation. |
| Which local decisions or ordered steps determine the result | Inputs, decision points, required order, outputs and boundary cases. Open the declaration and its control flow where supported. For a language without that action, use a source-linked control-flow view when the reader needs to see multiple steps. Check its branches against the implementation and tests. |
| What depends on this interface, and which behavior has been verified | Open Neighbors and Impact to inspect the original directed relation. Open the associated specification and published evidence for the named requirement and inspect the result and its scope. |

Use the contract to choose all applicable rows. For a resource or external service, follow the operations at the visible boundary and cite the authority for its behavior. For a source-only component, use its real entry and containing Map participant. Show steps confined to one owner through its local flow. Link the deciding declaration to the scenario step it implements when the operation crosses a boundary.

Use the controls and evidence available in the target Explorer build. Opening a standalone diagram creates a separate Canvas session. Count it as a route from a subject only after walking a real connection from that subject in the reviewed snapshot. If a required answer still cannot be reached, identify the missing artifact, unsupported representation or navigation and return it for review.

Inspect the diagram at the reader's viewport. Check that the owner, direction, deciding step and outcome can be distinguished. Shorten crowded labels or split the view at a meaningful handoff, then reopen it. Use List and Inspector for exact labels, guards and source lines. Record a rendering limit if it still obscures the answer.
