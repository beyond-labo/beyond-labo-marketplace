import Lean
open Lean

--! ここに対象とする入力、観測可能な結果、モデルの外にある前提を書く。
abbrev Input := {{INPUT_TYPE}}
abbrev Output := {{OUTPUT_TYPE}}

def requirements : List String := [{{REQUIREMENT_IDS}}]

--! Lean で証明しない要件の ID、検証方法（"test" か "review"）、内容。なければ空のままにする。
def externalRequirements : List (String × String × String) := [{{EXTERNAL_REQUIREMENTS}}]

--! 許される結果と、必ず守る性質を独立に定義する。
def Spec (i : Input) (o : Output) : Prop := {{CONTRACT}}
def Invariant (i : Input) (o : Output) : Prop := {{SAFETY}}

def Requirement (id : String) (i : Input) (o : Output) : Prop := {{PER_ID_RULES}}

theorem spec_iff_requirements (i : Input) (o : Output) :
    Spec i o ↔ ∀ id ∈ requirements, Requirement id i o := by
  {{PROVE_REQUIREMENT_COVERAGE}}

theorem spec_safe (i : Input) (o : Output) : Spec i o → Invariant i o := by
  {{PROVE_SAFETY}}

theorem spec_total (i : Input) : ∃ o, Spec i o := by
  {{PROVE_EXISTENCE}}

--! 各要件と不変条件が、それぞれ禁止する入出力の具体例を示す。
theorem requirements_nontrivial : ∀ id ∈ requirements, ∃ i o, ¬ Requirement id i o := by
  {{PROVE_EACH_REQUIREMENT_REJECTS}}

theorem invariant_nontrivial : ∃ i o, ¬ Invariant i o := by
  {{PROVE_INVARIANT_REJECTS}}
