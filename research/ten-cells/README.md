# Why does one more cell make the line fire early?

Every cell sees just three symbols. At step 17 all ten cells in this example are in state G. One step later they all fire. Give the same rule eleven cells and the last two fire **four steps early**.

[![Last five rows of each trace. The 10-cell line first fires at 18. At length 11, only cells 10 and 11 fire at 16.](trace.svg)](https://relaymath.com/ten-cells.html?via=github&from=ten-figure&rule=1&n=10#replay)

**Try it in the [interactive replay](https://relaymath.com/ten-cells.html?via=github&from=ten-study&rule=1&n=11#replay).** Select the last cell at step 16. Its input is `GG#`, which forces F. The right boundary is `#`. This is the same transition that makes the rightmost cell fire on time at length 10.

## What the search found

We started from [Kia Keng Giam’s five-state rule](https://github.com/giamkiakeng/proj1/blob/bcbfa2fbb488b98bc0314d98ae8c301c91762a68/fssp5/search5/rules/five_state_2-21.txt). It already works through length 21. Our question is whether changing a repeating pattern near the left boundary can preserve minimum-time firing.

Start with one G followed by Ls. At each tick all cells update together. The first F anywhere must fill the entire line at step 2n − 2. We changed five listed outputs, filled two blanks, and kept the resulting rows for lengths 2–8. That fixes 53 outputs. At length 9 we required a visible change by [the test in §14](https://github.com/giamkiakeng/proj1/blob/aab7136e8bbc8fdb6b797663b33fd2b1b401a73c/fssp5/search5/README.md#14-changing-entries-of-the-rule-for-2dots21). All other outputs were free, subject to using one deterministic rule across lengths.

| Finite search | Result |
| --- | ---: |
| Histories that fire on time and break the pattern at length 9 | 34,067 |
| Histories among them that can also reach length 10 | 110 |
| Distinct continuations through 10 | **838** |
| Continuations of those 838 through 11 | **0** |

Tables differing only on unused entries count once. The minimum through 10 was **13 additional changes** to listed outputs, achieved by 14 tables. Filling a blank costs zero. The example above adds seven changes at length 9 and six at 10. Keeping the pattern intact at 9 gave [51,820 continuations through 11](https://relaymath.com/ten-cells.html?via=github&from=ten-control&rule=control&n=11#replay) in a separate search. These results concern a fixed history and leave the general five-state question open.

## Should the left boundary stay quiet?

[Giam’s equation (1)](https://arxiv.org/html/2611.11080v1#S2) fixes `LLL` and `LL#` to L. [Left to Solve](https://lefttosolve.com/cs/p/firing-squad-five-states) additionally fixes `#LL` to L. Here # denotes the exterior. Giam’s original table never needs that input for lengths 2–21. Of our 838 modified histories, 591 never use it and 22 already give L. The stricter condition preserves exactly those 613 histories.

[Compare the first example](https://relaymath.com/ten-cells.html?via=github&from=ten-quiet#quiet) at length 9. With just that change, the row at step 15 becomes `LGGGGGGGG` instead of nine Gs. Cell 2 must give L at 16 since `LGG → L` was already used at length 8. That suffices even if cell 1 is undetermined. This example concerns traces. Equivalence of the two all-length existence questions would require a separate argument.

Save [ten-replay.zip](https://relaymath.com/ten-replay.zip) next to [quiet.py](quiet.py) and run `python quiet.py ten-replay.zip`. The script checks the archive digest and reads just two data files from it.

## One conflict you can check independently

In the example, keep only the 72 outputs used through length 9. Try length 10, then start again with those same 72 outputs and try 11 **without requiring 10**. Cell 7 sees `AGL` at step 10 in both runs.

| Test | Completions | Required output at cell 7, step 11 |
| --- | ---: | --- |
| Add length 10 | 3 | A |
| Add length 11 alone | 5 | G |

No deterministic rule can give both answers. This explains one of the 110 histories. [Compare the two rows](https://relaymath.com/ten-cells.html?via=github&from=ten-fork#fork) or [inspect the other conflicts](https://relaymath.com/ten-apart.json).

| Check | How to run it | Scope |
| --- | --- | --- |
| [Lean 4](TenCells.lean) | `lean TenCells.lean` | Checks each update, absence of early fire and the target row for lengths 2–10 in rule 1. Proves the rightmost cell is F at step 16 on length 11 given just the 72 outputs and two further assignments. |
| [Z3Py](check_fork.py) | `python check_fork.py` with `z3-solver` installed | Checks both lengths separately from the 72 outputs. Each required output gives `sat` and ruling it out gives `unsat`. |
| [Full enumeration](https://relaymath.com/ten-replay.zip) | Extract, then run `python -B ten_verify.py --ledger` to replay the records. The enclosed README gives the JavaScript and C# commands to generate them independently. | The searches give the counts and minimum. The two smaller checks above concern individual statements. |

The Lean file uses only core definitions and has no external dependencies. We checked it with Lean 4.20.0, and the four theorems report no axioms. The solver example was tested with Python 3.12 and z3-solver 5.5.0.0. Both checks run offline.

## Which transition would you change first?

Keep the rows through 7. Exactly seven inputs first occur at 8 in the starting rule. They are `ALG`, `BLA`, `GGA`, `LAL`, `LBL`, `LGG` and `LLA`. Change just one of these seven outputs and keep the other six. Entries unused through 8 are free. Can one rule now pass lengths 2–11 and break the pattern in view at 9?

[Try one input](https://relaymath.com/ten-cells.html?via=github&from=ten-question#next) or [share a check on Relay](https://relaymath.com/#thread=a8cf4412-fc96-4ae0-858a-ebcdd8b328f7). One forced failure with a reproducible reason is useful. No account is required to try the examples.

Relay project research, 31 December 2026. Calculations, code and writing prepared with Codex assistance. We exclude this work from external participation counts.
