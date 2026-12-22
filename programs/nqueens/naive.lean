abbrev Input := UInt32
abbrev Output := UInt64
def setup (n _k : UInt64) : Input := n.toUInt32

/-- `c` is not attacked by the placed queens, most recent first; `d` is the row distance. -/
def safe (c d : UInt32) : List UInt32 → Bool
  | [] => true
  | q :: qs => q != c && q + d != c && q != c + d && safe c (d + 1) qs

def place (n : UInt32) : Nat → List UInt32 → UInt64
  | 0, _ => 1
  | rows + 1, qs => n.toNat.fold (fun c _ acc =>
      if safe c.toUInt32 1 qs then acc + place n rows (c.toUInt32 :: qs) else acc) 0

def run (n : Input) : Output := place n n.toNat []
def digest (r : Output) : UInt64 := r
