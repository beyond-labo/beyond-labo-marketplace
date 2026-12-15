import Design
open Lean

def verifyRow (line : String) : Except String Bool := do
  let row ← Json.parse line
  let i : Input ← fromJson? (← row.getObjVal? "input")
  let o : Output ← fromJson? (← row.getObjVal? "output")
  return checkSpec i o

def main : IO Unit := do
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match verifyRow line with
    | .ok pass => IO.println (toJson pass).compress
    | .error message => throw (IO.userError message)
