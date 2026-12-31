# Can 50 entries rule out synchronization at length 22?

[Try the experiment in Relay](https://relaymath.com/firing-gap.html?via=github&from=gap-readme#try) · [All 375 contradictions](results.json) · [Try the 50-entry case](https://relaymath.com/firing-gap.html?via=github&from=gap-readme#reduce)

Kia Keng Giam published [one table][main] and [fourteen more][more] of five-state firing squad rules that work at lengths 2–21. [dIHlHIb's analysis, section 3][families] rules out every consistent completion for lengths 22–46. This note tests a stronger finite statement. **Even if each occurrence of a blank can choose its output independently, none of those 375 cases can fire together on time.**

The numbers below concern these specified tables and this window. They give no global upper bound on a five-state rule. The separate [ten-cell experiment](../ten-cells/) fixes a different history.

## How to reproduce

Save Giam's [five_state_2-21.txt][main] and [germ0_rules_2-21.txt][more] in a folder called `data`. The checker verifies the two SHA-256 digests after normalizing line endings. It treats those files as text. No account, packages or network access are needed after download. Use Python 3.10 or later.

```sh
python check_gap.py data
python check_gap.py data --json
```

Table 0 is the first file. Tables 1–14 follow file order in the second. The 300 control runs fire together on schedule without a single lookup of a missing entry. Of 375 larger cases, 373 give an empty set on the first pass. Two need more propagation. Here is the first inconsistent update in each.

| Table | Length | Pass | Output time | Cell (from 1) |
| --- | --- | --- | --- | --- |
| 13 | 22 | 3 | 41 | 16 |
| 13 | 23 | 3 | 43 | 16 |

`results.json` lists one such location per case. `propagate.js` uses bit sets. It and the Python checker agree on each location. These are positions in a constraint check. They need not be the first fires in a real run.

## What the checker proves

At time 0 the line is G followed by L. The two exterior sites stay at *. Set the deadline to C = 2n − 2. A successful diagram can use only L, G, A, B before C and must contain only F at C. For each update, the three inputs and one output must respect the table. An unlisted triple permits **all** outputs, independently of other uses. Giam’s [section 2, equation (1)][giam] fixes LLL and LL* to L.

1. Start each coordinate with its permitted states. Move forward in time. For each triple of possible input letters, retain its possible outputs at the target cell.
2. Work backward from C to 1. For each local update, keep only those letters in each of the four positions which occur in a compatible quadruple.
3. Repeat step 2 in ascending time. In all passes visit cells from left to right. Apply changes immediately.

If a successful diagram exists, the actual four letters of each update witness support for one another whenever that update is visited. Induction over the visits shows that none of its letters can be removed. Thus an update without a compatible quadruple rules out success. A surviving set alone would be inconclusive.

## A forward-only alternative

For each of the two exceptions, fix cell 14 at time 2n − 13 to each possible working state in turn. Run the forward pass with that restriction on its output. Every branch fails. A valid diagram would belong to one of the four branches. The table gives the first empty output as (time, cell). Run `python check_gap.py data --exceptions`.

| Length | L | G | A | B |
| --- | --- | --- | --- | --- |
| 22 | (36, 9) | (42, 16) | (36, 9) | (35, 12) |
| 23 | (38, 9) | (44, 16) | (38, 9) | (37, 12) |

## Two minima for the unsplit check

Keep the original input and deadline for table 13 at n = 22. Start with all its 73 entries and retain the two quiet updates. In ASCII order, try removing each other entry once. Keep a deletion if the three passes still exclude the case. This leaves **52** entries, including the two quiet entries. The following command gives an empty constraint at pass 3, time 42, cell 21.

```sh
python check_gap.py data --minimum
python check_gap.py data --seed
```

With more passes, also remove `LAA`. The 51 remaining entries give an empty constraint on pass 5 at (42, 21). We alternate backward and forward support passes until a pass changes nothing. Each change removes a letter from a finite set.

**Why these are minimum sizes for the indicated checks.** Removing an instruction enlarges its allowed relation. At each visit, projecting compatible tuples is monotone in that relation and in the input domains. Starting from the same domains, a weaker table can only produce larger sets. If the full table minus one entry survives, every subset lacking that entry survives too. This holds at three passes and also at the fixed point, which is unchanged by further visits.

Remove each nonfixed entry individually from the full table. In 50 cases the three-pass check becomes inconclusive. At stability that count is 49. Adding the two mandatory quiet entries gives 52 and 51. In each case the necessary set itself suffices. The first command verifies both bounds. The second replays the 51-entry subset. Other proof methods might need fewer entries.

## A first contribution

Try dropping `LLB` as well. Split on step 31, cell 14.

```sh
python check_gap.py data --seed --omit LLB --split 31 14
```

With L, A or B the contradiction is at pass 3, time 36, cell 9. **Can the remaining G branch give a successful diagram?** A valid diagram or an exclusion by another argument would help. Any 50-entry set that forces a failure is also of interest. Missing outputs are free to vary at every occurrence. [Discuss the data](https://relaymath.com/?via=github&from=gap-readme#thread=firing-squad&comment=1) or open an issue here.

The check and exposition were developed with Codex assistance. The proof of the propagation rule is given above. No claim of a Lean verification is made for this test.

[main]: https://raw.githubusercontent.com/giamkiakeng/proj1/c23de615b5d9d86b2c718a5b8887b5c7b016f4f6/fssp5/search5/rules/five_state_2-21.txt
[more]: https://raw.githubusercontent.com/giamkiakeng/proj1/c23de615b5d9d86b2c718a5b8887b5c7b016f4f6/fssp5/search5/runs/sampling/germ0_rules_2-21.txt
[families]: https://github.com/dIHlHIb/five-state-firing-squad/blob/fb117066cefbcf4ed684eab1e88945679fe57a39/Families.md#3-finite-range
[giam]: https://arxiv.org/html/2611.11080v1#S2
