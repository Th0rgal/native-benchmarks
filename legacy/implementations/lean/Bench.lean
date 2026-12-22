def splitmix64 (x : UInt64) : UInt64 :=
  let z := x + 0x9e3779b97f4a7c15
  let z := (z ^^^ (z >>> 30)) * 0xbf58476d1ce4e5b9
  let z := (z ^^^ (z >>> 27)) * 0x94d049bb133111eb
  z ^^^ (z >>> 31)

def benchSumSquares (n : UInt64) : UInt64 := Id.run do
  let mut acc : UInt64 := 0
  let mut i : UInt64 := 0
  while i < n do
    acc := acc + i * i
    i := i + 1
  return acc

def benchMixsum (n : UInt64) : UInt64 := Id.run do
  let mut acc : UInt64 := 0
  let mut i : UInt64 := 0
  while i < n do
    acc := acc + splitmix64 i
    i := i + 1
  return acc

def benchAdler32 (n : UInt64) : UInt64 := Id.run do
  let mut s1 : UInt32 := 1
  let mut s2 : UInt32 := 0
  let modAdler : UInt32 := 65521
  let mut i : UInt64 := 0
  while i < n do
    let rem := n - i
    let chunk := if rem > 5552 then 5552 else rem
    let mut j : UInt64 := 0
    while j < chunk do
      let b := (((i + j) * 131 + 17) &&& 0xFF).toUInt32
      s1 := s1 + b
      s2 := s2 + s1
      j := j + 1
    s1 := s1 % modAdler
    s2 := s2 % modAdler
    i := i + chunk
  return (s2.toUInt64 <<< 16) ||| s1.toUInt64

def main (args : List String) : IO Unit := do
  match args with
  | [modeStr, nStr] =>
    let mode := modeStr.toNat!
    let n := nStr.toNat!.toUInt64
    let digest :=
      if mode == 1 then benchSumSquares n
      else if mode == 2 then benchMixsum n
      else if mode == 3 then benchAdler32 n
      else 0
    IO.println s!"{n} 0 {digest}"
  | _ => IO.println "usage: bench <mode> <n>"
