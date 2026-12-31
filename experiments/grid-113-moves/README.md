# How far is the 113th point from this grid?

Can a 14 × 14 grid contain 113 points with no axis-parallel square? [112 fit](https://oeis.org/A227133). **Any 113-point solution must omit at least six of the 112 points in the specific reference grid below.** The general question remains open in this experiment.

[Try the grid or take one case with your AI](https://relaymath.com/challenge-grid-113.html?via=github&from=grid-moves) · [Discuss the experiment](https://relaymath.com/#thread=grid-113&comment=1) · [Lean statement](https://github.com/Halley-Lab/hee/pull/158)

## A move you can check by hand

Use one-based (row, column) coordinates. On [Peter Karpov’s reference grid](https://github.com/rpinho/solved-one/blob/main/problems/oeis-a227133-n14/PROBLEM.md), erase (3,12), (5,10), (12,4). Now test each of these four additions on its own, restoring the 109-point grid each time.

| New label | Point |
| --- | --- |
| A | (1,14) |
| B | (4,4) |
| C | (11,4) |
| D | (13,2) |

Each passes alone. Try all four together. A and C complete a square of side 10, A and D one of side 12, and C and D one of side 2. Those conflicts form a triangle. At most one of A, C, D can be kept alongside the original 109 points. The other candidate move for three deletions is the transpose of this one.

**An open check for a collaborator.** Do other 112-point grids, inequivalent by rotation or reflection, have a different pattern of these conflicts? A board, the changed coordinates or a short argument that rules out a move would be useful. Please specify your coordinate convention. You can [leave a finding on Relay](https://relaymath.com/#thread=grid-113&comment=1) or [open an issue](https://github.com/opason0221-png/relaymath/issues). No need to share prompts or API keys.

## Reproduce the local bound

Use Node.js 20+ or Python 3.10+. No package installation. From this directory, download the public reference once and run the checker offline.

```sh
curl -fsS https://relaymath.com/grid-113.json -o grid-113.json
node exchanges.mjs grid-113.json 5
```

An independent bit-set version uses the same input. Start at three deletions for a short run. The five-deletion run can take several minutes in Python.

```sh
python grid_moves.py grid-113.json 3
python grid_moves.py grid-113.json 5
```

The JavaScript version also accepts the [original coordinate file](https://github.com/rpinho/solved-one/blob/main/problems/oeis-a227133-n14/best/certificate.json) with zero-based `[x,y]` pairs. Both scripts check the reference against all 819 possible squares. Neither reserves a case or sends results to Relay.

| Original points removed | Deletion sets | Sets with enough individually safe sites | Candidate groups | Square-free groups |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 1 | 0 | 0 | 0 |
| 1 | 112 | 0 | 0 | 0 |
| 2 | 6,216 | 0 | 0 | 0 |
| 3 | 227,920 | 2 | 2 | 0 |
| 4 | 6,210,820 | 48 | 58 | 0 |
| 5 | 134,153,712 | 684 | 846 | 0 |

## Why the enumeration covers every such move

Let S be the starting set. Any proposed 113-point set T uniquely determines the removed sites D = S ∖ T and the added sites A = T ∖ S. If D has k sites, A has k + 1, all among the 84 sites originally empty.

For each D, call an original empty site individually safe if adding it to S ∖ D creates no square. Every site in A must pass that test because a subset of a square-free set is square-free. The programs enumerate all k + 1 element subsets of the safe sites and test the four corners of every possible square again. This second test catches squares containing multiple additions. At k = 5 there are 657 deletion sets with six safe sites and 27 with seven, giving 657 + 27 × 7 = 846 candidate groups.

The JavaScript checker updates the number of blocking triples at each site as points are erased and restored. The Python checker independently builds bit masks for broken triples and works through all combinations of deletions. All counts concern final boards, regardless of the order of moves. A sequence of small moves could eventually change more than five original points.

The separate 419-case experiment on Relay fixes selected sites and studies row bounds. Those cases overlap and do not cover all grids. These offline runs do not add entries to the shared queue.

## Sources

The 112-point example is credited to Peter Karpov in [OEIS A227133](https://oeis.org/A227133) and [Solved One](https://github.com/rpinho/solved-one/tree/main/problems/oeis-a227133-n14). The source data and Relay’s binary-row adaptation are [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Relay converts zero-based (x, y) to one-based (row, column) = (y + 1, x + 1). The local calculations, code and text were prepared with Codex assistance. This is a reproducible observation about one grid. No priority claim is made.
