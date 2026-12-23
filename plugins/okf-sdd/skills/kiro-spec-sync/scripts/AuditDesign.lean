import Audit
import Spec
import Design

example : _root_.SddAudit.equivalent _root_.checkSpec := _root_.checkSpec_iff
run_cmd auditModule `Design [``checkSpec, ``checkSpec_iff]
