import Spec

--! アプリ側で計算した真偽値を受け取り、枠ごとの包含判定と照合する。
def checkSpec (i : Input) (o : Output) : Bool :=
  o == (!i.requested.isEmpty && i.requested.all (fun t => decide (t ∈ i.accepted)))

theorem checkSpec_iff (i : Input) (o : Output) :
    checkSpec i o = true ↔ Spec i o := by
  cases o <;> simp [checkSpec, Spec, Bool.eq_false_iff, List.all_eq_true]
  grind
