/- Relay five-state firing squad, finite rule 1.
   https://relaymath.com/ten-cells.html?rule=1&n=10#replay

   The table has 72 entries through length 9 and ten more at 10.
   All other outputs are parameters. The last theorem only needs
   the first 72 plus AGL = A and BAG = B.

   Uses the Lean core library. No imported data or native evaluation.
   Computation and proof script prepared with Codex assistance. -/
namespace Relay

inductive Cell where
  | L | A | B | G | F | wall
  deriving DecidableEq, BEq, Repr
open Cell
abbrev Rule := Cell → Cell → Cell → Cell

def throughNine (other : Rule) : Rule
  | wall, G, A => L
  | wall, G, G => F
  | wall, G, L => G
  | wall, L, A => G
  | wall, L, L => G
  | A, A, wall => G
  | A, A, A => G
  | A, A, B => G
  | A, A, G => B
  | A, A, L => G
  | A, B, wall => G
  | A, B, A => B
  | A, B, B => A
  | A, B, G => A
  | A, B, L => B
  | A, G, wall => A
  | A, G, B => L
  | A, G, G => B
  | A, L, wall => A
  | A, L, A => G
  | A, L, B => B
  | A, L, G => A
  | A, L, L => B
  | B, A, A => B
  | B, A, B => L
  | B, A, L => A
  | B, B, wall => A
  | B, B, B => B
  | B, B, G => A
  | B, B, L => G
  | B, G, wall => B
  | B, G, B => G
  | B, G, L => A
  | B, L, wall => B
  | B, L, A => L
  | B, L, B => L
  | B, L, G => G
  | B, L, L => A
  | G, A, wall => G
  | G, A, A => L
  | G, A, B => A
  | G, A, G => G
  | G, A, L => A
  | G, B, wall => B
  | G, B, B => G
  | G, B, L => B
  | G, G, wall => F
  | G, G, A => L
  | G, G, B => B
  | G, G, G => F
  | G, L, wall => G
  | G, L, A => L
  | G, L, B => G
  | G, L, G => A
  | G, L, L => A
  | L, A, A => G
  | L, A, B => A
  | L, A, G => A
  | L, A, L => A
  | L, B, wall => G
  | L, B, A => B
  | L, B, B => G
  | L, B, L => A
  | L, G, wall => B
  | L, G, A => L
  | L, G, B => G
  | L, G, G => L
  | L, G, L => G
  | L, L, wall => L
  | L, L, A => L
  | L, L, G => G
  | L, L, L => L
  | x, y, z => other x y z

def withPair (other : Rule) : Rule :=
  throughNine fun x y z =>
    match x, y, z with
    | A, G, L => A
    | B, A, G => B
    | _, _, _ => other x y z

def witness (other : Rule) : Rule :=
  withPair fun x y z =>
    match x, y, z with
    | A, G, A => A
    | B, B, A => L
    | B, G, A => G
    | B, G, G => G
    | G, B, A => L
    | G, G, L => A
    | L, B, G => L
    | L, L, B => A
    | _, _, _ => other x y z

def advance (rule : Rule) (left : Cell) : List Cell → List Cell
  | [] => []
  | here :: rest =>
    rule left here (rest.headD wall) :: advance rule here rest

def row (rule : Rule) (n : Nat) : Nat → List Cell
  | 0 => G :: List.replicate (n - 1) L
  | t + 1 => advance rule wall (row rule n t)

-- Check every edge of a supplied trace from its initial row.
def follows (rule : Rule) (n : Nat) (path : List (List Cell)) : Bool :=
  (path.head? == some (row rule n 0)) &&
  ((path.zip path.tail).all fun p => advance rule wall p.1 == p.2)

-- Every earlier cell must be free of F. Time starts at zero.
def confirmed (rule : Rule) (n : Nat) (path : List (List Cell)) : Bool :=
  follows rule n path && (path.length == 2*n - 1) &&
  path.dropLast.all (fun r => r.all (· != F)) &&
  (path.getLast? == some (List.replicate n F))

def path2 : List (List Cell) :=
  [[G,L],
   [G,G],
   [F,F]]

def path3 : List (List Cell) :=
  [[G,L,L],
   [G,A,L],
   [L,A,A],
   [G,G,G],
   [F,F,F]]

def path4 : List (List Cell) :=
  [[G,L,L,L],
   [G,A,L,L],
   [L,A,B,L],
   [G,A,B,B],
   [L,A,A,A],
   [G,G,G,G],
   [F,F,F,F]]

def path5 : List (List Cell) :=
  [[G,L,L,L,L],
   [G,A,L,L,L],
   [L,A,B,L,L],
   [G,A,B,A,L],
   [L,A,B,A,A],
   [G,A,B,B,G],
   [L,A,A,A,B],
   [G,G,G,G,G],
   [F,F,F,F,F]]

def path6 : List (List Cell) :=
  [[G,L,L,L,L,L],
   [G,A,L,L,L,L],
   [L,A,B,L,L,L],
   [G,A,B,A,L,L],
   [L,A,B,A,B,L],
   [G,A,B,L,B,B],
   [L,A,B,L,G,A],
   [G,A,B,G,L,G],
   [L,A,A,A,A,B],
   [G,G,G,G,G,G],
   [F,F,F,F,F,F]]

def path7 : List (List Cell) :=
  [[G,L,L,L,L,L,L],
   [G,A,L,L,L,L,L],
   [L,A,B,L,L,L,L],
   [G,A,B,A,L,L,L],
   [L,A,B,A,B,L,L],
   [G,A,B,L,B,A,L],
   [L,A,B,L,B,A,A],
   [G,A,B,L,B,B,G],
   [L,A,B,L,G,A,B],
   [G,A,B,G,L,A,G],
   [L,A,A,A,L,A,A],
   [G,G,G,G,G,G,G],
   [F,F,F,F,F,F,F]]

def path8 : List (List Cell) :=
  [[G,L,L,L,L,L,L,L],
   [G,A,L,L,L,L,L,L],
   [L,A,B,L,L,L,L,L],
   [G,A,B,A,L,L,L,L],
   [L,A,B,A,B,L,L,L],
   [G,A,B,L,B,A,L,L],
   [L,A,B,L,B,A,B,L],
   [G,A,B,L,B,L,B,B],
   [L,A,B,L,A,L,G,A],
   [G,A,B,L,A,A,L,G],
   [L,A,B,L,G,G,A,B],
   [G,A,B,G,L,L,A,G],
   [L,A,A,A,A,L,A,A],
   [G,G,G,G,G,G,G,G],
   [F,F,F,F,F,F,F,F]]

def path9 : List (List Cell) :=
  [[G,L,L,L,L,L,L,L,L],
   [G,A,L,L,L,L,L,L,L],
   [L,A,B,L,L,L,L,L,L],
   [G,A,B,A,L,L,L,L,L],
   [L,A,B,A,B,L,L,L,L],
   [G,A,B,L,B,A,L,L,L],
   [L,A,B,L,B,A,B,L,L],
   [G,A,B,L,B,L,B,A,L],
   [L,A,B,L,A,L,B,A,A],
   [G,A,B,L,A,B,B,B,G],
   [L,A,B,L,A,A,B,A,B],
   [G,A,B,L,G,G,B,L,G],
   [L,A,B,G,L,B,B,G,B],
   [G,A,A,A,G,G,A,G,B],
   [L,L,G,B,B,L,G,L,B],
   [G,G,G,G,G,G,G,G,G],
   [F,F,F,F,F,F,F,F,F]]

def path10 : List (List Cell) :=
  [[G,L,L,L,L,L,L,L,L,L],
   [G,A,L,L,L,L,L,L,L,L],
   [L,A,B,L,L,L,L,L,L,L],
   [G,A,B,A,L,L,L,L,L,L],
   [L,A,B,A,B,L,L,L,L,L],
   [G,A,B,L,B,A,L,L,L,L],
   [L,A,B,L,B,A,B,L,L,L],
   [G,A,B,L,B,L,B,A,L,L],
   [L,A,B,L,A,L,B,A,B,L],
   [G,A,B,L,A,B,B,L,B,B],
   [L,A,B,L,A,A,G,L,G,A],
   [G,A,B,L,G,B,A,A,L,G],
   [L,A,B,G,G,L,B,G,A,B],
   [G,A,A,G,A,G,L,G,A,G],
   [L,L,B,A,G,A,A,L,G,A],
   [G,A,B,B,A,L,G,A,L,G],
   [L,A,A,L,A,A,L,A,A,B],
   [G,G,G,G,G,G,G,G,G,G],
   [F,F,F,F,F,F,F,F,F,F]]

def path11 : List (List Cell) :=
  [[G,L,L,L,L,L,L,L,L,L,L],
   [G,A,L,L,L,L,L,L,L,L,L],
   [L,A,B,L,L,L,L,L,L,L,L],
   [G,A,B,A,L,L,L,L,L,L,L],
   [L,A,B,A,B,L,L,L,L,L,L],
   [G,A,B,L,B,A,L,L,L,L,L],
   [L,A,B,L,B,A,B,L,L,L,L],
   [G,A,B,L,B,L,B,A,L,L,L],
   [L,A,B,L,A,L,B,A,B,L,L],
   [G,A,B,L,A,B,B,L,B,A,L],
   [L,A,B,L,A,A,G,L,B,A,A],
   [G,A,B,L,G,B,A,G,B,B,G],
   [L,A,B,G,G,L,B,L,G,A,B],
   [G,A,A,G,A,G,A,G,L,A,G],
   [L,L,B,A,G,A,G,A,L,A,A],
   [G,A,B,B,A,G,A,A,G,G,G],
   [L,A,A,L,B,A,L,B,B,F,F]]


set_option maxRecDepth 8000
set_option maxHeartbeats 2000000

theorem success (other : Rule) :
    [confirmed (witness other) 2 path2,
     confirmed (witness other) 3 path3,
     confirmed (witness other) 4 path4,
     confirmed (witness other) 5 path5,
     confirmed (witness other) 6 path6,
     confirmed (witness other) 7 path7,
     confirmed (witness other) 8 path8,
     confirmed (witness other) 9 path9,
     confirmed (witness other) 10 path10].all id = true := by
  rfl

-- Rows use zero-based list indices. The displayed cells are 5, 4, 3.
theorem visibleBreak (other : Rule) :
    confirmed (witness other) 9 path9 = true ∧
    [(path9[11]!)[4]?, (path9[12]!)[3]?, (path9[13]!)[2]?] =
      [some G, some G, some A] := by
  constructor
  · rfl
  rfl

theorem atEleven (other : Rule) :
    follows (witness other) 11 path11 = true ∧
    path11[16]? = some [L,A,A,L,B,A,L,B,B,F,F] := by
  constructor
  · rfl
  rfl

-- Use only two of the ten extra assignments. Even a different choice
-- for every other entry cannot prevent a fire at or before step 16.
theorem rightEdge (other : Rule) :
    (row (withPair other) 11 16)[10]? = some F := by
  have p1 : row (withPair other) 11 1 = [G,A,L,L,L,L,L,L,L,L,L] := rfl
  have p2 : row (withPair other) 11 2 = [L,A,B,L,L,L,L,L,L,L,L] := by rw [row, p1]; rfl
  have p3 : row (withPair other) 11 3 = [G,A,B,A,L,L,L,L,L,L,L] := by rw [row, p2]; rfl
  have p4 : row (withPair other) 11 4 = [L,A,B,A,B,L,L,L,L,L,L] := by rw [row, p3]; rfl
  have p5 : row (withPair other) 11 5 = [G,A,B,L,B,A,L,L,L,L,L] := by rw [row, p4]; rfl
  have p6 : row (withPair other) 11 6 = [L,A,B,L,B,A,B,L,L,L,L] := by rw [row, p5]; rfl
  have p7 : row (withPair other) 11 7 = [G,A,B,L,B,L,B,A,L,L,L] := by rw [row, p6]; rfl
  have p8 : row (withPair other) 11 8 = [L,A,B,L,A,L,B,A,B,L,L] := by rw [row, p7]; rfl
  have p9 : row (withPair other) 11 9 = [G,A,B,L,A,B,B,L,B,A,L] := by rw [row, p8]; rfl
  have p10 : row (withPair other) 11 10 = [L,A,B,L,A,A,G,L,B,A,A] := by rw [row, p9]; rfl
  have p11 : row (withPair other) 11 11 = [G,A,B,L,G,B,A,G,B,B,G] := by rw [row, p10]; rfl
  rw [row, row, row, row, row, p11]
  rfl

end Relay

#print axioms Relay.success
#print axioms Relay.visibleBreak
#print axioms Relay.atEleven
#print axioms Relay.rightEdge
