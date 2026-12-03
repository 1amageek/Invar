import Lean

/- Manually derived from the reviewed Python/native requirement-first routing.
   The projection fixes other receipt, source-location and snapshot checks valid. -/
namespace Routing

structure Pair where
  subject : Nat
  requirement : Nat
  deriving DecidableEq

inductive Owner where
  | requirements | integration | ready
  deriving DecidableEq

def exactPairs (expected observed : List Pair) : Bool :=
  expected.all observed.contains && observed.all expected.contains

def assess (baseline edge operation specifications : Bool)
    (expected observed : List Pair) : Owner :=
  if baseline && edge && operation && specifications then
    if exactPairs expected observed then .ready else .integration
  else .requirements

theorem absentBaselineReturnsRequirements (edge operation specifications : Bool)
    (expected observed : List Pair) :
    assess false edge operation specifications expected observed = .requirements := by
  simp [assess]

theorem absentEdgeReturnsRequirements (baseline operation specifications : Bool)
    (expected observed : List Pair) :
    assess baseline false operation specifications expected observed = .requirements := by
  simp [assess]

theorem wrongOperationReturnsRequirements (baseline edge specifications : Bool)
    (expected observed : List Pair) :
    assess baseline edge false specifications expected observed = .requirements := by
  simp [assess]

theorem absentSpecificationReturnsRequirements (baseline edge operation : Bool)
    (expected observed : List Pair) :
    assess baseline edge operation false expected observed = .requirements := by
  simp [assess]

theorem wrongPairReturnsIntegration (expected observed : List Pair)
    (mismatch : exactPairs expected observed = false) :
    assess true true true true expected observed = .integration := by
  simp [assess, mismatch]

theorem readyRequiresExactIndependentPairs (baseline edge operation specifications : Bool)
    (expected observed : List Pair)
    (ready : assess baseline edge operation specifications expected observed = .ready) :
    (baseline && edge && operation && specifications) = true ∧ exactPairs expected observed = true := by
  unfold assess at ready
  split at ready
  next requirements =>
    split at ready
    next pairs => exact ⟨requirements, pairs⟩
    next => contradiction
  next => contradiction

def expected : List Pair := [⟨0, 0⟩, ⟨1, 1⟩]

def observed (mask : Nat) : List Pair :=
  (List.range 4).filterMap fun index =>
    if mask.testBit index then some ⟨index / 2, index % 2⟩ else none

def project (baseline edge operation specifications : Bool) (mask : Nat) : Owner :=
  assess baseline edge operation specifications expected (observed mask)

theorem validWitness : project true true true true 9 = .ready := by decide

theorem swappedWitness :
    ((observed 6).map Pair.subject).contains 0 = true ∧
    ((observed 6).map Pair.subject).contains 1 = true ∧
    ((observed 6).map Pair.requirement).contains 0 = true ∧
    ((observed 6).map Pair.requirement).contains 1 = true ∧
    project true true true true 6 = .integration := by decide

#print axioms absentBaselineReturnsRequirements
#print axioms absentEdgeReturnsRequirements
#print axioms wrongOperationReturnsRequirements
#print axioms absentSpecificationReturnsRequirements
#print axioms wrongPairReturnsIntegration
#print axioms readyRequiresExactIndependentPairs
#print axioms validWitness
#print axioms swappedWitness
end Routing

def main (arguments : List String) : IO Unit := do
  let some path := arguments.head? | throw (IO.userError "Expected vector input")
  let input ← IO.FS.readFile path
  let json ← match Lean.Json.parse input with
    | .ok value => pure value
    | .error error => throw (IO.userError error)
  let vectors ← match json.getArr? with
    | .ok value => pure value
    | .error error => throw (IO.userError error)
  let result ← vectors.mapM fun vector => do
    let readBool (field : String) : IO Bool :=
      match vector.getObjValAs? Bool field with
      | .ok value => pure value
      | .error error => throw (IO.userError error)
    let baseline ← readBool "baseline"
    let edge ← readBool "edge"
    let operation ← readBool "operation"
    let specifications ← readBool "specifications"
    let mask ← match vector.getObjValAs? Nat "pairs" with
      | .ok value => pure value
      | .error error => throw (IO.userError error)
    if mask >= 16 then throw (IO.userError "Unsupported pair projection")
    let owner := Routing.project baseline edge operation specifications mask
    return Lean.Json.str (match owner with
      | .requirements => "requirements"
      | .integration => "integration"
      | .ready => "ready")
  IO.println (Lean.Json.compress (.arr result))
