------------------------ MODULE ArchitectureTrace ------------------------
EXTENDS Naturals, FiniteSets
\* Sources/InvarSkills/SPEC.md WG15: reviewed paths for every declared item.
CONSTANT Items
VARIABLES snapshot, bindings, reviewed, implementationExists, phase
vars == <<snapshot, bindings, reviewed, implementationExists, phase>>
Statuses == {"missing", "ambiguous", "stale", "misclassified", "valid"}
Init == /\ snapshot = 0
        /\ bindings \in [Items -> Statuses]
        /\ reviewed \in SUBSET Items
        /\ implementationExists \in BOOLEAN
        /\ phase = "open"
Inspect(item) == /\ phase = "open" /\ item \in Items
                 /\ bindings' = [bindings EXCEPT ![item] = "valid"]
                 /\ reviewed' = reviewed \cup {item}
                 /\ UNCHANGED <<snapshot, implementationExists, phase>>
StartImplementation == /\ phase = "specificationPassed"
                       /\ implementationExists' = TRUE /\ phase' = "open"
                       /\ reviewed' = {} /\ UNCHANGED <<snapshot, bindings>>
SpecificationPass == /\ phase = "open" /\ ~implementationExists
                     /\ phase' = "specificationPassed"
                     /\ UNCHANGED <<snapshot, bindings, reviewed, implementationExists>>
IntegrationPass == /\ phase = "open" /\ implementationExists
                   /\ \A item \in Items: bindings[item] = "valid" /\ item \in reviewed
                   /\ phase' = "integrationPassed"
                   /\ UNCHANGED <<snapshot, bindings, reviewed, implementationExists>>
ChangeSnapshot == /\ snapshot = 0
                  /\ snapshot' = 1 /\ reviewed' = {} /\ phase' = "open"
                  /\ bindings' = [item \in Items |-> "stale"]
                  /\ UNCHANGED implementationExists
Next == (\E item \in Items: Inspect(item)) \/ SpecificationPass \/
        StartImplementation \/ IntegrationPass \/ ChangeSnapshot
Spec == Init /\ [][Next]_vars
NoUncoveredIntegration == phase = "integrationPassed" =>
    \A item \in Items: bindings[item] = "valid" /\ item \in reviewed
NoPlannedIntegration == phase = "integrationPassed" => implementationExists
\* A snapshot transition discards all earlier reviews, not only changed nodes.
CurrentReviewOnly == snapshot = 1 /\ phase = "integrationPassed" => reviewed = Items
NeverSpecificationPass == phase # "specificationPassed"
NeverIntegrationPass == phase # "integrationPassed"
=============================================================================
