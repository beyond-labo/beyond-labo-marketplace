import Design
open Lean

example : ∀ i : Input, ∀ o : Output, checkSpec i o = true ↔ Spec i o := checkSpec_iff
run_cmd do
  for ax in ← Lean.collectAxioms ``checkSpec_iff do
    unless [``propext, ``Classical.choice, ``Quot.sound].contains ax do
      throwError "Unapproved axiom {ax} in checkSpec_iff"
