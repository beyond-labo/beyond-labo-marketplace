import AuditCommon
import Design

example : ∀ i : Input, ∀ o : Output, checkSpec i o = true ↔ Spec i o := checkSpec_iff
run_cmd auditModule `Design
