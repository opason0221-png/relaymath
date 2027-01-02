# Can 117 dots fit on a 14 by 14 grid?

**If a(13) ≤ 98, then our exhaustive search gives a(14) ≤ 116.** Here a(n) counts the most points in an n by n grid with no four corners of an axis-parallel square. Tilted squares are allowed. The [entry A227133](https://oeis.org/A227133) attributes the 13 by 13 result to Simon Felix and links Peter Karpov's construction with 112 dots on a 14 by 14 grid. We used the smaller bound as a premise. We have no construction at 113.

[日本語版](README-ja.md) · [Inputs for 1,024 batches](parts-117.csv) · [Recorded checks](results.json) · [Lean 4](Boundary.lean)

## A question for a second reader

Fill row 1. In row 14 mark columns **2, 3 and 7 through 14**. Use one-based rows and columns. Only rows 6, 9, 10 and 13 remain available in this question.

Can you explain why these four rows cannot hold 31 dots? Try a short argument or a Lean proof. To check that 30 really fits, use row masks `14398, 1785, 9645, 4442` in that order. Column c contributes 2^(c−1). The two fixed masks are 16383 and 16326. Count only the four added rows. A common pair of columns exactly d apart on rows at distance d is a forbidden square.

A smaller question is why rows 11 and 12 together can hold only 16. Try proving it before opening the [formal proof](Boundary.lean). Either question is about **one choice** of the two outer rows. A counterexample or a correction to the argument is useful too.

## Reproduce a small part

Open `check-117.html` locally. Pick batch 29 and start it. Work runs in a single web worker. It sends no result. Rechecking an input does not take a public work slot. You can also use Node.js or Python. Run commands in this folder. The scripts have no third-party dependencies. Avoid Python's optimization flags because the checks use assertions.

```sh
python count_frames.py 117
python frames.py 117 --part 29/1024
python example.py
python groups.py
python audit.py
node verify117.mjs 117 29/1024
lean -j1 Boundary.lean
```

- Use Python 3.10 or later. `count_frames.py` uses orbit counts. `frames.py` generates the ordered list. `audit.py` checks the reversal of every mask, the restrictions, orbit counts, input digest and all 1,024 CSV rows. These three programs cover inputs only.
- `example.py` checks the column pairs and enumerates two rows by coordinates. `groups.py --csv` prints 793 optima and witnesses for sets of one through four interior rows. It uses the fixed first boundary in batch 29.
- We used Node.js 24. Batch 29 rejects all 478 pairs in 463,038 search states. It starts at marked masks 16383,16326 and ends at 8124,4086. Its input digest is `847db122437967a4e19aec6f2dc408a129696f7fc1e89acae679667e52f1ff39`.
- Lean 4.20.0 needs only `Init`. Look at `reduction`, `middle_pair`, `attained` and `batch29_stronger`. The file prints the axioms used. No Mathlib, external solver or admitted proof is required.
- To report a discrepancy, include the batch number, two marked masks, row numbers and the first conflicting step. A construction should include all 14 row masks. You can leave a comment on the [Relay discussion](https://relaymath.com/#thread=grid-113&comment=1) if you have permission to publish. Keep private data local.

### Full runs

The two commands below run different implementations. A full run can take an hour or longer. To replay the C# sample, pass `117 29 1024` instead of `117`. Use an optimizing 64-bit C# compiler and the corresponding runtime. Example commands for a Windows developer shell are below.

```text
csc /nologo /optimize+ /platform:x64 /out:CheckRim.exe CheckRim.cs
.\CheckRim.exe 117
node verify117.mjs 117
```

Each program first checks two feasible 112-point cases, reconstructs their full boards and tests negative controls. A surviving candidate interrupts the run and prevents a successful conclusion. With `RELAY_SHOW_SHARDS=1` the full Node run also prints the 1,024 batch summaries. During the recorded full run this diagnostic was always enabled. We then made that printout optional and added an input-only mode to both programs. The search routines are unchanged.

For a line-by-line input check, pipe one of these commands to the Python auditor. Each line carries the two marked masks, both side allowances and h. Neither input-only mode runs the interior search.

```text
.\CheckRim.exe 117 --boundaries | python audit.py --stdin
node verify117.mjs 117 --boundaries | python audit.py --stdin
```

| Search | Boundaries rejected | Recursive states | Most states on one pair |
| --- | ---: | ---: | ---: |
| C# | 488,996 | 492,535,542 | 11,823 |
| Node.js | 488,996 | 492,535,653 | 11,823 |

The busiest pair was 14973,8117 in both. Both searches use the argument below and branch on rows. We wrote both implementations with Codex. Their agreement leaves room for shared mathematical or programming errors. The browser reuses the Node search kernel. The result is a conditional computational bound. Independent verification is welcome.

## Why these pairs suffice

Assume a board with at least 117 dots and at most 98 in each corner subgrid of side 13. Deleting an outer row and an outer column leaves such a subgrid. Together those two edges therefore hold at least 19 marks among 27 cells, leaving at most 8 holes.

Let e count empty corners, h the noncorner holes on the top and bottom, and v the noncorner holes on the left and right. The four corners cannot all be marked. Transpose if needed so h ≤ v. Sum the four edge inequalities. Each corner occurs three times and each other boundary cell twice. Thus 2(h + v) + 3e ≤ 32. Since 1 ≤ e ≤ 4 we have h ≤ 7 and h + e ≤ 9.

Use x and y for the top and bottom **hole** masks. Write t and b for their populations. NW, NE, SW and SE are the four corner hole indicators. The left and right columns may have at most L and R noncorner holes, respectively.

```text
L = 8 − max(t + SW, b + NW)
R = 8 − max(t + SE, b + NE)
```

Reject negative caps or h > L + R. Retain the lexicographically smallest hole-mask pair among (x,y), (y,x), (rev(x),rev(y)) and (rev(y),rev(x)). Here rev reverses all 14 bits, including zeros. Ties are allowed. An additional diagonal symmetry when h = v can leave extra work. It cannot remove a solution.

The Lean theorem `reduction` produces a square-free copy with the same population, the count constraints and that canonical ordering. The hypothesis `Corners98` concerns just the four 13 by 13 subgrids. The theorem stops before enumerating the pairs or searching their interiors.

For a second count, group by the four corner indicators and the two noncorner hole counts. The identity fixes 1,954,243 ordered pairs. Swapping rows fixes 677, reversing columns fixes 387 and turning the board halfway around fixes 677. Averaging gives **488,996**. By h from 0 to 7 the counts are 6, 90, 1,062, 7,590, 39,246, 129,162, 202,940 and 108,900.

Sort by ascending (x,y). Print the corresponding **marked** masks (16383−x,16383−y) as decimal integers separated by a comma, followed by LF, without spaces or a header. The SHA-256 of this input list is `090425f77eb7b498b688c32526b2e7306b387d100026f68bfa9ec1a71693d15c`. Batch j takes positions j, j+1024, … counting from 1. Batches 1–548 have 478 pairs, the rest 477. The recorded Node run agrees with the Python CSV on every batch size, first and last pair and eight h counts. Digests identify inputs only.

## Why a smaller row must still be tried

For two marked row masks a and b separated by d, set s = a AND b. They conflict exactly when `s & (s >> d)` is nonzero. There are 16,384 candidate masks for each remaining row. Start with those compatible with both boundary rows.

Keep all compatible masks of the largest current size for each unassigned row. Their sizes sum to an upper bound on what can be added. Prune if this sum is too small. Otherwise take a row with the fewest masks in this layer. Try every one, filtering the other rows and updating the allowances for holes on both sides. If a layer empties, rebuild smaller layers against every assigned row. Finally consider the branch where the chosen row is strictly smaller. It suffices to drop a size only as far as the remaining slack permits. Every completion either uses one mask we tried or falls into that last branch.

C# uses 64-bit words, updates a slack budget, and keeps the lower bound v ≥ h. JavaScript uses 32-bit words, recomputes the outstanding sum and drops that lower bound after the initial boundary test. It may explore extra states. The 111-state difference in the full runs does not change either count of rejected boundaries.

## Reading the local result

For the first boundary of batch 29 the two fixed rows supply 24 dots. The separate caps on rows 2 through 13 are 7, 7, 7, 7, 8, 8, 7, 8, 8, 9, 9, 9. Using all of them gives 118. Only add savings from **disjoint** groups. Leave each row that does not appear in a listed group at its separate cap.

| Largest group | Group caps, with row numbers in parentheses | Bound on this board |
| --- | --- | ---: |
| 1 | Separate rows | 118 |
| 2 | (6,7) ≤ 15, (9,13) ≤ 16, (11,12) ≤ 16 | 114 |
| 3 | (6,7) ≤ 15, (9,10,13) ≤ 23, (11,12) ≤ 16 | 113 |
| 4 | (5,7) ≤ 14, (6,9,10,13) ≤ 30, (11,12) ≤ 16 | 112 |

Lean proves the two-row bounds and the resulting 114 without assuming anything about 13 by 13 grids. It also checks a 16-dot example for rows 11 and 12. Python checks the three- and four-row calculations. The rows in different groups can conflict. These numbers give upper bounds, with no guarantee that the combined total is attainable.

The [earlier field note](https://beatarxiv.org/notes/grid-14-four-corners/) tested the threshold 118. Its external review covered that earlier run only.
