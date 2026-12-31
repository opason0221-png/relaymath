"""Relay grid 113, case 002. Python 3.10+, standard library, offline.

The ones in rows 2, 5 and 7 are required. All other sites are optional.
First look for a move in the 13 occupied rows. Then fill row 12.
Coordinates are one-based, from the top left.
"""
from itertools import combinations, product

N = 14
I = range(1, N + 1)
BOARD = """\
00111101001011
01010110011110
11100001100101
10111010111000
11001111101011
01001001011101
01111100110111
11010011100100
10110010010011
11100000001101
10001100000111
00000000000000
11111101001000
00010111111101""".splitlines()
PINS = {2: "01010110011110", 5: "11001111101011", 7: "01111100110111"}
REQUIRED = {(r, c) for r, s in PINS.items() for c in I if s[c-1] == "1"}
START = {(r, c) for r, c in product(I, repeat=2) if BOARD[r-1][c-1] == "1"}
SQUARES = [
    {(r, c), (r+d, c), (r, c+d), (r+d, c+d)}
    for d in range(1, N) for r in range(1, N+1-d) for c in range(1, N+1-d)
]
GROUPS = [(1, 2, 3), (4, 6, 8), (5, 11), (7, 9, 14), (10, 12, 13)]


def valid(points):
    return REQUIRED <= points and not any(q <= points for q in SQUARES)


def all_moves():
    """A new square must use the destination. Test all 73 x 81 moves."""
    targets = {(r, c) for r, c in product(I, repeat=2) if r != 12} - START
    assert len(targets) == 81 and len(START - REQUIRED) == 73
    legal = []
    disjoint = 0
    for target in sorted(targets):
        blockers = [q - {target} for q in SQUARES if q - START == {target}]
        assert blockers
        # A pair of disjoint blocking triples needs at least two removals.
        if any(a.isdisjoint(b) for a, b in combinations(blockers, 2)):
            disjoint += 1
        for source in sorted(START - REQUIRED):
            if all(source in triple for triple in blockers):
                assert valid((START - {source}) | {target})
                legal.append((source, target))
    assert disjoint == 79
    # The complete check below uses no blocker shortcut.
    assert set(legal) == {(a, b) for a in START - REQUIRED for b in targets
                         if valid((START - {a}) | {b})}
    assert legal == [((14, 6), (14, 13))]
    return legal[0]


def fill(points, groups, witness):
    """Check the short upper bound, the witness and the number of best fills."""
    assert len(points) == 101 and valid(points)
    assert all(r != 12 for r, _ in points)
    assert sorted(c for group in groups for c in group) == list(I)
    for group in groups:
        for a, b in combinations(group, 2):
            assert not valid(points | {(12, a), (12, b)})
    assert len(set(witness)) == len(groups)
    assert valid(points | {(12, i) for i in witness})
    # Every optimal completion needs exactly one column from each group.
    count = sum(valid(points | {(12, i) for i in choice})
                for choice in product(*groups))
    return len(points) + len(groups), count


def main():
    if not __debug__:
        raise SystemExit("Run Python without -O to enable verification.")
    assert len(REQUIRED) == 28 and len(SQUARES) == 819
    assert valid(START) and len(START) == 101
    source, target = all_moves()
    print("Only legal move outside row 12:", source, "->", target)
    before = fill(START, GROUPS, (1, 6, 7, 11, 12))
    after = fill((START - {source}) | {target},
                 [GROUPS[0], (4, 8), (6,), *GROUPS[2:]], (2, 4, 6, 10, 11, 14))
    assert before == (106, 6) and after == (107, 1)
    print("Total, number of best fills when only row 12 is free:")
    print("before", before, "after", after)
    print("This proves feasibility of 107 in case 002. It does not exclude 108.")


if __name__ == "__main__":
    main()
