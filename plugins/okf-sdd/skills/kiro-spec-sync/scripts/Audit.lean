import AuditCommon
import Spec
open Lean

-- These declarations check the actual proposition, not just the name of a theorem.
example : ∀ i : Input, ∀ o : Output, Spec i o → Invariant i o := spec_safe
example : ∀ i : Input, ∃ o : Output, Spec i o := spec_total
example : ∀ i : Input, ∀ o : Output,
    Spec i o ↔ ∀ id ∈ requirements, Requirement id i o := spec_iff_requirements
-- A contract that forbids nothing must not pass.
example : ∀ id ∈ requirements, ∃ i : Input, ∃ o : Output, ¬ Requirement id i o :=
  requirements_nontrivial
example : ∃ i : Input, ∃ o : Output, ¬ Invariant i o := invariant_nontrivial
example : FromJson Input := inferInstance
example : FromJson Output := inferInstance
#check (requirements : List String)
#eval IO.println ("REQUIREMENTS " ++ (toJson requirements).compress)

run_cmd auditModule `Spec
