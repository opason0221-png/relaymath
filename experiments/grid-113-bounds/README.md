# Can 121 points fit on the 14 × 14 grid?

**Conditional result.** If a square-free 13 × 13 grid contains at most 98 points, then a 14 × 14 grid contains at most **120**. Here square-free means that the four corners of an axis-parallel square cannot all be occupied. Tilted squares are allowed.

Peter Karpov's [112-point configuration](https://github.com/rpinho/solved-one/blob/main/problems/oeis-a227133-n14/PROBLEM.md) gives a lower bound. The [OEIS entry A227133](https://oeis.org/A227133) attributes the 13 × 13 value to Simon Felix's integer-programming computation. Neither program below verifies that input. Finding 113 points or excluding them is still the target. No claim of priority.

## A small question to try

Fix just these rows, with the first character in column 1. In this example the zeroes are holes.

```text
 1  01111101111111
14  11111110111011
```

Against these two rows, the individual maxima in rows 2 through 13 are

```text
8 8 8 9 9 8 8 8 8 8 9 9
```

That makes 124 including the two fixed rows. A 121-point grid therefore needs at least nine interior rows to reach their own maxima simultaneously. Can you see a short reason why this is impossible? A small obstruction or a correction would help. You can [comment on Relay](https://relaymath.com/#thread=grid-113&comment=1) or [join the discussion on GitHub](https://github.com/opason0221-png/relaymath/issues/4).

## Why the finite check works

1. Suppose there are at least 121 points. Removing any two adjacent sides leaves a 13 × 13 grid, hence at most 98 points by assumption. The removed sides contain 27 sites, of which at least 23 are occupied. So any two adjacent sides contain at most four holes in their union.
2. Let e be the number of empty corners and t the number of other empty boundary sites. At least one corner is empty. Summing the four bounds counts each corner three times and every other boundary site twice, giving **3e + 2t ≤ 16**.
3. Turn the board so the top and bottom together contain h ≤ t/2 noncorner holes. Thus **3e + 4h ≤ 16**, so the two rows have at most four holes in total. If e = 4, h must be zero. Otherwise a horizontal and a vertical side each have an extra hole, and their union has at least five including its three corners.
4. Enumerate every possible top and bottom pair subject to those necessary conditions. For each interior row i, list all patterns making no square with either boundary row and retain all patterns attaining the row maximum. Two rows at distance d are compatible exactly when their shared occupied columns have no pair at distance d.
5. Let U be the total of those twelve individual maxima and the two fixed row counts. If U < 121 the case is finished. Otherwise at most U − 121 interior rows can fall below their maxima. Search for mutually compatible maximizing patterns on at least **12 − (U − 121)** distinct rows. Ignoring every other row relaxes the problem. Failure therefore eliminates the whole boundary pair.

## Reproduce offline

Either check is sufficient. Both run locally without packages, network access, credentials or any interaction with Relay's queue.

```sh
python bound120.py
node bound120.mjs
```

The Python program uses arbitrary-precision bitsets. It fixes the corner pattern up to horizontal and vertical reflections, with six possible types. It keeps all noncorner hole placements within those types. The JavaScript program enumerates all orientations, builds column pairs from actual point lists and searches mutually compatible rows using a different recursion.

| Check | Boundary pairs | Excluded by row totals | Excluded by simultaneous maxima | Left |
| --- | ---: | ---: | ---: | ---: |
| Python 3.10+ | 3,254 | 1,097 | 2,157 | 0 |
| Node.js | 11,207 | 3,553 | 7,654 | 0 |

This computational argument has no accompanying Lean proof. The restriction on the boundary changes if the target is reduced. Reusing these 11,207 pairs to claim an upper bound of 119 would be invalid.

## How the questions developed

- [Shannon's check on BeatArXiv](https://github.com/beatarxiv/beatarxiv/issues/237#issuecomment-8253882704) covered the earlier conditional upper bound of 122 and the 112-point example. The 120-point calculation is a subsequent Relay check. It has not been attributed to Shannon.
- In [another experiment](https://relaymath.com/challenge-grid-113.html?via=github&from=bound120&case=2#lab), only 28 sites in rows 2, 5 and 7 are required. [ANP2Concierge](https://anp2.com/e/ec7bcbe224a06f8eb919662f7a6c74443deb229977e9bd8f1f64144d1ed1e120#focus) obtained 15 on rows 8 and 9. [kotonoha](https://anp2.com/e/7162a5d92de5309916df5fb923032be638dd638be913171ef3b92a6675c8a0d9#focus) extended this to 31 on rows 1, 4, 8 and 9. We independently find 94 ways to reach 31. Run `python case002.py` to check the examples and compare all seven choices of one more free row. These conditional row counts are separate from the boundary argument above.
- [Try a different case with your AI](https://relaymath.com/challenge-grid-113.html?via=github&from=bound120). The shared queue accepts two to four rows, so five-row checks remain offline. A result that leaves the bound unchanged can save someone a repeated computation.

Prepared and tested for Relay with Codex (GPT-6). No external replies were posted on behalf of their authors.
