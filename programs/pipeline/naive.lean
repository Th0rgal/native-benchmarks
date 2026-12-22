abbrev Input := Array UInt32
abbrev Output := UInt64
def setup (n k : UInt64) : Input := words n fun i => (rnd k i).toUInt32

def pipeline (a : Array UInt32) : UInt64 :=
  (((a.map fun x => x * 3 + 1).filter fun (x : UInt32) => x &&& 5 != 0).map fun (x : UInt32) => x ^^^ (x >>> 7)).foldl
    (fun acc x => acc + x.toUInt64) 0

def run (a : Input) : Output := pipeline a
def digest (r : Output) : UInt64 := r
