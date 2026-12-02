/- Sources/InvarSkills/SPEC.md WG15: quantified coverage and typed navigation. -/
namespace ArchitectureTrace

inductive Relation where
  | owns
  | dependsOn
  deriving DecidableEq

structure Binding where
  snapshot : Nat
  reviewed : Bool
  sourceDigestMatches : Bool
  typedEntryMatches : Bool
  indexedMatches : Nat
  implementedRuntime : Bool
  boundaryEvidence : Bool
  navigationObserved : Bool
  declaredRelation : Relation
  observedRelation : Relation

def qualified (current : Nat) (b : Binding) : Prop :=
  b.snapshot = current ∧ b.reviewed = true ∧
  b.sourceDigestMatches = true ∧ b.navigationObserved = true ∧
  b.declaredRelation = b.observedRelation ∧
  (if b.implementedRuntime then
    b.typedEntryMatches = true ∧ b.indexedMatches = 1
   else b.boundaryEvidence = true)

def integrationPassed (current : Nat) (declared : List Nat)
    (binding : Nat → Binding) (hasImplementation : Bool) : Prop :=
  hasImplementation = true ∧ ∀ item ∈ declared, qualified current (binding item)

theorem everyDeclaredItemCovered (current : Nat) (declared : List Nat)
    (binding : Nat → Binding) (implemented : Bool)
    (passed : integrationPassed current declared binding implemented)
    (item : Nat) (present : item ∈ declared) :
    qualified current (binding item) := passed.2 item present

theorem staleBindingCannotPass (current : Nat) (declared : List Nat)
    (binding : Nat → Binding) (implemented : Bool) (item : Nat)
    (present : item ∈ declared) (stale : (binding item).snapshot ≠ current) :
    ¬ integrationPassed current declared binding implemented := by
  intro passed
  exact stale (passed.2 item present).1

theorem runtimeEntryMustBeUnique (current : Nat) (b : Binding)
    (covered : qualified current b) (runtime : b.implementedRuntime = true) :
    b.typedEntryMatches = true ∧ b.indexedMatches = 1 := by
  have entry := covered.2.2.2.2.2
  simpa [runtime] using entry

theorem dependencyCannotMasqueradeAsOwnership (current : Nat) (b : Binding)
    (covered : qualified current b) (dependency : b.declaredRelation = .dependsOn) :
    b.observedRelation ≠ .owns := by
  have same := covered.2.2.2.2.1
  rw [dependency] at same
  rw [← same]
  exact Relation.noConfusion

theorem sourceFreeCannotPassIntegration (current : Nat) (declared : List Nat)
    (binding : Nat → Binding) :
    ¬ integrationPassed current declared binding false := by
  intro passed
  exact Bool.noConfusion passed.1

#print axioms everyDeclaredItemCovered
#print axioms staleBindingCannotPass
#print axioms runtimeEntryMustBeUnique
#print axioms dependencyCannotMasqueradeAsOwnership
#print axioms sourceFreeCannotPassIntegration
end ArchitectureTrace
