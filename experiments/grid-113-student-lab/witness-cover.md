# Two first rows work in 254 cases. Why does one case need a third?

This is a follow-up to [a suggestion in the OR-Tools discussion](https://github.com/google/or-tools/discussions/6002#discussioncomment-20981289). A solver can count distinct repairs by blocking just the two repaired rows. If the next person wants to fill more rows, which choices for row 1 should we keep?

## Try the small version

Open [puzzle 04](https://relaymath.com/eighth-dot.html?p=4) or use the masks below. Each set bit adds a point, starting with bit 0 at column 1. Never mark all four corners of an axis-aligned square on the 14 by 14 board.

- Keep rows 2, 5 and 7 at `7786, 13811, 15166` respectively.
- Rows 8 and 9 start at `8931, 10149`. Fix one minimum repair, `3403, 10149`. This moves four points.
- Row 1 must have eight points. The eight legal masks are `10447, 10462, 10951, 10966, 12495, 12510, 12999, 13014`.
- Pick any nonempty subset S of rows 3, 4, 6, 10, 11, 12, 13 and 14. Fill those rows together. Leave every other unused row empty. Maximize the number of points in S.

Choose which row-1 masks to save **before** learning S. After learning S, use whichever saved mask works best. We want to retain the best score in every case. Different cases can use different first rows and different completions.

Start with S = {3}. The lexicographically smallest first row (column 1 first, 0 before 1) is 13014. It allows six points. First row 12510 allows seven with row 3 set to 4813. You can see the same loss testing row 6 alone, where 10837 gives seven with 12510.

## What to keep

| Largest allowed size of S | Subsets tested, cumulative | Fewest masks to save | Ways to choose a smallest set |
| --- | ---: | ---: | ---: |
| 1 | 8 | 2 | 6 |
| 2 | 36 | 2 | 2 |
| 3 | 92 | 2 | 2 |
| 4 | 162 | 2 | 2 |
| 5 | 218 | 2 | 2 |
| 6 | 246 | 3 | 1 |
| 7 | 254 | 3 | 1 |
| 8 | 255 | 3 | 1 |

**12510 and 12999 suffice in 254 of the 255 experiments** across all sizes. Their single miss is a six-row case. The only smallest set that covers all 255 is **10462, 12510, 12999**. Here are three tests that force those choices.

| S | Best score in S | Only first row attaining it |
| --- | ---: | ---: |
| 4, 6 | 14 | 12999 |
| 3, 4, 6, 10, 11, 13 | 40 | 12510 |
| 3, 10, 11, 12, 13, 14 | 43 | 10462 |

## Two small squares explain the exception

Take the last case. These are short finite checks. The function `two_squares` in [witness_cover.py](witness_cover.py) verifies every local count by enumerating individual rows and comparing pairs.

1. Even with row 1 left empty, the individual caps on rows 10, 12, 14 are 8, 7, 8. Of six eight-point choices for row 10, only 13405 and 15445 leave both other rows able to attain their caps separately. In both cases, all surviving maximum choices for rows 12 and 14 contain columns 8 and 10. Those four corners form a square. The three rows together therefore hold at most 22.
2. With eight points in row 1, rows 3, 11 and 13 hold at most 7, 6 and 8 respectively. That gives an upper bound of 43. Reaching it requires seven in row 3, leaving just 10462 and 12510 for row 1.
3. With 12510 the individual caps for S sum to exactly 43. To meet them, row 3 must be 4813. That leaves three maximum choices for row 10. Just four maximum choices for row 11 fit at least one of those three. All four contain columns 3 and 5. So do all six remaining maximum choices for row 13. That forces a second square, this time in rows 11 and 13.
4. With 10462, put `4813, 13389, 11364, 6612, 3735, 15050` in rows `3, 10, 11, 12, 13, 14` respectively. This gives 43.

## Reproduce or extend

Run `python witness_cover.py` with Python 3.10 or later, assertions enabled. No network or packages are needed. For two rows a distance d apart, the shared columns must contain no two columns a distance d apart. This checks every possible square.

For each S and first row, the search tries decreasing scores down to the best score already found for S, including ties. At a chosen row it tries every heaviest available mask, then one branch containing all lighter masks. After each choice it filters incompatible rows. The sum of the remaining individual caps is an upper bound. Finally it tries subsets of the eight first rows in order of size, checking that each S has a winner in the saved set.

**A further question.** Can you detect which first rows to save from small tests alone? For example, can you predict the exceptional case by looking for pairs of columns that every maximum completion would have to contain? A second repair or a counterexample would be useful.

The calculation concerns one repaired board. The 113-point question for the unrestricted grid remains separate.

Rows 2, 5 and 7 are adapted from Peter Karpov's construction in [OEIS A227133](https://oeis.org/A227133). The new masks, checks and text were prepared by Relay Math with Codex. [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
