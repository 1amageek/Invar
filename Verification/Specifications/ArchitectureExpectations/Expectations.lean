/- Independent requirements model for Sources/InvarSkills/SPEC.md WG16-WG19. -/
namespace Expectations

structure Edge where
  source : Nat
  target : Nat
  operation : Nat
  anchor : Nat
  deriving DecidableEq

structure IndexEntry where
  operation : Nat
  anchor : Nat
  deriving DecidableEq

structure RequirementPair where
  subject : Nat
  requirement : Nat
  deriving DecidableEq

structure Section where
  document : Nat
  heading : Nat
  requirements : List Nat
  deriving DecidableEq

structure Baseline where
  reviewed : Bool
  closureResolved : Bool
  subjects : List RequirementPair
  edges : List Edge
  sections : List Section

structure Captured where
  declaredEdges : List Edge
  sourceIndex : List IndexEntry
  observedPairs : List RequirementPair
  selectedSections : List Section
  normalizedInventory : List Nat

def edgeMatches (c : Captured) (e : Edge) : Bool :=
  c.declaredEdges.contains e &&
    c.sourceIndex.contains ⟨e.operation, e.anchor⟩

def architectureMatches (b : Baseline) (c : Captured) : Bool :=
  b.edges.all (edgeMatches c)

def expectedInventory (b : Baseline) : List Nat :=
  b.sections.flatMap Section.requirements

def specificationsMatch (b : Baseline) (c : Captured) : Bool :=
  b.sections.all c.selectedSections.contains &&
    (expectedInventory b).all c.normalizedInventory.contains &&
    c.normalizedInventory.all (expectedInventory b).contains

def pairsMatch (b : Baseline) (c : Captured) : Bool :=
  b.subjects.all c.observedPairs.contains &&
    c.observedPairs.all (fun p => b.subjects.contains p &&
      c.normalizedInventory.contains p.requirement)

def requirementsMatch (b : Baseline) (c : Captured) : Bool :=
  b.reviewed && b.closureResolved && architectureMatches b c && specificationsMatch b c

inductive Decision where
  | requirements
  | integration
  | ready
  | specificationOnly
  deriving DecidableEq

def assess (sourceFree : Bool) (baseline : Option Baseline) (c : Captured) : Decision :=
  if sourceFree then .specificationOnly
  else match baseline with
    | none => .requirements
    | some b => if requirementsMatch b c then
        if pairsMatch b c then .ready else .integration
      else .requirements

/- WG16/WG19: absence of independent authority cannot pass existing inputs. -/
theorem missingBaselineReturnsRequirements (c : Captured) :
    assess false none c = .requirements := by rfl

/- WG16-WG19: an accepted integration needs both independent comparisons. -/
theorem readyRequiresIndependentComparisons (b : Baseline) (c : Captured)
    (accepted : assess false (some b) c = .ready) :
    requirementsMatch b c = true ∧ pairsMatch b c = true := by
  simp only [assess, Bool.false_eq_true, ↓reduceIte] at accepted
  split at accepted
  next requirements =>
    split at accepted
    next pairs => exact ⟨requirements, pairs⟩
    next => contradiction
  next => contradiction

theorem everyExpectedEdgeIsExact (b : Baseline) (c : Captured)
    (matched : architectureMatches b c = true) (e : Edge) (expected : e ∈ b.edges) :
    c.declaredEdges.contains e = true ∧
      c.sourceIndex.contains (IndexEntry.mk e.operation e.anchor) = true := by
  have exactMatch := List.all_eq_true.mp matched e expected
  cases declared : c.declaredEdges.contains e <;>
    cases indexed : c.sourceIndex.contains (IndexEntry.mk e.operation e.anchor) <;>
    simp_all [edgeMatches]

/- WG16: deleting an expected directed send edge fails requirements. -/
theorem missingExpectedEdgeReturnsRequirements (b : Baseline) (c : Captured)
    (e : Edge) (expected : e ∈ b.edges)
    (missing : c.declaredEdges.contains e = false) :
    assess false (some b) c = .requirements := by
  have fails : architectureMatches b c = false := by
    cases checked : architectureMatches b c
    next => rfl
    next =>
      have present := (everyExpectedEdgeIsExact b c checked e expected).1
      rw [missing] at present
      contradiction
  simp [assess, requirementsMatch, fails]

/- WG17: a valid anchor for another operation is insufficient. -/
theorem wrongOperationAnchorReturnsRequirements (b : Baseline) (c : Captured)
    (e : Edge) (expected : e ∈ b.edges)
    (wrong : c.sourceIndex.contains (IndexEntry.mk e.operation e.anchor) = false) :
    assess false (some b) c = .requirements := by
  have fails : architectureMatches b c = false := by
    cases checked : architectureMatches b c
    next => rfl
    next =>
      have present := (everyExpectedEdgeIsExact b c checked e expected).2
      rw [wrong] at present
      contradiction
  simp [assess, requirementsMatch, fails]

/- WG18: pair errors retain their owner after earlier gates pass. -/
theorem wrongObservedPairReturnsIntegration (b : Baseline) (c : Captured)
    (requirements : requirementsMatch b c = true) (pairs : pairsMatch b c = false) :
    assess false (some b) c = .integration := by
  simp [assess, requirements, pairs]

/- WG19: omitting a reviewed subordinate document/section fails requirements. -/
theorem missingSubordinateSpecificationReturnsRequirements (b : Baseline) (c : Captured)
    (s : Section) (required : s ∈ b.sections)
    (missing : c.selectedSections.contains s = false) :
    assess false (some b) c = .requirements := by
  have fails : b.sections.all c.selectedSections.contains = false := by
    cases all : b.sections.all c.selectedSections.contains
    next => rfl
    next =>
      have present := List.all_eq_true.mp all s required
      rw [missing] at present
      contradiction
  simp [assess, requirementsMatch, specificationsMatch, fails]

theorem sourceFreeSpecificationUnaffected (baseline : Option Baseline) (c : Captured) :
    assess true baseline c = .specificationOnly := by rfl

/- Independent, satisfiable witnesses exercise the four required rejections. -/
def baseline : Baseline := ⟨true, true, [⟨1, 10⟩], [⟨1, 2, 7, 100⟩],
  [⟨0, 0, [10]⟩, ⟨1, 0, [11]⟩]⟩
def captured : Captured := ⟨[⟨1, 2, 7, 100⟩], [⟨7, 100⟩, ⟨8, 101⟩], [⟨1, 10⟩],
  [⟨0, 0, [10]⟩, ⟨1, 0, [11]⟩], [10, 11]⟩

theorem validIndependentInputsCanPass : assess false (some baseline) captured = .ready := by decide
theorem omittedSendWitness :
    assess false (some baseline) { captured with declaredEdges := [] } = .requirements := by decide
theorem unrelatedOperationAtValidAnchorWitness :
    captured.sourceIndex.contains (IndexEntry.mk 8 101) = true ∧
    assess false (some baseline) { captured with declaredEdges := [⟨1, 2, 7, 101⟩] } = .requirements := by decide
theorem wrongPairWitness :
    assess false (some baseline) { captured with observedPairs := [⟨1, 11⟩] } = .integration := by decide
theorem omittedSubordinateSpecificationWitness :
    assess false (some baseline) { captured with selectedSections := [⟨0, 0, [10]⟩] } = .requirements := by decide

#print axioms missingBaselineReturnsRequirements
#print axioms readyRequiresIndependentComparisons
#print axioms everyExpectedEdgeIsExact
#print axioms missingExpectedEdgeReturnsRequirements
#print axioms wrongOperationAnchorReturnsRequirements
#print axioms wrongObservedPairReturnsIntegration
#print axioms missingSubordinateSpecificationReturnsRequirements
#print axioms sourceFreeSpecificationUnaffected
#print axioms validIndependentInputsCanPass
#print axioms omittedSendWitness
#print axioms unrelatedOperationAtValidAnchorWitness
#print axioms wrongPairWitness
#print axioms omittedSubordinateSpecificationWitness
end Expectations
