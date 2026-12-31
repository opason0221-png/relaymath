"""Conditional upper bound for the square-free 14 by 14 grid (OEIS A227133).

Run with Python 3.10 or later, no packages: python bound120.py
Assumption: every contiguous 13 by 13 window has at most 98 selected points.
There is no search for the 13 by 13 value here. See the accompanying note.
"""

from collections import Counter
from itertools import combinations, product

N, END, TARGET = 14, 13, 121
MASK = (1 << N) - 1
ALL_ROWS = (1 << (1 << N)) - 1


def bits(value):
    while value:
        bit = value & -value
        yield bit.bit_length() - 1
        value -= bit


# All 16,384 possible row layouts. Bit m in an option set denotes layout m.
has = [0] * N
size = [0] * (N + 1)
for m in range(1 << N):
    size[m.bit_count()] |= 1 << m
    for j in bits(m):
        has[j] |= 1 << m


def permitted(boundary, gap):
    """Keep rows that make no square at this gap with this boundary."""
    keep = ALL_ROWS
    for x in bits(boundary & (boundary >> gap)):
        keep &= ~(has[x] & has[x + gap])
    return keep


def enough_maximal_rows(top, bottom):
    maximum = {}
    total = top.bit_count() + bottom.bit_count()
    for i in range(1, END):
        ok = permitted(top, i) & permitted(bottom, END-i)
        cap = max(k for k in range(N+1) if ok & size[k])
        maximum[i] = tuple(bits(ok & size[cap]))
        total += cap
    if total < TARGET:
        return 'sum'
    order = sorted(maximum, key=lambda i: len(maximum[i]))

    def choose(pos, skips, assigned):
        # Every skipped row is charged just one point and otherwise ignored.
        if len(order) - pos <= skips:
            return True
        r = order[pos]
        for row in maximum[r]:
            for j, other in assigned:
                both = row & other
                if both & (both >> abs(j-r)):
                    break
            else:
                if choose(pos+1, skips, assigned+[(r, row)]):
                    return True
        return skips > 0 and choose(pos+1, skips-1, assigned)

    if choose(0, total-TARGET, []):
        raise ValueError(('not excluded', top, bottom))
    return 'joint'


def boundaries():
    # Independent horizontal and vertical reflections give six corner types.
    a, b = 1, 1 << END
    types = [(a,0), (a,a), (a+b,0), (a,b), (a+b,a), (a+b,a+b)]
    for vacant in types:
        e = sum(c.bit_count() for c in vacant)
        hmax = (16 - 3*e)//4
        if e == 4:
            hmax = 0  # Otherwise two adjacent sides have at least five holes.
        for h in range(hmax+1):
            for gaps in combinations(product((0,1), range(1,END)), h):
                holes = list(vacant)
                for side, j in gaps:
                    holes[side] |= 1 << j
                yield e, MASK ^ holes[0], MASK ^ holes[1]


def main():
    data = Counter((e, enough_maximal_rows(t,b)) for e,t,b in boundaries())
    for e in range(1,5):
        print('corner holes', e, 'sum', data[e, 'sum'], 'joint', data[e, 'joint'])
    if sum(data.values()) != 3254:
        raise ValueError('unexpected number of boundary pairs')
    print('All 3254 representative pairs excluded, assuming a(13) <= 98.')
    print('Under that assumption a(14) <= 120. The 113-point question remains open.')


if __name__ == '__main__':
    main()

