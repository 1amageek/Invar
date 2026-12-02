/- Manually derived from the Python/native WG15 architecture eligibility guards.
   This model starts after JSON decoding and checked source-location observations.
   It does not certify the capture producer or source-to-model translation. -/
namespace ImplementationTrace

inductive Kind where
  | system | person | runtime | resource | relationship
  deriving DecidableEq

structure Subject where
  id : Nat
  kind : Kind

structure Row where
  id : Nat
  requirements : List Nat
  requirementsNonempty : Bool
  requirementsWithinReview : Bool
  ownedMatches : Bool
  dependenciesMatch : Bool
  directedEndpointsMatch : Bool
  entryIDMatches : Bool
  evidenceInReviewInputs : Bool
  readableCurrentLocation : Bool
  positiveExistingLine : Bool
  runtimeEntryResolved : Bool
  runtimeLocationMatches : Bool
  runtimeLineOverlaps : Bool
  citationMatches : Bool
  relationshipImplementationEvidence : Bool

structure Review where
  workspaceMatches : Bool
  snapshotMatches : Bool
  passedAndBound : Bool
  sealedTraceReference : Bool
  nonemptyUniqueRows : Bool
  rows : List Row

structure RowAccepted (subject : Subject) (row : Row) : Prop where
  identity : row.id = subject.id
  requirements : row.requirementsNonempty = true ∧ row.requirementsWithinReview = true
  owned : row.ownedMatches = true
  dependencies : row.dependenciesMatch = true
  direction : row.directedEndpointsMatch = true
  entryIdentity : row.entryIDMatches = true
  location : row.evidenceInReviewInputs = true ∧ row.readableCurrentLocation = true ∧ row.positiveExistingLine = true
  runtime : subject.kind = .runtime → row.runtimeEntryResolved = true ∧ row.runtimeLocationMatches = true ∧ row.runtimeLineOverlaps = true
  boundary : subject.kind ≠ .runtime → row.citationMatches = true
  relationship : subject.kind = .relationship → row.relationshipImplementationEvidence = true

structure ReviewAccepted (review : Review) : Prop where
  workspace : review.workspaceMatches = true
  snapshot : review.snapshotMatches = true
  basis : review.passedAndBound = true
  sealedTrace : review.sealedTraceReference = true
  uniqueRows : review.nonemptyUniqueRows = true

/-- Set-union coverage preserves independent reviews of the same subject. -/
def observed (subject : Subject) (review : Review) : Prop :=
  ReviewAccepted review ∧ ∃ row ∈ review.rows, RowAccepted subject row

structure IntegrationPassed (subjects : List Subject) (required : List Nat) (reviews : List Review) : Prop where
  nonempty : subjects ≠ []
  coverage : ∀ subject ∈ subjects, ∃ review ∈ reviews, observed subject review
  requirementCoverage : ∀ requirement ∈ required, ∃ subject ∈ subjects, ∃ review ∈ reviews, ∃ row ∈ review.rows, observed subject review ∧ RowAccepted subject row ∧ requirement ∈ row.requirements

theorem everyIndexedSubjectCovered (subjects : List Subject) (required : List Nat) (reviews : List Review)
    (passed : IntegrationPassed subjects required reviews) (subject : Subject)
    (present : subject ∈ subjects) :
    ∃ review ∈ reviews, observed subject review := passed.coverage subject present

theorem staleReviewCannotContribute (subject : Subject) (review : Review)
    (stale : review.snapshotMatches = false) : ¬ observed subject review := by
  intro accepted
  have same := accepted.1.snapshot
  rw [stale] at same
  exact Bool.noConfusion same

theorem mismatchedWorkspaceCannotContribute (subject : Subject) (review : Review)
    (other : review.workspaceMatches = false) : ¬ observed subject review := by
  intro accepted
  have same := accepted.1.workspace
  rw [other] at same
  exact Bool.noConfusion same

theorem runtimeRequiresResolvedEntry (subject : Subject) (row : Row)
    (accepted : RowAccepted subject row) (runtime : subject.kind = .runtime) :
    row.runtimeEntryResolved = true ∧ row.runtimeLocationMatches = true ∧ row.runtimeLineOverlaps = true :=
  accepted.runtime runtime

theorem dependencyCannotBecomeOwnership (subject : Subject) (row : Row)
    (accepted : RowAccepted subject row) :
    row.ownedMatches = true ∧ row.dependenciesMatch = true := ⟨accepted.owned, accepted.dependencies⟩

theorem relationshipRequiresDirectionAndImplementation (subject : Subject) (row : Row)
    (accepted : RowAccepted subject row) (relationship : subject.kind = .relationship) :
    row.directedEndpointsMatch = true ∧ row.relationshipImplementationEvidence = true :=
  ⟨accepted.direction, accepted.relationship relationship⟩

theorem missingSubjectPreventsIntegration (subjects : List Subject) (required : List Nat) (reviews : List Review)
    (subject : Subject) (present : subject ∈ subjects)
    (missing : ∀ review ∈ reviews, ¬ observed subject review) :
    ¬ IntegrationPassed subjects required reviews := by
  intro passed
  obtain ⟨review, member, accepted⟩ := passed.coverage subject present
  exact missing review member accepted

theorem everyGoverningRequirementObserved (subjects : List Subject) (required : List Nat) (reviews : List Review)
    (passed : IntegrationPassed subjects required reviews) (requirement : Nat)
    (present : requirement ∈ required) :
    ∃ subject ∈ subjects, ∃ review ∈ reviews, ∃ row ∈ review.rows,
      observed subject review ∧ RowAccepted subject row ∧ requirement ∈ row.requirements :=
  passed.requirementCoverage requirement present

theorem unsealedTraceCannotContribute (subject : Subject) (review : Review)
    (unsealed : review.sealedTraceReference = false) : ¬ observed subject review := by
  intro accepted
  have bound := accepted.1.sealedTrace
  rw [unsealed] at bound
  exact Bool.noConfusion bound

#print axioms unsealedTraceCannotContribute
#print axioms everyGoverningRequirementObserved
#print axioms everyIndexedSubjectCovered
#print axioms staleReviewCannotContribute
#print axioms mismatchedWorkspaceCannotContribute
#print axioms runtimeRequiresResolvedEntry
#print axioms dependencyCannotBecomeOwnership
#print axioms relationshipRequiresDirectionAndImplementation
#print axioms missingSubjectPreventsIntegration
end ImplementationTrace
