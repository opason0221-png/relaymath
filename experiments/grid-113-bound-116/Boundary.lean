/- Relay Math, 14 by 14. Tested using Lean 4.20.0, no Mathlib.
   A dot is true. Coordinates start at zero and holes count false cells.
   The 13 by 13 premise is explicit. This file verifies only the reduction.
   It contains neither a claim of optimality at 112 nor a proof by search. -/
import Init

namespace RelayGrid

def addUp : Nat → (Nat → Nat) → Nat
  | 0, _ => 0
  | n+1, f => addUp n f + f n

private theorem front (n : Nat) (f : Nat → Nat) :
    addUp (n+1) f = f 0 + addUp n (fun i => f (1+i)) := by
  induction n with
  | zero => simp [addUp]
  | succ n ih =>
    rw [addUp, ih, addUp, Nat.add_assoc, Nat.add_comm 1 n]

private theorem addUp_plus (n : Nat) (f g : Nat → Nat) :
    addUp n (fun i => f i + g i) = addUp n f + addUp n g := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [addUp, ih, addUp, addUp]
    omega

private theorem constant_sum (n k : Nat) : addUp n (fun _ => k) = n*k := by
  induction n with
  | zero => simp [addUp]
  | succ n ih => rw [addUp, ih, Nat.succ_mul]

abbrev Board := Nat → Nat → Bool
abbrev Weight := Nat → Nat → Nat

def dot (b : Board) (r c : Nat) : Nat := if b r c then 1 else 0
def hole (b : Board) (r c : Nat) : Nat := if b r c then 0 else 1

private theorem complementary (b : Board) (i j : Nat) :
    dot b i j + hole b i j = 1 := by
  unfold dot hole
  split <;> rfl

/-- Sum of the weights in an n by n box, starting at (r,c). -/
def box (f : Weight) (n r c : Nat) : Nat :=
  addUp n (fun i => addUp n (fun j => f (r+i) (c+j)))

theorem cell_count (b : Board) (n r c : Nat) :
    box (dot b) n r c + box (hole b) n r c = n*n := by
  unfold box
  rw [← addUp_plus]
  simp only [← addUp_plus, complementary, constant_sum, Nat.mul_one]

/-- The edge index omitted when a 13-cell interval starts at s = 0 or 1. -/
private def outside (s : Nat) := if s = 0 then 13 else 0
private def inside (s : Nat) := if s = 0 then 0 else 13

private theorem take13 (f : Nat → Nat) (s : Nat) (hs : s ≤ 1) :
    addUp 14 f = addUp 13 (fun j => f (s+j)) + f (outside s) := by
  have : s = 0 ∨ s = 1 := by omega
  rcases this with rfl | rfl
  · simp only [Nat.zero_add, outside, if_true]
    rfl
  · exact (front 13 f).trans (Nat.add_comm _ _)

private theorem middle12 (f : Nat → Nat) (s : Nat) (hs : s ≤ 1) :
    addUp 13 (fun j => f (s+j)) = addUp 12 (fun j => f (1+j)) + f (inside s) := by
  have : s = 0 ∨ s = 1 := by omega
  rcases this with rfl | rfl
  · simp only [Nat.zero_add, inside, if_true]
    exact (front 12 f).trans (Nat.add_comm _ _)
  · rfl

private def row (f : Weight) (r : Nat) := addUp 12 (fun j => f r (1+j))
private def col (f : Weight) (c : Nat) := addUp 12 (fun i => f (1+i) c)

/-- Two adjacent outer sides, with the shared corner counted once. -/
private def margin (f : Weight) (r c : Nat) :=
  row f (outside r) + col f (outside c) +
  f (outside r) 0 + f (outside r) 13 + f (inside r) (outside c)

private theorem cut (f : Weight) (r c : Nat) (hr : r ≤ 1) (hc : c ≤ 1) :
    box f 14 0 0 = box f 13 r c + margin f r c := by
  unfold box margin row col
  simp only [Nat.zero_add]
  rw [take13 (fun i => addUp 14 (fun j => f i j)) r hr]
  have hh : (fun i => addUp 14 (fun j => f (r+i) j)) =
      (fun i => addUp 13 (fun j => f (r+i) (c+j)) + f (r+i) (outside c)) :=
    funext (fun i => take13 (f (r+i)) c hc)
  rw [hh, addUp_plus, middle12 (fun i => f i (outside c)) r hr]
  have ho : addUp 14 (f (outside r)) =
      addUp 12 (fun j => f (outside r) (1+j)) + f (outside r) 0 + f (outside r) 13 := by
    rw [addUp, front 12]
    omega
  rw [ho]
  omega

/-- A 14 by 14 board without an axis-parallel square of positive side length. -/
def SquareFree (b : Board) : Prop :=
  ∀ i j d : Nat, 0 < d → i+d < 14 → j+d < 14 →
    dot b i j + dot b i (j+d) + dot b (i+d) j + dot b (i+d) (j+d) ≤ 3

/-- This is the only information needed about the 13 by 13 problem. -/
def Corners98 (b : Board) : Prop :=
  ∀ r c : Nat, r ≤ 1 → c ≤ 1 → box (dot b) 13 r c ≤ 98

private theorem eight (b : Board) (dots : 117 ≤ box (dot b) 14 0 0) (corners : Corners98 b)
    (r c : Nat) (hr : r ≤ 1) (hc : c ≤ 1) : margin (hole b) r c ≤ 8 := by
  have big := cell_count b 14 0 0
  have small := cell_count b 13 r c
  have bound := corners r c hr hc
  have splitEq := cut (hole b) r c hr hc
  omega


/-- p and q count the top and bottom holes away from the four corners.
    u and v are their left and right analogues. Each corner field is a hole bit. -/
structure Frame where
  nw : Nat
  ne : Nat
  sw : Nat
  se : Nat
  p : Nat
  q : Nat
  u : Nat
  v : Nat

def frame (b : Board) : Frame :=
  let f := hole b
  ⟨f 0 0, f 0 13, f 13 0, f 13 13, row f 0, row f 13, col f 0, col f 13⟩

def transpose (b : Board) : Board := fun i j => b j i

def Frame.swap (a : Frame) : Frame :=
  ⟨a.nw, a.sw, a.ne, a.se, a.u, a.v, a.p, a.q⟩

theorem frame_transposed (b : Board) : frame (transpose b) = (frame b).swap := rfl

def Frame.t (a : Frame) := a.p + a.nw + a.ne
def Frame.b (a : Frame) := a.q + a.sw + a.se
def Frame.e (a : Frame) := a.nw + a.ne + a.sw + a.se

def Frame.valid (a : Frame) : Prop :=
  1 ≤ a.e ∧ a.e ≤ 4 ∧
  a.t + a.sw + a.u ≤ 8 ∧ a.t + a.se + a.v ≤ 8 ∧
  a.b + a.nw + a.u ≤ 8 ∧ a.b + a.ne + a.v ≤ 8

private theorem valid_frame {g : Board} (hs : SquareFree g)
    (n : 117 ≤ box (dot g) 14 0 0) (small : Corners98 g) : (frame g).valid := by
  have angles : dot g 0 0 + dot g 0 13 + dot g 13 0 + dot g 13 13 ≤ 3 :=
    hs 0 0 13 (by decide) (by decide) (by decide)
  have c00 := complementary g 0 0
  have c01 := complementary g 0 13
  have c10 := complementary g 13 0
  have c11 := complementary g 13 13
  have tl := eight g n small 1 1 (by decide) (by decide)
  have tr := eight g n small 1 0 (by decide) (by decide)
  have bl := eight g n small 0 1 (by decide) (by decide)
  have br := eight g n small 0 0 (by decide) (by decide)
  simp only [frame, Frame.valid, Frame.e, Frame.t, Frame.b, margin, outside, inside,
    Nat.one_ne_zero, if_false, if_true] at tl tr bl br ⊢
  omega

private theorem rotated {a : Frame} (h : a.valid) : a.swap.valid := by
  simp only [Frame.valid, Frame.e, Frame.t, Frame.b, Frame.swap] at h ⊢
  omega

def Frame.left (a : Frame) := 8 - max (a.t+a.sw) (a.b+a.nw)
def Frame.right (a : Frame) := 8 - max (a.t+a.se) (a.b+a.ne)

/-- The count conditions used before testing the interior. The final two
    inequalities justify the side budgets used during the row search. -/
def Frame.kept (a : Frame) : Prop :=
  1 ≤ a.e ∧ a.t ≤ 8 ∧ a.b ≤ 8 ∧ a.t + a.b ≤ 9 ∧ a.p + a.q ≤ 7 ∧
  max (a.t+a.sw) (a.b+a.nw) ≤ 8 ∧ max (a.t+a.se) (a.b+a.ne) ≤ 8 ∧
  a.p+a.q ≤ a.left+a.right ∧ a.p+a.q ≤ a.u+a.v ∧ a.u ≤ a.left ∧ a.v ≤ a.right

private theorem keep {a : Frame} (h : a.valid) (o : a.p+a.q ≤ a.u+a.v) :
    a.kept := by
  simp only [Frame.kept, Frame.valid, Frame.e, Frame.left, Frame.right, Frame.t,
    Frame.b] at h ⊢
  omega

/-- The count filters cannot lose every orientation of a candidate. -/
theorem boundary_coverage {g : Board} (hs : SquareFree g)
    (n : 117 ≤ box (dot g) 14 0 0) (small : Corners98 g) :
    (frame g).kept ∨ (frame (transpose g)).kept := by
  have h := valid_frame hs n small
  rcases Nat.le_total ((frame g).p + (frame g).q) ((frame g).u + (frame g).v) with o | o
  · exact Or.inl (keep h o)
  · rw [frame_transposed]
    exact Or.inr (keep (rotated h) o)

/-- Here x, y are two 14-bit hole masks. X, Y stand for their bit reversals. -/
def canonical (x y X Y : Nat) : Prop :=
  x ≤ X ∧ x ≤ y ∧ x ≤ Y ∧ (x = X → y ≤ Y)

/-- Some reflected copy passes the mask comparison, including all ties.
    No property of the four numbers beyond their ordering is needed for coverage. -/
theorem reflected_copies (x y X Y : Nat) :
    canonical x y X Y ∨ canonical y x Y X ∨
    canonical X Y x y ∨ canonical Y X y x := by
  unfold canonical
  omega

/-- If reversal is involutive, the comparison really is a lexicographic minimum.
    The hypothesis is checked on all 16,384 masks in the separate mask audit. -/
theorem lex_min (rev : Nat → Nat) (x y : Nat) (inv : rev (rev y) = y)
    (h : canonical x y (rev x) (rev y)) :
    (x < y ∨ (x = y ∧ y ≤ x)) ∧
    (x < rev x ∨ (x = rev x ∧ y ≤ rev y)) ∧
    (x < rev y ∨ (x = rev y ∧ y ≤ rev x)) := by
  have tie : x = rev y → rev x = y := fun e => (congrArg rev e).trans inv
  unfold canonical at h
  omega

#print axioms boundary_coverage
#print axioms reflected_copies
#print axioms lex_min


/- Connect the count conditions and mask comparisons to actual transformations
   of the board. Arrays are infinite functions, but only cells 0 through 13
   are ever consulted. Reversal need only be involutive on that interval. -/

def vertical (g : Board) : Board := fun i j => g (13-i) j
def horizontal (g : Board) := transpose (vertical (transpose g))

private theorem exchange (n m : Nat) (f : Weight) :
    addUp n (fun i => addUp m (f i)) =
    addUp m (fun j => addUp n (fun i => f i j)) := by
  induction n with
  | zero =>
    simp only [addUp, constant_sum, Nat.mul_zero]
  | succ n ih =>
    rw [addUp, ih, ← addUp_plus]
    rfl

private theorem backwards (n : Nat) (f : Nat → Nat) :
    addUp n (fun i => f (n-1-i)) = addUp n f := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [front n, show addUp (n+1) f = addUp n f + f n from rfl]
    have step : (fun i => f (n+1-1-(1+i))) = (fun i => f (n-1-i)) := by
      funext i
      congr 1
      omega
    rw [step, ih]
    exact Nat.add_comm _ _

private theorem sum_eq {f g : Nat → Nat} (n : Nat)
    (h : ∀ i, i < n → f i = g i) : addUp n f = addUp n g := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [addUp, addUp, ih (fun i hi => h i (by omega)), h n (by omega)]

private theorem countT (g : Board) :
    box (dot (transpose g)) 14 0 0 = box (dot g) 14 0 0 := by
  simp only [box, Nat.zero_add]
  exact exchange 14 14 (dot (transpose g))

private theorem countV (g : Board) :
    box (dot (vertical g)) 14 0 0 = box (dot g) 14 0 0 := by
  simp only [box, Nat.zero_add]
  exact backwards 14 (fun i => addUp 14 (dot g i))

private theorem countH (g : Board) :
    box (dot (horizontal g)) 14 0 0 = box (dot g) 14 0 0 := by
  unfold horizontal
  rw [countT, countV, countT]

private theorem safeT {b : Board} (h : SquareFree b) : SquareFree (transpose b) := by
  intro i j d hd hi hj
  have v := h j i d hd hj hi
  change dot b j i + dot b (j+d) i + dot b j (i+d) + dot b (j+d) (i+d) ≤ 3
  omega

private theorem safeV {b : Board} (h : SquareFree b) : SquareFree (vertical b) := by
  intro i j d hd hi hj
  have v := h (13-(i+d)) j d hd (by omega) hj
  rw [show 13-(i+d)+d = 13-i by omega] at v
  change dot b (13-i) j + dot b (13-i) (j+d) +
    dot b (13-(i+d)) j + dot b (13-(i+d)) (j+d) ≤ 3
  omega

private theorem safeH {b : Board} (h : SquareFree b) : SquareFree (horizontal b) :=
  safeT (safeV (safeT h))

private theorem sameCol (g : Board) (j : Nat) :
    col (hole (vertical g)) j = col (hole g) j := by
  unfold col
  rw [← backwards 12 (fun i => hole g (1+i) j)]
  apply sum_eq
  intro i hi
  change hole g (13-(1+i)) j = hole g (1+(12-1-i)) j
  rw [show 13-(1+i) = 1+(12-1-i) by omega]

private def Frame.upside (a : Frame) : Frame :=
  ⟨a.sw, a.se, a.nw, a.ne, a.q, a.p, a.u, a.v⟩

private theorem frameV (g : Board) : frame (vertical g) = (frame g).upside := by
  simp only [frame, Frame.upside, sameCol]
  <;> rfl

private theorem keptV {b : Board} (h : (frame b).kept) : (frame (vertical b)).kept := by
  rw [frameV]
  generalize frame b = a at *
  simp only [Frame.kept, Frame.e, Frame.left, Frame.right, Frame.t, Frame.b, Frame.upside] at *
  omega

private theorem keptH {b : Board} (h : (frame b).kept) : (frame (horizontal b)).kept := by
  unfold horizontal
  rw [frame_transposed, frameV, frame_transposed]
  generalize frame b = a at *
  simp only [Frame.kept, Frame.e, Frame.left, Frame.right, Frame.t, Frame.b,
    Frame.upside, Frame.swap] at *
  omega

def holeMask (g : Board) (rowIndex : Nat) : Nat :=
  addUp 14 (fun c => hole g rowIndex c * 2^c)

def ordered (g : Board) : Prop :=
  canonical (holeMask g 0) (holeMask g 13)
    (holeMask (horizontal g) 0) (holeMask (horizontal g) 13)

private theorem twice (g : Board) (r : Nat) :
    holeMask (horizontal (horizontal g)) r = holeMask g r := by
  apply sum_eq
  intro i hi
  change hole g r (13-(13-i)) * 2^i = hole g r i * 2^i
  rw [show 13-(13-i)=i by omega]

/-- Only a transposition, row reversal or column reversal is allowed. -/
inductive Copy (g : Board) : Board → Prop where
  | start : Copy g g
  | tr {b} : Copy g b → Copy g (transpose b)
  | vert {b} : Copy g b → Copy g (vertical b)
  | horiz {b} : Copy g b → Copy g (horizontal b)

def representative (g b : Board) : Prop :=
  Copy g b ∧ SquareFree b ∧ box (dot b) 14 0 0 = box (dot g) 14 0 0 ∧
  (frame b).kept ∧ ordered b

private theorem chooseCopy {g b : Board} (hc : Copy g b) (hs : SquareFree b)
    (he : box (dot b) 14 0 0 = box (dot g) 14 0 0) (hk : (frame b).kept) :
    ∃ z, representative g z := by
  rcases reflected_copies (holeMask b 0) (holeMask b 13)
    (holeMask (horizontal b) 0) (holeMask (horizontal b) 13) with o | o | o | o
  · exact ⟨b, hc, hs, he, hk, o⟩
  · exact ⟨vertical b, .vert hc, safeV hs, (countV b).trans he, keptV hk, o⟩
  · refine ⟨horizontal b, .horiz hc, safeH hs, (countH b).trans he, keptH hk, ?_⟩
    unfold ordered
    rw [twice, twice]
    exact o
  · refine ⟨vertical (horizontal b), .vert (.horiz hc), safeV (safeH hs),
      (countV _).trans ((countH _).trans he), keptV (keptH hk), ?_⟩
    change canonical (holeMask (horizontal b) 13) (holeMask (horizontal b) 0)
      (holeMask (horizontal (horizontal b)) 13) (holeMask (horizontal (horizontal b)) 0)
    rw [twice, twice]
    exact o

/-- Every candidate has a square-free copy with the same number of dots that
    meets BOTH the count restrictions and the canonical mask condition. -/
theorem reduction {g : Board} (hs : SquareFree g)
    (n : 117 ≤ box (dot g) 14 0 0) (small : Corners98 g) :
    ∃ z, representative g z := by
  rcases boundary_coverage hs n small with h | h
  · exact chooseCopy .start hs rfl h
  · exact chooseCopy (.tr .start) (safeT hs) (countT g) h

#print axioms reduction

/- First boundary in batch 29. This proof does not use Corners98.
   For the rest of the file the indices in mark and line start at ONE,
   as on the worksheet. The underlying board still starts at zero. -/

def mark (g : Board) (r c : Nat) := dot g (r-1) (c-1)

def sum14 (f : Nat → Nat) :=
  f 1 + f 2 + f 3 + f 4 + f 5 + f 6 + f 7 +
  f 8 + f 9 + f 10 + f 11 + f 12 + f 13 + f 14

def line (g : Board) (r : Nat) := sum14 (mark g r)

private theorem unroll (f : Nat → Nat) : addUp 14 f = sum14 (fun i => f (i-1)) := by
  simp only [addUp, sum14, Nat.zero_add]
  <;> rfl

private theorem all_rows (g : Board) : box (dot g) 14 0 0 = sum14 (line g) := by
  unfold box
  simp only [Nat.zero_add]
  rw [unroll]
  apply congrArg sum14
  funext i
  exact unroll (dot g (i-1))

def low (c : Nat) := c = 2 ∨ c = 3 ∨ (7 ≤ c ∧ c ≤ 14)
instance (c : Nat) : Decidable (low c) := by unfold low; infer_instance

structure Batch29 (g : Board) : Prop where
  top : ∀ j, 1 ≤ j → j ≤ 14 → mark g 1 j = 1
  bottom : ∀ j, 1 ≤ j → j ≤ 14 → mark g 14 j = if low j then 1 else 0

variable {g : Board}

private theorem cell (g : Board) (i c : Nat) : mark g i c ≤ 1 := by
  unfold mark dot
  split <;> decide

private theorem four (hs : SquareFree g) (i j x y : Nat)
    (h : 1 ≤ i ∧ i < j ∧ j ≤ 14 ∧ 1 ≤ x ∧ x < y ∧ y ≤ 14 ∧ y-x = j-i) :
    mark g i x + mark g i y + mark g j x + mark g j y ≤ 3 := by
  have z := hs (i-1) (x-1) (j-i) (by omega) (by omega) (by omega)
  rw [show i-1+(j-i) = j-1 by omega, show x-1+(j-i) = y-1 by omega] at z
  exact z

/-- Both dots in a listed pair would make a square with an outer row. -/
private theorem pair (hs : SquareFree g) (f : Batch29 g) (r x y : Nat)
    (h : 1 < r ∧ r < 14 ∧ 1 ≤ x ∧ x < y ∧ y ≤ 14 ∧
      (y-x = r-1 ∨ (y-x = 14-r ∧ low x ∧ low y))) :
    mark g r x + mark g r y ≤ 1 := by
  rcases h with ⟨_, _, _, _, _, alt⟩
  rcases alt with h | ⟨h, hx, hy⟩
  · have v := four hs 1 r x y (by omega)
    rw [f.top x (by omega) (by omega), f.top y (by omega) (by omega)] at v
    omega
  · have v := four hs r 14 x y (by omega)
    rw [f.bottom x (by omega) (by omega), f.bottom y (by omega) (by omega),
      if_pos hx, if_pos hy] at v
    omega

private theorem outer (f : Batch29 g) : line g 1 + line g 14 = 24 := by
  unfold line sum14
  rw [f.top 1 (by decide) (by decide),
      f.top 2 (by decide) (by decide),
      f.top 3 (by decide) (by decide),
      f.top 4 (by decide) (by decide),
      f.top 5 (by decide) (by decide),
      f.top 6 (by decide) (by decide),
      f.top 7 (by decide) (by decide),
      f.top 8 (by decide) (by decide),
      f.top 9 (by decide) (by decide),
      f.top 10 (by decide) (by decide),
      f.top 11 (by decide) (by decide),
      f.top 12 (by decide) (by decide),
      f.top 13 (by decide) (by decide),
      f.top 14 (by decide) (by decide)]
  rw [f.bottom 1 (by decide) (by decide),
      f.bottom 2 (by decide) (by decide),
      f.bottom 3 (by decide) (by decide),
      f.bottom 4 (by decide) (by decide),
      f.bottom 5 (by decide) (by decide),
      f.bottom 6 (by decide) (by decide),
      f.bottom 7 (by decide) (by decide),
      f.bottom 8 (by decide) (by decide),
      f.bottom 9 (by decide) (by decide),
      f.bottom 10 (by decide) (by decide),
      f.bottom 11 (by decide) (by decide),
      f.bottom 12 (by decide) (by decide),
      f.bottom 13 (by decide) (by decide),
      f.bottom 14 (by decide) (by decide)]
  decide

private theorem row2 (hs : SquareFree g) (f : Batch29 g) : line g 2 ≤ 7 := by
  have p1_2 := pair hs f 2 1 2 (by decide)
  have p3_4 := pair hs f 2 3 4 (by decide)
  have p5_6 := pair hs f 2 5 6 (by decide)
  have p7_8 := pair hs f 2 7 8 (by decide)
  have p9_10 := pair hs f 2 9 10 (by decide)
  have p11_12 := pair hs f 2 11 12 (by decide)
  have p13_14 := pair hs f 2 13 14 (by decide)
  unfold line sum14
  omega

private theorem row3 (hs : SquareFree g) (f : Batch29 g) : line g 3 ≤ 7 := by
  have p1_3 := pair hs f 3 1 3 (by decide)
  have p2_13 := pair hs f 3 2 13 (by decide)
  have p4_6 := pair hs f 3 4 6 (by decide)
  have p5_7 := pair hs f 3 5 7 (by decide)
  have p8_10 := pair hs f 3 8 10 (by decide)
  have p9_11 := pair hs f 3 9 11 (by decide)
  have p12_14 := pair hs f 3 12 14 (by decide)
  unfold line sum14
  omega

private theorem row4 (hs : SquareFree g) (f : Batch29 g) : line g 4 ≤ 7 := by
  have p1_4 := pair hs f 4 1 4 (by decide)
  have p2_12 := pair hs f 4 2 12 (by decide)
  have p3_13 := pair hs f 4 3 13 (by decide)
  have p5_8 := pair hs f 4 5 8 (by decide)
  have p6_9 := pair hs f 4 6 9 (by decide)
  have p7_10 := pair hs f 4 7 10 (by decide)
  have p11_14 := pair hs f 4 11 14 (by decide)
  unfold line sum14
  omega

private theorem row5 (hs : SquareFree g) (f : Batch29 g) : line g 5 ≤ 7 := by
  have p1_5 := pair hs f 5 1 5 (by decide)
  have p2_6 := pair hs f 5 2 6 (by decide)
  have p3_12 := pair hs f 5 3 12 (by decide)
  have p4_8 := pair hs f 5 4 8 (by decide)
  have p7_11 := pair hs f 5 7 11 (by decide)
  have p9_13 := pair hs f 5 9 13 (by decide)
  have p10_14 := pair hs f 5 10 14 (by decide)
  unfold line sum14
  omega

private theorem row6 (hs : SquareFree g) (f : Batch29 g) : line g 6 ≤ 8 := by
  have p1_6 := pair hs f 6 1 6 (by decide)
  have p3_11 := pair hs f 6 3 11 (by decide)
  have p5_10 := pair hs f 6 5 10 (by decide)
  have p7_12 := pair hs f 6 7 12 (by decide)
  have p8_13 := pair hs f 6 8 13 (by decide)
  have p9_14 := pair hs f 6 9 14 (by decide)
  have b2 := cell g 6 2
  have b4 := cell g 6 4
  unfold line sum14
  omega

private theorem row7 (hs : SquareFree g) (f : Batch29 g) : line g 7 ≤ 8 := by
  have p3_9 := pair hs f 7 3 9 (by decide)
  have p4_10 := pair hs f 7 4 10 (by decide)
  have p5_11 := pair hs f 7 5 11 (by decide)
  have p6_12 := pair hs f 7 6 12 (by decide)
  have p7_13 := pair hs f 7 7 13 (by decide)
  have p8_14 := pair hs f 7 8 14 (by decide)
  have b1 := cell g 7 1
  have b2 := cell g 7 2
  unfold line sum14
  omega

private theorem row8 (hs : SquareFree g) (f : Batch29 g) : line g 8 ≤ 7 := by
  have p1_8 := pair hs f 8 1 8 (by decide)
  have p2_9 := pair hs f 8 2 9 (by decide)
  have p3_10 := pair hs f 8 3 10 (by decide)
  have p4_11 := pair hs f 8 4 11 (by decide)
  have p5_12 := pair hs f 8 5 12 (by decide)
  have p6_13 := pair hs f 8 6 13 (by decide)
  have p7_14 := pair hs f 8 7 14 (by decide)
  unfold line sum14
  omega

private theorem row9 (hs : SquareFree g) (f : Batch29 g) : line g 9 ≤ 8 := by
  have p1_9 := pair hs f 9 1 9 (by decide)
  have p2_7 := pair hs f 9 2 7 (by decide)
  have p3_8 := pair hs f 9 3 8 (by decide)
  have p4_12 := pair hs f 9 4 12 (by decide)
  have p5_13 := pair hs f 9 5 13 (by decide)
  have p6_14 := pair hs f 9 6 14 (by decide)
  have b10 := cell g 9 10
  have b11 := cell g 9 11
  unfold line sum14
  omega

private theorem row10 (hs : SquareFree g) (f : Batch29 g) : line g 10 ≤ 8 := by
  have p1_10 := pair hs f 10 1 10 (by decide)
  have p2_11 := pair hs f 10 2 11 (by decide)
  have p3_7 := pair hs f 10 3 7 (by decide)
  have p5_14 := pair hs f 10 5 14 (by decide)
  have p8_12 := pair hs f 10 8 12 (by decide)
  have p9_13 := pair hs f 10 9 13 (by decide)
  have b4 := cell g 10 4
  have b6 := cell g 10 6
  unfold line sum14
  omega

private theorem row13 (hs : SquareFree g) (f : Batch29 g) : line g 13 ≤ 9 := by
  have p2_3 := pair hs f 13 2 3 (by decide)
  have p7_8 := pair hs f 13 7 8 (by decide)
  have p9_10 := pair hs f 13 9 10 (by decide)
  have p11_12 := pair hs f 13 11 12 (by decide)
  have p13_14 := pair hs f 13 13 14 (by decide)
  have b1 := cell g 13 1
  have b4 := cell g 13 4
  have b5 := cell g 13 5
  have b6 := cell g 13 6
  unfold line sum14
  omega

set_option maxHeartbeats 2000000 in
/-- A joint bound. The two separate 9-point caps lose two dots together. -/
theorem middle_pair (hs : SquareFree g) (f : Batch29 g) : line g 11 + line g 12 ≤ 16 := by
  have p11_3_13 := pair hs f 11 3 13 (by decide)
  have p11_4_14 := pair hs f 11 4 14 (by decide)
  have p11_7_10 := pair hs f 11 7 10 (by decide)
  have p11_8_11 := pair hs f 11 8 11 (by decide)
  have p11_9_12 := pair hs f 11 9 12 (by decide)
  have p12_1_12 := pair hs f 12 1 12 (by decide)
  have p12_3_14 := pair hs f 12 3 14 (by decide)
  have p12_7_9 := pair hs f 12 7 9 (by decide)
  have p12_8_10 := pair hs f 12 8 10 (by decide)
  have p12_11_13 := pair hs f 12 11 13 (by decide)
  have gap := four hs 11 12 5 6 (by decide)
  have a1 := cell g 11 1
  have a2 := cell g 11 2
  have b2 := cell g 12 2
  have b4 := cell g 12 4
  unfold line
  by_cases finish : sum14 (mark g 11) + sum14 (mark g 12) ≤ 16
  · exact finish
  exfalso
  unfold sum14 at finish
  have a1_2 : mark g 11 1 = 1 ∧ mark g 11 2 = 1 ∧ mark g 12 2 = 1 := by omega
  have top1 := pair hs f 11 1 11 (by decide)
  have top2 := pair hs f 11 2 12 (by decide)
  have a8_9 : mark g 11 8 = 1 ∧ mark g 11 9 = 1 := by omega
  have sq1 := four hs 11 12 1 2 (by decide)
  have d1 := pair hs f 12 10 12 (by decide)
  have d2 := pair hs f 12 12 14 (by decide)
  have b8_3 : mark g 12 8 = 1 ∧ mark g 12 3 = 1 := by omega
  have sq2 := four hs 11 12 2 3 (by decide)
  have d3 := pair hs f 11 10 13 (by decide)
  have a7 : mark g 11 7 = 1 := by omega
  have sq7 := four hs 11 12 7 8 (by decide)
  have sq8 := four hs 11 12 8 9 (by decide)
  have impossible : mark g 12 7 = 0 ∧ mark g 12 9 = 0 := by omega
  omega

/-- Unconditional for this fixed pair of boundary rows only. -/
theorem batch29_first (hs : SquareFree g) (f : Batch29 g) :
    box (dot g) 14 0 0 ≤ 116 := by
  rw [all_rows]
  unfold sum14
  have ends := outer f
  have r2 := row2 hs f
  have r3 := row3 hs f
  have r4 := row4 hs f
  have r5 := row5 hs f
  have r6 := row6 hs f
  have r7 := row7 hs f
  have r8 := row8 hs f
  have r9 := row9 hs f
  have r10 := row10 hs f
  have r13 := row13 hs f
  have both := middle_pair hs f
  omega

#print axioms middle_pair
#print axioms batch29_first

/- An explicit lower example for the two inner rows. The four nonzero
   masks are 16383, 495, 13113, 16326. The low bit means column ONE.
   The square test goes through every starting cell and side length. -/

def example16 : Board := fun r c =>
  let mask : Nat := match r with
    | 0 => 16383
    | 10 => 495
    | 11 => 13113
    | 13 => 16326
    | _ => 0
  mask.testBit c

private def passes (b : Board) : Bool :=
  (List.range 14).all fun i =>
    (List.range 14).all fun j =>
      (List.range (14 - max i j)).all fun d =>
        if d = 0 then true else
          decide (dot b i j + dot b i (j+d) + dot b (i+d) j + dot b (i+d) (j+d) ≤ 3)

private theorem passes_sound {b : Board} (h : passes b = true) : SquareFree b := by
  simp only [passes, List.all_eq_true, List.mem_range] at h
  intro i j d hd hi hj
  have a := h i (by omega) j (by omega) d (by omega)
  rw [if_neg (show d ≠ 0 by omega)] at a
  exact of_decide_eq_true a

private def edgeTest (b : Board) : Bool :=
  (List.range 15).all fun j =>
    if j = 0 then true else
      decide (mark b 1 j = 1 ∧ mark b 14 j = if low j then 1 else 0)

private theorem edge_sound {b : Board} (h : edgeTest b = true) : Batch29 b := by
  simp only [edgeTest, List.all_eq_true, List.mem_range] at h
  have both (j : Nat) (hj : 1 ≤ j) (hk : j ≤ 14) :
      mark b 1 j = 1 ∧ mark b 14 j = if low j then 1 else 0 := by
    have v := h j (by omega)
    rw [if_neg (show j ≠ 0 by omega)] at v
    exact of_decide_eq_true v
  exact ⟨fun j l r => (both j l r).1, fun j l r => (both j l r).2⟩

set_option maxRecDepth 4096 in
set_option maxHeartbeats 3000000 in
theorem attained : SquareFree example16 ∧ Batch29 example16 ∧
    line example16 11 + line example16 12 = 16 := by
  exact ⟨passes_sound (by decide +kernel), edge_sound (by decide +kernel), by decide +kernel⟩

#print axioms attained
/- Two more disjoint row pairs. If both rows of either pair were at their
   individual caps, one of a small list of squares would be unavoidable. -/

set_option maxHeartbeats 2000000 in
theorem pair6_7 (hs : SquareFree g) (f : Batch29 g) : line g 6 + line g 7 ≤ 15 := by
  have p6_1_6 := pair hs f 6 1 6 (by decide)
  have p6_3_11 := pair hs f 6 3 11 (by decide)
  have p6_5_10 := pair hs f 6 5 10 (by decide)
  have p6_7_12 := pair hs f 6 7 12 (by decide)
  have p6_8_13 := pair hs f 6 8 13 (by decide)
  have p6_9_14 := pair hs f 6 9 14 (by decide)
  have u6_2 := cell g 6 2
  have u6_4 := cell g 6 4
  have p7_3_9 := pair hs f 7 3 9 (by decide)
  have p7_4_10 := pair hs f 7 4 10 (by decide)
  have p7_5_11 := pair hs f 7 5 11 (by decide)
  have p7_6_12 := pair hs f 7 6 12 (by decide)
  have p7_7_13 := pair hs f 7 7 13 (by decide)
  have p7_8_14 := pair hs f 7 8 14 (by decide)
  have u7_1 := cell g 7 1
  have u7_2 := cell g 7 2
  unfold line
  by_cases h : sum14 (mark g 6) + sum14 (mark g 7) ≤ 15
  · exact h
  exfalso
  unfold sum14 at h
  have d6_6_11 := pair hs f 6 6 11 (by decide)
  have d7_2_9 := pair hs f 7 2 9 (by decide)
  have sq1 := four hs 6 7 1 2 (by decide)
  have sq2 := four hs 6 7 2 3 (by decide)
  have a : mark g 7 1 = 1 ∧ mark g 7 2 = 1 ∧ mark g 7 3 = 1 := by omega
  have b : mark g 6 2 = 1 ∧ 1 ≤ mark g 6 1 + mark g 6 3 := by omega
  omega

set_option maxHeartbeats 2000000 in
theorem pair9_13 (hs : SquareFree g) (f : Batch29 g) : line g 9 + line g 13 ≤ 16 := by
  have p9_1_9 := pair hs f 9 1 9 (by decide)
  have p9_2_7 := pair hs f 9 2 7 (by decide)
  have p9_3_8 := pair hs f 9 3 8 (by decide)
  have p9_4_12 := pair hs f 9 4 12 (by decide)
  have p9_5_13 := pair hs f 9 5 13 (by decide)
  have p9_6_14 := pair hs f 9 6 14 (by decide)
  have u9_10 := cell g 9 10
  have u9_11 := cell g 9 11
  have p13_2_3 := pair hs f 13 2 3 (by decide)
  have p13_7_8 := pair hs f 13 7 8 (by decide)
  have p13_9_10 := pair hs f 13 9 10 (by decide)
  have p13_11_12 := pair hs f 13 11 12 (by decide)
  have p13_13_14 := pair hs f 13 13 14 (by decide)
  have u13_1 := cell g 13 1
  have u13_4 := cell g 13 4
  have u13_5 := cell g 13 5
  have u13_6 := cell g 13 6
  unfold line
  by_cases h : sum14 (mark g 9) + sum14 (mark g 13) ≤ 16
  · exact h
  exfalso
  unfold sum14 at h
  have d9_9_14 := pair hs f 9 9 14 (by decide)
  have d9_3_11 := pair hs f 9 3 11 (by decide)
  have d9_8_13 := pair hs f 9 8 13 (by decide)
  have sq1 := four hs 9 13 1 5 (by decide)
  have sq5 := four hs 9 13 5 9 (by decide)
  have sq6 := four hs 9 13 6 10 (by decide)
  have a : mark g 13 1 = 1 ∧ mark g 13 5 = 1 ∧ mark g 13 6 = 1 := by omega
  have b : mark g 9 5 = 1 ∧ mark g 9 10 = 1 := by omega
  have c : mark g 9 1 = 0 ∧ mark g 9 9 = 1 := by omega
  have e : mark g 13 9 = 0 ∧ mark g 13 10 = 1 := by omega
  omega

/-- This improvement to 114 concerns the first pair of batch 29 only.
    The disjoint groups use each of the fourteen rows exactly once. -/
theorem batch29_stronger (hs : SquareFree g) (f : Batch29 g) :
    box (dot g) 14 0 0 ≤ 114 := by
  rw [all_rows]
  unfold sum14
  have ends := outer f
  have r2 := row2 hs f
  have r3 := row3 hs f
  have r4 := row4 hs f
  have r5 := row5 hs f
  have r8 := row8 hs f
  have r10 := row10 hs f
  have ab := middle_pair hs f
  have cd := pair6_7 hs f
  have ef := pair9_13 hs f
  omega

#print axioms batch29_stronger
end RelayGrid

