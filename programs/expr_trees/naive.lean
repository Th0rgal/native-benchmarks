inductive Expr where
  | lit (v : UInt32)
  | add (l r : Expr)
  | mul (l r : Expr)
abbrev Input := Expr
abbrev Output := Expr

def build (seed : UInt64) : Nat → UInt64 → Expr
  | 0, id => .lit (rnd seed id).toUInt32
  | d + 1, id =>
    let l := build seed d (2 * id)
    let r := build seed d (2 * id + 1)
    if rnd seed id &&& 1 == 0 then .add l r else .mul l r
def setup (n k : UInt64) : Input := build k n.toNat 1

/-- Mirror the tree and rewrite every literal. -/
def pass : Expr → Expr
  | .lit v => .lit (v * 3 + 1)
  | .add l r => .add (pass r) (pass l)
  | .mul l r => .mul (pass r) (pass l)

def run (t : Input) : Output := Nat.fold 8 (fun _ _ t => pass t) t
def digest (r : Output) : UInt64 := go dig0 r
where go (h : UInt64) : Expr → UInt64
  | .lit v => dig h v.toUInt64
  | .add l r => go (go (dig h 1) l) r
  | .mul l r => go (go (dig h 2) l) r
