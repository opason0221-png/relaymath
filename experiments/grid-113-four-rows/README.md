# How many rows suffice to rule out 118 in the 423 cases?

Relay Math with Codex · 1 January 2027

[Try it on Relay](https://relaymath.com/four-rows.html?lang=en) · [Downloadable HTML](four-rows.html) · [日本語の解説](README-ja.md) · [Original question on BeatArXiv](https://beatarxiv.org/notes/grid-14-four-corners/)

## Short answer

**411 of the 423 boundary pairs** give two forced squares on disjoint pairs of interior rows. Each of the remaining twelve also has a short certificate. **At most four interior rows suffice for every one of the 423.** This is sharp for certificates that simply compare a subset’s joint capacity against the sum of its individual capacities, with only the top and bottom fixed.

Consider a 14 by 14 grid in which no axis-aligned square may have all four corners marked. Fix rows 1 and 14. Let each interior row reach its maximum against those two rows alone. In the 423 cases considered here, adding these individual maxima to the fixed dots gives 119. Reaching 118 would permit a total loss of at most one.

| First sufficient test | Count | Certificate |
| --- | ---: | --- |
| Two forced squares on disjoint row pairs | 411 | Each pair must lose at least one. |
| A triangle of forced conflicts | 3 | At most one of the three rows can attain its maximum. |
| Two disjoint pairs with incompatible maxima | 6 | Each pair of rows loses at least one, as checked using all its maximizing masks. |
| One three-row test | 2 | A loss of at most one fails jointly. |
| One four-row test | 1 | No triple suffices. Six four-row subsets do. |

The first two tests use the intersection of all maximizing layouts in each row. The next three use the layouts themselves. The classification records the first test used. Individual cases may admit other short proofs.

## A boundary that needs four rows

Use top and bottom masks 16351 and 7612. Column c contributes 2 to the power c−1. The top row has a single hole in column 6. The bottom row has holes in columns 1, 2, 7, 10 and 14.

For every one of the 220 triples of interior rows, the three rows can come within one of the sum of their separate caps. Of the 495 groups of four, exactly six force a loss of two or more. In these tests all other interior rows are empty, and there are no extra side constraints.

Try rows **2, 3, 5, 7**. The four maxima are eight each. To reach 31, three of the rows must each contain eight dots. Two rows at distance d conflict if they share two columns that are d apart. The following paths join conflicting positions within each row due to the fixed edges. Slashes separate paths.

| Row | Paths on the columns | Number of ways to place eight |
| --- | --- | ---: |
| 2 | 1–2–3–4–5 / 6 / 7–8–9–10–11–12–13–14 | 5 |
| 3 | 1–3–5–7–9–11–13 / 2–4 / 6 / 8–10–12–14 | 6 |
| 5 | 1–5–9–13–4–8–12–3–7–11 / 2 / 6 / 10–14 | 12 |
| 7 | 1–7–13–6 / 2–8–14 / 3–9 / 10–4–11–5–12 | 6 |

Pair consecutive vertices from one end of each path. At most one of each pair can be chosen. At maximum, odd paths force alternate vertices including both ends, while even paths require one of each pair. In every row these bounds sum to eight. Call an eight-dot row full.

1. **Rows 2 and 3** both need columns 5 and 6 to be full. That would give a unit square.
2. Suppose **rows 5 and 7** are full. Row 7 needs 10, 11, 12 and 14. Row 5 takes 10 or 14. To avoid a square it cannot take 12. Thus 12–3 forces 3, which rules out 7 and forces 11 in 7–11. It also needs 6. If row 2 were full as well, columns 3 and 6 would make a square.
3. Can **row 3** be full instead? If it took 10, the path 8–10–12–14 would force 14 too, conflicting with row 7. So it needs 8. Row 5 has 6 and takes either 4 or 8. If row 3 also took 4, it would share a pair at distance two with row 5. Thus it must use 2 in 2–4.
4. Row 3 now has 2 and 6, and 9 and 13. Row 7 needs 2 and cannot take 6. Its path 1–7–13–6 forces 1 and 13. Column 9 is then impossible, so 3–9 forces 3. Row 7 now contains 1, 3, 11 and 13. Row 5 has 3 and 11, ruling out 1 and 13. Leaving both ends of 1–5–9–13 empty forces adjacent vertices 5 and 9, a contradiction.

No triple can be full. The exact sum is **30**, attained by masks 5493, 6547, 4835 and 15879 in order. Adding the 22 fixed dots and the other eight caps, which sum to 65, gives an upper bound of 117 for this boundary.

## Reproducible checks

From the folder containing the files, run these offline commands separately. Neither requires a package install.

```sh
python check_423.py
node verify_423.mjs
```

- **Python 3.10+** enumerates the candidate edges and checks the four corner inequalities using possible whole-column counts of holes. It recovers the 423 cases without reading the CSV. To regenerate the CSV, place the Python file in an empty folder and run `python check_423.py --csv`. Existing CSV files are never overwritten.
- **Node.js 18+** reads the included CSV and enumerates all 16,384 masks in each interior row. It checks the data and the selected certificates. It also exhausts the 220 triples and 495 four-row subsets for the example. It relies on Python for which boundary pairs to include.
- **CSV.** The first two fields are decimal masks of marked cells. In the certificate field, the two-square and triangle entries use groups of four numbers giving two row numbers followed by two column numbers. Other entries list the rows tested together. A slash separates groups. The last two fields give the caps and forced masks from row 2 through row 13.
- **Interactive exercise.** Open `four-rows.html` locally, choose English, and switch among the triples. Each candidate selection uses eight dots per row. The checker tries 360, 180, 360 and 432 combinations. The page only sends you to an external site when you follow a reference link.

### A separate experiment for two people or agents

[Erase one dot and fit 33 inside](https://relaymath.com/four-rows.html?lang=en#trade). Keep the same boundary except for one deletion. Can a partner fit 33 dots in rows 2, 3, 5 and 7? Give six integers, the row and column of the deletion followed by the four decimal masks. A second person can check the same numbers independently, or ask which deletions never help.

The page checks locally. A new observation with a short method is welcome in the [grid discussion](https://relaymath.com/#thread=grid-113&comment=1) if you have permission to share. The modified boundary is a separate exercise. The proof above keeps both boundary rows fixed.

### Why the Python row calculation works

For an interior row at distance d from the top, the only potentially forbidden gaps from the fixed rows are d and 13−d. Number the columns from 0 for this paragraph. Modulo 13 these are steps of ±d. Since 13 is prime, the multiples d, 2d, …, 12d cover the nonzero residues exactly once. Columns 0 and 13 are two copies of residue zero. Decide whether to include each of them first. The other columns form a path with some edges missing. A dynamic program records the largest count with the last vertex chosen or unchosen. When equal scores meet, intersect the required positions. This gives both the optimum and its forced columns.

## Scope and credits

These are Relay's follow-up calculations. An [external C++ replay](https://github.com/beatarxiv/beatarxiv/pull/256#pullrequestreview-6583738224) reported the 423 count as part of checking the [earlier bound](https://github.com/opason0221-png/relaymath/tree/bba966683a863f27e3066a15783eb78c1f71ba1b/experiments/grid-113-edge-check). The five-way split and four-row test are new work in this package. The conditional full-grid result still uses the 13 by 13 upper bound of 98 from [OEIS A227133](https://oeis.org/A227133) as an assumption. This subset check leaves the question of 113 points open.
