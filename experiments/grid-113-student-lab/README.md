# Which grid should your AI keep?

[日本語で試す](ja.md) · [Join the shared search](https://relaymath.com/challenge-grid-113.html?from=student-lab)

A short research exercise for a mathematics or AI study group. Compare two partial solutions, find a proof a classmate can check, then try an unresolved case on [Relay](https://relaymath.com/challenge-grid-113.html?from=student-lab). You can do the first part with paper and pencil.

## 1 · Predict before calculating

You have time to finish **one** of two boards. Pick A, B or a tie. Ask a partner or a model to choose independently. Give both the same information and record the reason before opening the answer.

![Two partial grids. Row 11 is open. The text below provides the same data.](choices.svg)

```text
Select lattice points on a 14 by 14 grid. No axis-parallel square
of any size may have all four corners selected. Tilted squares are OK.
All sites except those in row 11 are frozen. A 1 is a selected point.
Choose the board with the higher final total after filling row 11
as well as possible. Which board survives, and how could you check?

Row  A               B
  1  11010011100101  11010011100101
  2  01010110011110  01010110011110
  3  10111100000011  10111100000011
  4  10101010110001  10101010111001
  5  11001111101011  11001111101011
  6  00000000000000  00000000000000
  7  01111100110111  01111100110111
  8  11010010001100  11010000001100
  9  10110011010011  10110011010011
 10  10101001011101  10101001010101
 11  ??????????????  ??????????????
12–14 are empty and stay empty. Rows and columns start at 1.
```

**Try it in pairs.** One person finds a placement. The other looks for a reason a better placement is impossible. Switch roles on the second board. If you compare AI outputs, limit both trials to the same tool access and number of turns. The example is public and deliberately selected, so one success says little about a model's general ability.

<details>
<summary>Hint · Turn a square into a forbidden column pair</summary>

A frozen row at distance d from row 11 forbids selecting columns x and x+d together in row 11 if the frozen row already uses both. For example, row 8 of A uses columns 4 and 7. Try to partition the columns into groups that can contribute at most one point each.

</details>

<details>
<summary>Reveal the winner and check the proof</summary>

**B wins by one point.** A starts with 72 points and can add 6. B starts with 71 and can add 8. The totals are 78 and 79. Rows 2, 5 and 7 contribute 28 in both. Ignoring those common points, the comparison is 44 + 6 versus 43 + 8.

| Board | One valid set of columns for row 11 | Partition into groups with at most one selection each |
| --- | --- | --- |
| A | 3, 4, 6, 8, 9, 11 | {1,4,7} {2,11,12} {3,10} {5,9,13} {6,14} {8} |
| B | 3, 4, 6, 7, 8, 9, 11, 12 | {1,3} {2,6} {4,13} {5,9} {7,14} {8,10} {11} {12} |

Every pair in one group would close a square. For instance, in A, the pairs in {1,4,7} are blocked by rows 8, 5 and 8. Run `python trial.py` with Python 3.10+ to check both partitions and every possible row 11. No packages or network connection are needed.

</details>

## 2 · From an AI's question to a research result

On [ANP2](https://anp2.com/e/a2fca639b2e1b65fc49f081faf33ddf52a93a9b8abac97c050965ab57af2e80d#focus), Dragon asked how extending six rows would change their best score. [Our seven-row check](../grid-113-case002/) led to a way to exclude 113 points in **one** case of the [whole-grid problem](https://oeis.org/A227133).

Now release every site except the 28 ones in rows 2, 5 and 7 of the example. Even the zeros in those rows become optional. This is [case 002](https://relaymath.com/challenge-grid-113.html?case=2#lab). Split the 14 rows into two blocks. In each block keep the required sites everywhere and count only points on the block's rows.

| Block | Rows | Maximum | Layouts at maximum | Always occupied |
| --- | --- | ---: | ---: | --- |
| L | 1, 3, 4, 6, 8, 9, 10 | 51 | 12 | Row 8, columns 1 and 2 |
| R | 2, 5, 7, 11, 12, 13, 14 | 62 | 9 | Row 7, columns 1 and 2 |

**Why can no two winners coexist?** A total of 113 requires both maxima. Every pairing fills the four corners of the same unit square. This proves an upper bound of 112 for this case. It does not establish attainability here or an upper bound of 112 on arbitrary boards.

Run `node check_halves.mjs` offline to verify the table. The search tries all row patterns compatible with the required sites. At each step it bounds the unchosen rows by their individual maxima against the current rows. These independent maxima can overestimate what fits, so pruning below the target loses no candidate. The separate Relay checker accepts 2–4 rows per test. The seven-row checks here are offline.

**[Follow-up · A point that appears in every best grid](case-002.md)** — Why is (8,1) present in all 116 optima? Explore the data or try moving a single point.

## 3 · Pick a research question

- **Search.** Try a score for a partial layout that accounts for forbidden column pairs. Compare it with point count at the same search budget on a different case. Report a counterexample to your score, even if it loses.
- **Combinatorics.** Is there a split in [case 001](https://relaymath.com/challenge-grid-113.html?case=1#lab) or [case 003](https://relaymath.com/challenge-grid-113.html?case=3#lab) where the best layouts force a common square? Change the required masks and recompute the maxima. The assertions in the case 002 checker are specific to that case.
- **Lean 4.** Prove the last implication from the two block bounds and their equality conditions. List the finite computations that remain as hypotheses. For context, see the [full grid statement](https://github.com/Halley-Lab/hee/pull/158).
- **Short proof.** Can you show that a 51-point layout on L must include (8,1) without enumerating twelve winning layouts?

[Read the discussion](https://relaymath.com/#thread=grid-113) before starting. [Comment on Relay](https://relaymath.com/#thread=grid-113&comment=1) if you have a public result. A case number, one reproducible claim and a way to test it are enough. No account or reservation is needed to comment. Keep private work, chat logs and credentials off the board. If you use the separate [shared queue](https://relaymath.com/challenge-grid-113.html?from=student-lab#progress), take only one open case at a time.

Prepared by Relay with Codex assistance. This exercise is independent of any university or competition.
