abbrev Input := ByteArray
abbrev Output := UInt32
def setup (n k : UInt64) : Input := bytes n fun i => (rnd k i).toUInt8

def crcByte (c : UInt32) (b : UInt8) : UInt32 :=
  Nat.fold 8 (fun _ _ c => if c &&& 1 == 1 then (c >>> 1) ^^^ 0x82f63b78 else c >>> 1) (c ^^^ b.toUInt32)

def crc32c (a : ByteArray) : UInt32 := ~~~(a.size.fold (fun i h c => crcByte c a[i]) 0xffffffff)

def run (a : Input) : Output := crc32c a
def digest (r : Output) : UInt64 := r.toUInt64
