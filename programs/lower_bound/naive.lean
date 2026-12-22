/-- Keys carry a proof that they are sorted. -/
structure Input where
  keys : Array UInt32
  queries : Array UInt32
  sorted : ∀ i, (h : i + 1 < keys.size) → keys[i] ≤ keys[i + 1]
abbrev Output := Array UInt32

def checkSorted (a : Array UInt32) (i : Nat)
    (done : ∀ j, j < i → (h : j + 1 < a.size) → a[j] ≤ a[j + 1]) :
    Option (PLift (∀ j, (h : j + 1 < a.size) → a[j] ≤ a[j + 1])) :=
  if h : i + 1 < a.size then
    if hle : a[i] ≤ a[i + 1] then
      checkSorted a (i + 1) fun j hj hs => by
        rcases Nat.lt_succ_iff_lt_or_eq.mp hj with hlt | rfl
        · exact done j hlt hs
        · exact hle
    else none
  else some ⟨fun j hs => done j (by omega) hs⟩

def setup (n k : UInt64) : Input :=
  let gap := 4000000000 / n
  let (keys, last) := n.toNat.fold (fun i _ (p : Array UInt32 × UInt32) =>
    let acc := p.2 + (rnd k i.toUInt64 % gap).toUInt32
    (p.1.push acc, acc)) (Array.emptyWithCapacity n.toNat, 0)
  let queries := words (n / 4) fun i => (rnd (k + 1000) i % (last.toUInt64 + 2)).toUInt32
  match checkSorted keys 0 (fun _ h => absurd h (Nat.not_lt_zero _)) with
  | some ⟨h⟩ => ⟨keys, queries, h⟩
  | none => ⟨#[], #[], fun _ h => absurd h (Nat.not_lt_zero _)⟩

/-- First index at or after `i` whose key is at least `q`. -/
def firstGE (keys : Array UInt32) (q : UInt32) (i : Nat) : Nat :=
  if h : i < keys.size then
    if keys[i] ≥ q then i else firstGE keys q (i + 1)
  else keys.size

def lowerBounds (x : Input) : Array UInt32 := x.queries.map fun q => (firstGE x.keys q 0).toUInt32

def run (x : Input) : Output := lowerBounds x
def digest (r : Output) : UInt64 := digWords r
