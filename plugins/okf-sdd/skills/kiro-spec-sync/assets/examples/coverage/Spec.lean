import Lean
open Lean

--! 入力は参加OKの枠と、確定候補の枠。時刻を15分の枠番号に変換する処理はモデルの外で検査する。
structure Input where
  accepted : List Nat
  requested : List Nat
  deriving FromJson

abbrev Output := Bool
def requirements : List String := ["1.1", "1.2"]

--! 1.1 全枠が承諾済みで、1.2 候補が空でない場合に限り時間条件を満たす。
def Spec (i : Input) (o : Output) : Prop :=
  o = true ↔ i.requested ≠ [] ∧ ∀ t ∈ i.requested, t ∈ i.accepted

--! 空でない場合の全枠判定と、空の場合の拒否を要件IDごとに検査する。
def Requirement (id : String) (i : Input) (o : Output) : Prop :=
  match id with
  | "1.1" => i.requested ≠ [] → (o = true ↔ ∀ t ∈ i.requested, t ∈ i.accepted)
  | "1.2" => i.requested = [] → o = false
  | _ => False

theorem spec_iff_requirements (i : Input) (o : Output) :
    Spec i o ↔ ∀ id ∈ requirements, Requirement id i o := by
  cases o <;> by_cases h : i.requested = [] <;> simp [Spec, requirements, Requirement, h]

--! 本人が承諾していない枠を一つでも含む候補は許可しない。
def Invariant (i : Input) (o : Output) : Prop :=
  ∀ t ∈ i.requested, t ∉ i.accepted → o = false

theorem spec_safe (i : Input) (o : Output) : Spec i o → Invariant i o := by
  intro h t ht absent
  cases o with
  | false => rfl
  | true => exact (absent ((h.mp rfl).2 t ht)).elim

theorem spec_total (i : Input) : ∃ o, Spec i o := by
  by_cases h : i.requested ≠ [] ∧ ∀ t ∈ i.requested, t ∈ i.accepted
  · exact ⟨true, fun _ => h, fun _ => rfl⟩
  · exact ⟨false, by simp [Spec, h]⟩

--! 1.1 は枠2が未承諾の候補、1.2 は空の候補に対する許可を禁止する。
theorem requirements_nontrivial : ∀ id ∈ requirements, ∃ i o, ¬ Requirement id i o := by
  intro id h
  simp [requirements] at h
  rcases h with rfl | rfl
  · exact ⟨⟨[1], [1, 2]⟩, true, by simp [Requirement]⟩
  · exact ⟨⟨[], []⟩, true, by simp [Requirement]⟩

theorem invariant_nontrivial : ∃ i o, ¬ Invariant i o :=
  ⟨⟨[1], [1, 2]⟩, true, by simp [Invariant]⟩
