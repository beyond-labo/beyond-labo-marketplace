import Spec

--! どの観測値を渡すか、実装と独立した判定手順を説明する。
def checkSpec (i : Input) (o : Output) : Bool := {{DECISION}}

theorem checkSpec_iff (i : Input) (o : Output) :
    checkSpec i o = true ↔ Spec i o := by
  {{PROVE_EQUIVALENCE}}
