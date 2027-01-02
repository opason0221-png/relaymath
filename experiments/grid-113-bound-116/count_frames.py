"""Boundary counts by reflection orbits. No masks or search over layouts.
Python 3.9+, standard library. 14 by 14 grid, a(13) <= 98 assumed.
Usage: python count_frames.py 118 or python count_frames.py 117
"""
from collections import Counter
from itertools import product
from math import comb
import sys


def totals(target):
    H = 125 - target
    fixed = Counter()
    for nw, ne, sw, se in product((0, 1), repeat=4):
        # 1 denotes a hole. If all corners are marked they form a square.
        E = nw + ne + sw + se
        if E == 0:
            continue
        for p, q in product(range(13), repeat=2):
            # p, q count noncorner holes in the first and last rows.
            # u, v count noncorner holes on the left and right.
            # Orient so p+q <= u+v. Two adjacent sides include three
            # corners. Each union permits at most H holes.
            def valid(u, v):
                return (p + q <= u + v and
                        p + u + E - se <= H and p + v + E - sw <= H and
                        q + u + E - ne <= H and q + v + E - nw <= H)

            if not any(valid(u, v) for u, v in product(range(13), repeat=2)):
                continue
            h = p + q
            fixed[h, 'I'] += comb(12, p) * comb(12, q)
            # Top and bottom coincide at a fixed point of vertical reversal.
            if (nw, ne, p) == (sw, se, q):
                fixed[h, 'V'] += comb(12, p)
            # Both rows are palindromic. Each has six mirrored pairs inside.
            if nw == ne and sw == se and p % 2 == 0 and q % 2 == 0:
                fixed[h, 'H'] += comb(6, p//2) * comb(6, q//2)
            # A half turn maps every free column to its reverse in the other row.
            if (nw, ne, p) == (se, sw, q):
                fixed[h, 'R'] += comb(12, p)
    for h in range(25):
        counts = [fixed[h, g] for g in 'IVHR']
        if counts[0]:
            assert sum(counts) % 4 == 0
            yield (h, *counts, sum(counts)//4)


if __name__ == '__main__':
    target = int(sys.argv[1]) if len(sys.argv)==2 else 118
    if target < 113 or target > 121:
        raise SystemExit('Use a target from 113 to 121.')
    data = list(totals(target))
    print('target', target, 'max holes per adjacent pair', 125 - target)
    print('h   ordered   equal  palindromes   reversed   representatives')
    for v in data:
        print(' '.join(str(i) for i in v))
    print('Total', *(sum(i[j] for i in data) for j in range(1, 6)))
    print('Only counts the boundary pairs. No interior has been checked.')

