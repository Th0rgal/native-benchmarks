abbrev Input := Array UInt32
abbrev Output := Array UInt32
def setup (n k : UInt64) : Input := words n fun i => (rnd k i).toUInt32

def compact (a : Array UInt32) : Array UInt32 := a.filter fun x => x % 3 == 0

def run (a : Input) : Output := compact a
def digest (r : Output) : UInt64 := r.foldl (fun h x => dig h x.toUInt64) (dig dig0 r.size.toUInt64)
