import Spec
open Lean

-- These declarations check the actual proposition, not just the name of a theorem.
example : ∀ i : Input, ∀ o : Output, Spec i o → Invariant i o := spec_safe
example : ∀ i : Input, ∃ o : Output, Spec i o := spec_total
example : ∀ i : Input, ∀ o : Output,
    Spec i o ↔ ∀ id ∈ requirements, Requirement id i o := spec_iff_requirements
example : FromJson Input := inferInstance
example : FromJson Output := inferInstance
#check (requirements : List String)
#eval IO.println ("REQUIREMENTS " ++ (toJson requirements).compress)

run_cmd do
  for name in [``spec_safe, ``spec_total, ``spec_iff_requirements, ``requirements] do
    for ax in ← Lean.collectAxioms name do
      unless [``propext, ``Classical.choice, ``Quot.sound].contains ax do
        throwError "Unapproved axiom {ax} in {name}"
