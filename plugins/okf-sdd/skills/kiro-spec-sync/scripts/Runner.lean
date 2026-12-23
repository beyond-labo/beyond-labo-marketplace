import Audit
import Spec
import Design
open Lean

def main : IO Unit := do
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match _root_.SddAudit.verifyRow _root_.checkSpec line with
    | .ok pass => IO.println (toJson pass).compress
    | .error message => throw (IO.userError message)
