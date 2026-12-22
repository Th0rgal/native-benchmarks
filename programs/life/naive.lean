structure Input where
  n : Nat
  cells : ByteArray
abbrev Output := ByteArray
def setup (n k : UInt64) : Input where
  n := n.toNat
  cells := bytes (n * n) fun i => (rnd k i &&& 1).toUInt8

/-- Live neighbours of `(x, y)` on the `n × n` torus. -/
def neighbours (n : Nat) (g : ByteArray) (x y : Nat) : UInt8 :=
  Nat.fold 3 (fun dy _ c =>
    Nat.fold 3 (fun dx _ c =>
      if dy != 1 || dx != 1 then c + g.get! ((y + n + dy - 1) % n * n + (x + n + dx - 1) % n) else c) c) 0

def step (n : Nat) (g : ByteArray) : ByteArray :=
  n.fold (fun y _ out =>
    n.fold (fun x _ out =>
      let c := neighbours n g x y
      out.push (if c == 3 || (c == 2 && g.get! (y * n + x) == 1) then 1 else 0)) out)
    (ByteArray.emptyWithCapacity (n * n))

def life (n : Nat) (g : ByteArray) : ByteArray := Nat.fold 8 (fun _ _ g => step n g) g

def run (x : Input) : Output := life x.n x.cells
def digest (r : Output) : UInt64 := digBytes r
