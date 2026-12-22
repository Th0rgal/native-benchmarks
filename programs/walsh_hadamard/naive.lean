abbrev Input := Array UInt32
abbrev Output := Array UInt32
def setup (n k : UInt64) : Input := words n fun i => (rnd k i).toUInt32

/-- Parity of the set bits of `x`. -/
def parity (x : UInt64) : Bool :=
  let x := x ^^^ (x >>> 32)
  let x := x ^^^ (x >>> 16)
  let x := x ^^^ (x >>> 8)
  let x := x ^^^ (x >>> 4)
  let x := x ^^^ (x >>> 2)
  let x := x ^^^ (x >>> 1)
  x &&& 1 == 1

def walshHadamard (a : Array UInt32) : Array UInt32 :=
  a.size.fold (fun i _ out =>
    out.push (a.size.fold (fun j _ acc =>
      if parity (i.toUInt64 &&& j.toUInt64) then acc - a[j] else acc + a[j]) 0))
    (Array.emptyWithCapacity a.size)

def run (a : Input) : Output := walshHadamard a
def digest (r : Output) : UInt64 := digWords r
