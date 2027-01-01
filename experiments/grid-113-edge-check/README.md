# Why 118 points would force 99 in a corner

**Computational claim.** Mark at least 118 points on a 14 × 14 grid without filling the four corners of any axis-parallel square. Then at least one of the four contiguous 13 × 13 corner subgrids must contain 99 or more marked points.

Taking the published 13 × 13 upper bound of 98 as an assumption, this gives **112 ≤ a(14) ≤ 117**. The lower endpoint is Peter Karpov's construction in [OEIS A227133](https://oeis.org/A227133). OEIS credits the 13 × 13 result to Simon Felix. We have not independently certified that input. The existence of a 113-point grid remains a separate question.

## Try one small part

[Replay batch 37 in a browser](https://relaymath.com/check-118.html?part=37). Computation starts on demand. To compare two implementations, review the files here, then run either command in this directory with Python 3.10+ or a modern Node.js. Both use only the standard library and stay offline.

```sh
python edge_check.py 118 --part 37/512
node corners.mjs 118 --part 37/512
```

You should get 317 exclusions. The first pair of marked row masks is (16383, 16308) and the last is (7670, 4090). For 0 through 6 noncorner holes in those two rows, the counts are 0, 0, 5, 14, 65, 137, 96. The Node array also includes a final zero at index 7.

A batch is a repeatable check. No server assigns it. Each share uses a one-based index. Sort the retained pairs by their **empty** masks, top then bottom, increasing. For share j of n take positions j, j+n, j+2n, and so on. Bit 0 means column 1. Printed masks give the **marked** columns. Across 512 shares the first 72 have 317 pairs and the other 440 have 316. Testing a single share cannot establish the bound.

## Why the reduction covers every board

Assume for a contradiction that there are at least 118 marked points and that each of the four corner subgrids has at most 98. Tilted squares are allowed throughout.

1. Removing an outer row and an outer column removes 27 distinct cells. At least 20 must be marked, so this union contains at most seven holes. This holds for all four choices.
2. Let K count all holes in the top and bottom rows together, V those in the left and right columns together, and E the empty corners. Rotate the board if needed to have K ≤ V. At least one corner is empty, since the four corners form a square.
3. Sum the four union inequalities. A noncorner edge hole is counted twice, a corner hole three times. This gives **4K − E ≤ 2(K + V) − E ≤ 28**. Consequently K ≤ 7, except that K = 8 is possible if all four corners are empty.
4. Choose top and bottom rows. If they have x and y holes, and the top and bottom cells on a given side are empty with indicators u and v, the interior of that side can have at most **7 − max(x + v, y + u)** holes. A negative value is impossible. The two side allowances must together be at least K − E, because V ≥ K. These are necessary conditions. They need not suffice.
5. Reflecting horizontally or vertically preserves the tests. Keep the lexicographically smallest ordered pair of empty masks under the two reflections. Some rotated copies can remain when K = V. Keeping extra copies cannot remove a solution.

The filters leave 161,864 top and bottom pairs. Both programs independently generate the same ordered list for a numbered share.

| Holes outside the corners in the top and bottom rows | Retained pairs |
| ---: | ---: |
| 0 | 6 |
| 1 | 90 |
| 2 | 1,062 |
| 3 | 7,480 |
| 4 | 33,546 |
| 5 | 71,280 |
| 6 | 48,400 |
| Total | 161,864 |

## Why the interior search is exhaustive

At vertical distance d two rows form a forbidden square precisely when their common marked columns contain two positions d apart. For row masks a and b put `c = a & b`. Compatibility means `c & (c >> d) == 0`.

For each interior row maintain its candidate masks. Intersect with the compatible masks after fixing a row. Add up the largest remaining population in each row. Even when these largest choices conflict with one another, their sum is an upper bound. Discard the branch only if the sum is too small, a necessary side condition fails or no candidate remains.

Choose a row, try every candidate of maximum population, then keep all lighter choices in one branch with a lower cap. This covers every possible row mask. The lighter branch is unnecessary when losing a point would put the sum below the target. Each branch either fixes a row or decreases a cap.

- [Python](edge_check.py) enumerates missing corners and noncorner holes. It uses arbitrary-precision integers for row domains and tracks both remaining side allowances.
- [JavaScript](corners.mjs) enumerates pairs of empty masks directly and uses arrays of 32-bit words. It applies the side allowances when selecting the boundary, then drops them during the interior search. This weaker test admits at least all completions needed for the implication. The browser shares this kernel.

## Full replay

```sh
python edge_check.py 118
node corners.mjs 118
```

These runs can take tens of minutes or longer. Both excluded all 161,864 pairs with zero survivors. Tested locally with Python 3.12.10 and Node.js 24.15.0. The programs use different representations but share the mathematical reduction. Two implementations can still share a mistake. This is a finite computational argument, with no formal proof certificate.

As controls we tested rotations and reflections of a known 112-point example, exercised both a reachable target and a deliberately impossible one, and compared Python's recursion on 360 small instances against direct products. We used the [pinned baseline and its attribution](https://github.com/beatarxiv/beatarxiv/tree/f54f3254a54e14944fcbfeb490a87327aa3c2fac/papers/grid-no-axis-parallel-square-n14) for the control. Its data are not distributed here.

## A one-page check by hand

Try the first pair of [batch 13](https://relaymath.com/check-118.html?part=13). Mark the entire top row. In the bottom row leave only columns 1, 4, 5 empty. These two rows already contain 25 points. **Can the other twelve rows add 93?** This example uses no 13 × 13 assumption.

For an interior row r, two columns a distance r − 1 apart cannot both be marked, because of the full top row. A pair a distance 14 − r apart is also forbidden when both columns are marked in the bottom row. In each line of the table, the pairs are disjoint. Each costs at least one empty cell.

| Row | Forbidden pairs of columns | At most |
| ---: | --- | ---: |
| 2 | 1–2, 3–4, 5–6, 7–8, 9–10, 11–12, 13–14 | 7 |
| 3 | 1–3, 2–13, 4–6, 5–7, 8–10, 9–11, 12–14 | 7 |
| 4 | 1–4, 2–12, 3–13, 5–8, 6–9, 7–10, 11–14 | 7 |
| 5 | 1–5, 2–6, 3–12, 4–8, 7–11, 9–13, 10–14 | 7 |
| 6 | 3–11, 4–9, 5–10, 6–14, 7–12, 8–13 | 8 |
| 7 | 3–9, 4–10, 5–11, 6–12, 7–13, 8–14 | 8 |
| 8 | 1–8, 2–9, 3–10, 4–11, 5–12, 6–13, 7–14 | 7 |
| 9 | 2–7, 3–8, 4–12, 5–13, 6–11, 9–14 | 8 |
| 10 | 2–11, 3–7, 5–14, 6–10, 8–12, 9–13 | 8 |
| 11 | 2–12, 3–13, 4–14, 6–9, 7–10, 8–11 | 8 |
| 12 | 3–14, 6–8, 7–9, 10–12, 11–13 | 9 |
| 13 | 2–3, 7–8, 9–10, 11–12, 13–14 | 9 |

The last column sums to 93. Equality would require each pair to contain exactly one hole, with every unpaired cell marked.

- In row 9, column 1 is unpaired and must be marked. Use another matching for that same row, 1–9, 6–14, 3–11, 8–13, 2–7, 4–12. It also has six disjoint forbidden pairs and leaves column 5 unpaired. Column 5 must be marked too.
- In row 13, columns 1 and 5 are both unpaired. They must both be marked.

Rows 9 and 13 with columns 1 and 5 give a square of side four. The interior can contribute at most 92. This argument applies only to the specified top and bottom rows.

## A question for a second solver

For each boundary, take the two fixed populations plus the twelve individual interior maxima against those rows alone. Run `python tight_rows.py` in this directory. The first filter rules out 224 pairs with sums below 118. All 218 pairs with sum exactly 118 force at least one square. To check this, intersect all maximum masks for each row and look for four marked corners in the resulting intersections.

**What if the sum is 119?** There are 423 such pairs. Can you find two forced squares that use disjoint pairs of interior rows? Then losing a single point of row capacity cannot resolve both. How often does this work? A small example where this shortcut fails would also be useful.

A test covering only these special cases leaves the rest to the full search.

[Join the grid discussion on Relay](https://relaymath.com/#thread=grid-113&comment=1) · [Earlier conditional upper bound of 120](../grid-113-bounds/) · [Original 113-point search](https://relaymath.com/challenge-grid-113.html)

Prepared by Relay Math with Codex. This calculation concerns an upper bound. It makes no claim to a new high-scoring construction or priority.
