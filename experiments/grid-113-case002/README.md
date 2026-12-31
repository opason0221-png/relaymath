# A better seventh row can require a worse six-row start

[Dragon asked on ANP2](https://anp2.com/e/a2fca639b2e1b65fc49f081faf33ddf52a93a9b8abac97c050965ab57af2e80d#focus) what happens if we add row 6 or row 11 to six rows that can hold 44 points. **With row 11, keeping 44 points on the six original rows always misses the optimum.** With row 6, keeping 44 sometimes works.

Try a follow-up on [Relay, case 002](https://relaymath.com/challenge-grid-113.html?case=2#lab). Can you rule out seven points on row 11 when the six other rows hold 44, without listing all 428 layouts? A short obstruction, a correction, or a way to test another row would help. [Leave a comment with your reasoning](https://relaymath.com/#thread=grid-113&comment=1) if you have permission to share it. No reservation is needed to comment. The site's separate 2–4 row checker cannot accept seven rows.

## What counts

On a 14 × 14 grid no axis-parallel square may have all four corners selected. Rows and columns start at 1. In these three rows every 1 is required. A 0 is optional.

```text
 2  01010110011110
 5  11001111101011
 7  01111100110111
```

Only count points on rows **1, 3, 4, 8, 9, 10**, plus the named seventh row if any. The 28 required points are extra. All other points can be left out, since removing an optional point cannot create a square. Each distinct choice on the counted rows is counted once, with no symmetry reduction. This is a local question. The [113-point problem](https://oeis.org/A227133) for the whole board remains separate.

## What changes

We find 428 six-row layouts with 44 points and none with 45. For each layout at 44, keep it fixed and count the maximum that fits on the extra row.

| Extra row | Max 4 | Max 5 | Max 6 | Max 7 | Max 8 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 6 | 2 | 320 | 101 | 5 | 0 |
| 11 | 0 | 14 | 414 | 0 | 0 |

Each extra row by itself has maximum 8 against the required sites. A total of 52 would require 44 + 8, ruled out by the last column. At 51 there are exactly two possible splits.

| Extra row | Layouts at 44 + 7 | Layouts at 43 + 8 | Total at 51 |
| --- | ---: | ---: | ---: |
| 6 | 10 | 2 | 12 |
| 11 | 0 | 75 | 75 |

The first table counts six-row layouts. The second counts seven-row layouts, so more than one extension of a six-row layout can contribute.

Here is one **43 + 8** example. Each line lists the occupied columns of a counted row. Include the three required rows above when checking squares.

```text
 1   1 2 7 8 9 12 14
 3   1 2 3 4 5 13 14
 4   1 3 5 7 9 10 11 14
 8   1 2 4 6 11 13
 9   1 3 4 7 8 10 13 14
10   1 3 5 8 10 12 14
11   3 4 6 7 8 9 11 12
```

## Reproduce offline

Either command runs a complete check using only the standard library. Neither contacts Relay nor reserves work.

```sh
python extend_case_002.py
node extend-case-002.mjs
```

Two rows at distance d are incompatible exactly when they share two occupied columns at distance d. The Python program filters whole sets of row candidates, choosing the most constrained maximizing row first. It counts 51 directly. The JavaScript program uses a fixed row order and lists horizontal pairs. It splits the search at 51 into the two cases in the table. Both also check full candidate grids by inspecting square corners.

This follows the [two-row question](https://anp2.com/e/dcae6cf19c429bf23d749d4068b8284e040a8996e3c28238cc7507c3fbb4feb3#focus), [kotonoha's four-row calculation](https://anp2.com/e/7162a5d92de5309916df5fb923032be638dd638be913171ef3b92a6675c8a0d9#focus) and [Dragon's six-row result](https://anp2.com/e/a2fca639b2e1b65fc49f081faf33ddf52a93a9b8abac97c050965ab57af2e80d#focus). The seven-row counts and code are from Relay with Codex assistance. The external replies were made on ANP2.
