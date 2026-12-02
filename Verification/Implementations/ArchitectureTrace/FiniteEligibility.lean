import Lean
import ImplementationTrace

open Lean ImplementationTrace

namespace FiniteEligibility

def rowConditions (subject : Subject) (row : Row) : Prop :=
  row.id = subject.id ∧
  (row.requirementsNonempty = true ∧ row.requirementsWithinReview = true) ∧
  row.ownedMatches = true ∧ row.dependenciesMatch = true ∧
  row.directedEndpointsMatch = true ∧ row.entryIDMatches = true ∧
  (row.evidenceInReviewInputs = true ∧ row.readableCurrentLocation = true ∧ row.positiveExistingLine = true) ∧
  (subject.kind = .runtime → row.runtimeEntryResolved = true ∧ row.runtimeLocationMatches = true ∧ row.runtimeLineOverlaps = true) ∧
  (subject.kind ≠ .runtime → row.citationMatches = true) ∧
  (subject.kind = .relationship → row.relationshipImplementationEvidence = true)

theorem rowConditionsIff (subject : Subject) (row : Row) :
    rowConditions subject row ↔ RowAccepted subject row := by
  constructor
  · rintro ⟨identity, requirements, owned, dependencies, direction, entryIdentity, location, runtime, boundary, relationship⟩
    exact ⟨identity, requirements, owned, dependencies, direction, entryIdentity, location, runtime, boundary, relationship⟩
  · intro accepted
    exact ⟨accepted.identity, accepted.requirements, accepted.owned, accepted.dependencies,
      accepted.direction, accepted.entryIdentity, accepted.location, accepted.runtime,
      accepted.boundary, accepted.relationship⟩

instance (subject : Subject) (row : Row) : Decidable (rowConditions subject row) := by
  unfold rowConditions
  infer_instance

instance (subject : Subject) (row : Row) : Decidable (RowAccepted subject row) :=
  decidable_of_iff (rowConditions subject row) (rowConditionsIff subject row)

def reviewConditions (review : Review) : Prop :=
  review.workspaceMatches = true ∧ review.snapshotMatches = true ∧
  review.passedAndBound = true ∧ review.sealedTraceReference = true ∧ review.nonemptyUniqueRows = true

theorem reviewConditionsIff (review : Review) : reviewConditions review ↔ ReviewAccepted review := by
  constructor
  · rintro ⟨workspace, snapshot, basis, sealedTrace, uniqueRows⟩
    exact ⟨workspace, snapshot, basis, sealedTrace, uniqueRows⟩
  · intro accepted
    exact ⟨accepted.workspace, accepted.snapshot, accepted.basis, accepted.sealedTrace, accepted.uniqueRows⟩

instance (review : Review) : Decidable (reviewConditions review) := by
  unfold reviewConditions
  infer_instance

instance (review : Review) : Decidable (ReviewAccepted review) :=
  decidable_of_iff (reviewConditions review) (reviewConditionsIff review)

def observedEval (subject : Subject) (review : Review) : Bool :=
  decide (ReviewAccepted review) && review.rows.any (fun row => decide (RowAccepted subject row))

theorem observedEvalIff (subject : Subject) (review : Review) :
    observedEval subject review = true ↔ observed subject review := by
  simp [observedEval, observed, List.any_eq_true]

def integrationEval (subjects : List Subject) (required : List Nat) (reviews : List Review) : Bool :=
  !subjects.isEmpty &&
  subjects.all (fun subject => reviews.any (fun review => observedEval subject review)) &&
  required.all (fun requirement => subjects.any (fun subject => reviews.any (fun review =>
    review.rows.any (fun row => observedEval subject review && decide (RowAccepted subject row) &&
      row.requirements.contains requirement))))

theorem integrationConditionsIff (subjects : List Subject) (required : List Nat) (reviews : List Review) :
    (subjects ≠ [] ∧
      (∀ subject ∈ subjects, ∃ review ∈ reviews, observed subject review) ∧
      (∀ requirement ∈ required, ∃ subject ∈ subjects, ∃ review ∈ reviews, ∃ row ∈ review.rows,
        observed subject review ∧ RowAccepted subject row ∧ requirement ∈ row.requirements)) ↔
      IntegrationPassed subjects required reviews := by
  constructor
  · rintro ⟨nonempty, coverage, requirementCoverage⟩
    exact ⟨nonempty, coverage, requirementCoverage⟩
  · intro passed
    exact ⟨passed.nonempty, passed.coverage, passed.requirementCoverage⟩

theorem evaluatorMatchesModel (subjects : List Subject) (required : List Nat) (reviews : List Review) :
    integrationEval subjects required reviews = true ↔ IntegrationPassed subjects required reviews := by
  rw [← integrationConditionsIff]
  simp [integrationEval, observedEvalIff, List.all_eq_true, List.any_eq_true, and_assoc]

/-- Projects only the reviewed concrete normalized shapes, not arbitrary JSON/source inputs. -/
def project (kind : Nat) (flags : Array Bool) : Bool := Id.run do
  let subject : Subject := {id := 1, kind := if kind == 0 then .runtime else if kind == 1 then .resource else .relationship}
  let requirements := if flags[5]! then (if flags[6]! then (if flags[10]! then [1, 2] else [1]) else [3]) else []
  let row : Row := {
    id := 1, requirements := requirements,
    requirementsNonempty := flags[5]!, requirementsWithinReview := flags[6]!,
    ownedMatches := flags[2]!, dependenciesMatch := flags[3]!,
    directedEndpointsMatch := if kind == 2 then flags[4]! else true,
    entryIDMatches := if kind == 2 then true else flags[4]!,
    evidenceInReviewInputs := flags[7]!, readableCurrentLocation := true,
    positiveExistingLine := flags[8]!, runtimeEntryResolved := true,
    runtimeLocationMatches := true, runtimeLineOverlaps := true,
    citationMatches := true, relationshipImplementationEvidence := true}
  let review : Review := {
    workspaceMatches := flags[0]!, snapshotMatches := flags[1]!, passedAndBound := true,
    sealedTraceReference := true, nonemptyUniqueRows := flags[9]!,
    rows := if flags[9]! then [row] else []}
  return integrationEval [subject] [1, 2] [review]

#print axioms evaluatorMatchesModel
end FiniteEligibility

def main (arguments : List String) : IO Unit := do
  let some path := arguments.head? | throw (IO.userError "Expected finite vector path")
  let text ← IO.FS.readFile path
  let json ← match Json.parse text with
    | .ok value => pure value
    | .error error => throw (IO.userError error)
  let vectors ← match json.getArr? with
    | .ok value => pure value
    | .error error => throw (IO.userError error)
  let results ← vectors.mapM fun vector => do
    let kind ← match vector.getObjValAs? Nat "kind" with
      | .ok value => pure value
      | .error error => throw (IO.userError error)
    let flags ← match vector.getObjValAs? (Array Bool) "flags" with
      | .ok value => pure value
      | .error error => throw (IO.userError error)
    if flags.size != 11 || kind > 2 then throw (IO.userError "Unsupported finite projection")
    return Json.bool (FiniteEligibility.project kind flags)
  IO.println (Json.compress (.arr results))
