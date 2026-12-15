import Tasks
open Lean

#check (tasks : List (String × List String × List String × String))
#eval IO.println ("TASKS " ++ (toJson tasks).compress)
run_cmd do
  for ax in ← Lean.collectAxioms ``tasks do
    unless [``propext, ``Classical.choice, ``Quot.sound].contains ax do
      throwError "Unapproved axiom {ax} in tasks"
