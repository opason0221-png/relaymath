"""Find a forced square when the individual row bounds sum to 118.

Run beside edge_check.py with Python 3.10+. No files are written.
Relay Math with Codex.
"""
from itertools import combinations

from edge_check import FULL, LAST, allowed, borders, rows, weight


def intersection(options):
    common = FULL
    while options:
        bit = options & -options
        common &= rows[bit.bit_length() - 1]
        options ^= bit
    return common


def square(forced):
    for i, j in combinations(forced, 2):
        gap = j - i
        both = forced[i] & forced[j]
        starts = both & (both >> gap)
        if starts:
            c = (starts & -starts).bit_length()
            return (i, j), (c, c + gap)
    return None


def inspect(top, bottom):
    # Ignore the side allowances. Only test against the two given rows.
    options = {r + 1: allowed(top, r) & allowed(bottom, LAST - r)
               for r in range(1, LAST)}
    caps = {r: rows[v.bit_length() - 1].bit_count() for r, v in options.items()}
    total = top.bit_count() + bottom.bit_count() + sum(caps.values())
    if total != 118:
        return total, None
    forced = {r: intersection(v & weight[caps[r]]) for r, v in options.items()}
    return total, square(forced)


def main():
    checked = below = exact = one_extra = 0
    for top, bottom, *_ in borders(118):
        checked += 1
        total, conflict = inspect(top, bottom)
        if total < 118:
            below += 1
        if total == 119:
            one_extra += 1
        if total == 118:
            if not conflict:
                raise SystemExit(f"No forced square at {top}, {bottom}.")
            exact += 1
    print("Pairs", checked, "below 118", below, "equal to 118", exact)
    print("All equality cases force a square.")
    print("Pairs still needing another test:", checked - below - exact)
    print("Of those, sums of 119:", one_extra)
    if (checked, below, exact, one_extra) != (161864, 224, 218, 423):
        raise SystemExit("Counts differ from the published check.")


if __name__ == "__main__":
    main()

