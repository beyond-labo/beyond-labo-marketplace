import Design

--! DBとクライアントに同じ候補を渡し、両者の結果を独立に検査する。
def tasks : List (String × List String × List String × String) := [
  ("1", ["1.1", "1.2"], [], "空・部分一致・全体一致の固定例で判定を検証"),
  ("2", ["1.1", "1.2"], ["1"], "生成入力を実装へ与え、返り値を oracle と照合")
]
