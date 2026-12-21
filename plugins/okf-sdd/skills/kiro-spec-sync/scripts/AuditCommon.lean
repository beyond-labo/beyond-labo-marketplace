import Lean
open Lean Elab Command

/-- Inspect compiled constants, so comments, strings and identifiers cannot confuse the check. -/
def auditModule (module : Name) (required : List Name := []) : CommandElabM Unit := do
  let env ← getEnv
  let some idx := env.getModuleIdx? module | throwError "missing module {module}"
  for name in required do
    unless env.getModuleIdxFor? name == some idx do
      throwError "{name} must be declared in {module}"
  for name in env.header.moduleData[idx.toNat]!.constNames do
    -- Nothing can be proved about the value of an opaque constant (including `partial def`).
    let opaqueValue := env.find? name matches some (.opaqueInfo _)
    if isExtern env name || ((Compiler.getImplementedBy? env name).isSome && !opaqueValue) then
      throwError "unsupported runtime replacement: {name}"
    for ax in ← collectAxioms name do
      unless [``propext, ``Classical.choice, ``Quot.sound].contains ax do
        throwError "Unapproved axiom {ax} in {name}"
