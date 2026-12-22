abbrev Input := Array Int32
abbrev Output := Int64
def setup (n k : UInt64) : Input :=
  n.toNat.fold (fun i _ a => a.push ((rnd k i.toUInt64 % 2001).toUInt32.toInt32 - 1000)) (Array.emptyWithCapacity n.toNat)

/-- Best of `best` and every sum of `a` from the current start up to `j` or later; `s` is the running sum. -/
def bestFrom (a : Array Int32) (j : Nat) (s best : Int64) : Int64 :=
  if h : j < a.size then
    let s := s + a[j].toInt64
    bestFrom a (j + 1) s (if s > best then s else best)
  else best

def maxSubarray (a : Array Int32) : Int64 :=
  a.size.fold (fun i _ best => bestFrom a i 0 best) 0

def run (a : Input) : Output := maxSubarray a
def digest (r : Output) : UInt64 := r.toUInt64
