"""Check the two-board prediction exercise. Run offline with Python 3.10+."""
from itertools import combinations, product

A = [
    "11010011100101",
    "01010110011110",
    "10111100000011",
    "10101010110001",
    "11001111101011",
    "00000000000000",
    "01111100110111",
    "11010010001100",
    "10110011010011",
    "10101001011101",
]
B = A.copy()
B[3], B[7], B[9] = "10101010111001", "11010000001100", "10101001010101"
COLUMNS = range(1, 15)
SQUARES = [frozenset(product((r,r+d),(c,c+d))) for d in range(1,14)
           for r in range(1,15-d) for c in range(1,15-d)]
assert len(SQUARES) == 819


def solve(board, groups, witness):
    points = {(r,c) for r,line in enumerate(board,1)
              for c,bit in enumerate(line,1) if bit == "1"}
    assert not any(s <= points for s in SQUARES)
    forbidden = {tuple(sorted(c for r,c in s if r == 11))
                 for s in SQUARES if any(r == 11 for r,c in s)
                 and all(r == 11 or (r,c) in points for r,c in s)}
    assert sorted(c for g in groups for c in g) == list(COLUMNS)
    assert all(p in forbidden for g in groups for p in combinations(sorted(g),2))
    assert len(witness) == len(set(witness)) == len(groups)
    assert set(witness) <= set(COLUMNS)
    extended = points | {(11,c) for c in witness}
    assert not any(s <= extended for s in SQUARES)
    masks = [(1<<(i-1)) | (1<<(j-1)) for i,j in forbidden]
    options = [m.bit_count() for m in range(1<<14) if not any(m & p == p for p in masks)]
    assert max(options) == len(groups)
    print('Start', len(points), 'best addition', max(options),
          'optimal rows', options.count(max(options)), 'final', len(extended))
    return len(extended)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so all checks are enabled.")
    left = solve(A, [(1,4,7),(2,11,12),(3,10),(5,9,13),(6,14),(8,)], [3,4,6,8,9,11])
    right = solve(B, [(1,3),(2,6),(4,13),(5,9),(7,14),(8,10),(11,),(12,)],
                  [3,4,6,7,8,9,11,12])
    assert (left,right) == (78,79)
