import AuditCommon
import Spec
open Lean Elab Command

-- These declarations check the actual proposition, not just the name of a theorem.
example : ∀ i : Input, ∀ o : Output, Spec i o → Invariant i o := spec_safe
example : ∀ i : Input, ∃ o : Output, Spec i o := spec_total
example : ∀ i : Input, ∀ o : Output,
    Spec i o ↔ ∀ id ∈ requirements, Requirement id i o := spec_iff_requirements
-- A contract that forbids nothing must not pass.
example : ∀ id ∈ requirements, ∃ i : Input, ∃ o : Output, ¬ Requirement id i o :=
  requirements_nontrivial
example : ∃ i : Input, ∃ o : Output, ¬ Invariant i o := invariant_nontrivial
-- Bind the proposition and the JSON decoders before importing Design.
def SddAudit.equivalent (check : Input → Output → Bool) : Prop :=
  ∀ i : Input, ∀ o : Output, check i o = true ↔ Spec i o

def SddAudit.verifyRow (check : Input → Output → Bool) (line : String) : Except String Bool := do
  let row ← Json.parse line
  let i : Input ← fromJson? (← row.getObjVal? "input")
  let o : Output ← fromJson? (← row.getObjVal? "output")
  return check i o

#check (requirements : List String)
#eval IO.println ("REQUIREMENTS " ++ (toJson requirements).compress)
-- Optional: requirement IDs that a test or a review verifies outside Lean.
run_cmd do
  if (← getEnv).contains `externalRequirements then
    elabCommand (← `(#eval IO.println ("EXTERNAL " ++
      (toJson (externalRequirements : List (String × String × String))).compress)))
  else
    logInfo "EXTERNAL []"

run_cmd auditModule `Spec [``Input, ``Output, ``Spec]
