import Lean

--! この制約を適用する範囲と根拠を説明する。
def policy (value : {{TYPE}}) : Prop := {{RULE}}
theorem policy_witness : ∃ value, policy value := by
  {{PROOF}}
