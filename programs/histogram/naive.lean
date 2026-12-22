abbrev Input := ByteArray
abbrev Output := Array UInt32
def setup (n k : UInt64) : Input :=
  bytes n fun i => (rnd k i % 256 * (rnd k i / 256 % 256) / 256).toUInt8

def count (a : ByteArray) (b : UInt8) : UInt32 :=
  a.size.fold (fun i h c => if a[i] == b then c + 1 else c) 0

def histogram (a : ByteArray) : Array UInt32 := (Array.range 256).map fun (b : Nat) => count a b.toUInt8

def run (a : Input) : Output := histogram a
def digest (r : Output) : UInt64 := digWords r
