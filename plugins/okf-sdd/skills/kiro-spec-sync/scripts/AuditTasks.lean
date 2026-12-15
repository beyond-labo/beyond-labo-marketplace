import AuditCommon
import Tasks
open Lean

#check (tasks : List (String × List String × List String × String))
#eval IO.println ("TASKS " ++ (toJson tasks).compress)
run_cmd auditModule `Tasks
