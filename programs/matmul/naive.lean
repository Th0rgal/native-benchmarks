structure Input where
  n : Nat
  a : Array UInt32
  b : Array UInt32
abbrev Output := Array UInt32
def setup (n k : UInt64) : Input where
  n := n.toNat
  a := words (n * n) fun i => (rnd (2 * k) i).toUInt32
  b := words (n * n) fun i => (rnd (2 * k + 1) i).toUInt32

/-- Product of two row-major `n × n` matrices. -/
def matmul (n : Nat) (a b : Array UInt32) : Array UInt32 :=
  n.fold (fun i _ out =>
    n.fold (fun j _ out =>
      out.push (n.fold (fun k _ acc => acc + a[i * n + k]! * b[k * n + j]!) 0)) out)
    (Array.emptyWithCapacity (n * n))

def run (x : Input) : Output := matmul x.n x.a x.b
def digest (r : Output) : UInt64 := digWords r
