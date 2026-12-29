-- Relay research prompt. The proof is intentionally open.
-- https://relaymath.com/challenge-summation-parts.html
import Mathlib
open Finset

example (a b : ℕ → ℤ) (n : ℕ) :
    (∑ i ∈ range n, (a (i+1) - a i) * b i) +
    (∑ i ∈ range n, a (i+1) * (b (i+1) - b i)) =
    a n * b n - a 0 * b 0 := by
  sorry
