"""Relay Math + Codex. Conditional upper bound experiment, Python 3.10+.

Assume each contiguous 13 by 13 corner subgrid has at most 98 points (OEIS A227133).
The interior routine only enforces axis-aligned squares and necessary side
conditions. It never tests the assumption itself. No network or packages.
Run python edge_check.py 118 for a full run, or add --part 1/512 for a share.
"""
import argparse
from collections import Counter
from functools import lru_cache
from itertools import combinations

N, LAST, FULL = 14, 13, (1 << 14) - 1
# A bitset of candidate masks is ordered by population, smallest first.
rows = sorted(range(1 << N), key=int.bit_count)
universe = (1 << len(rows)) - 1
contains = [0] * N
weight = [0] * (N + 1)
for index, mask in enumerate(rows):
    flag = 1 << index
    weight[mask.bit_count()] |= flag
    for c in range(N):
        if mask >> c & 1:
            contains[c] |= flag


@lru_cache(8192)
def allowed(mask, d):
    """Rows that can be d apart from this mask."""
    yes = universe
    for i in range(N - d):
        if (mask >> i & 1) and (mask >> (i + d) & 1):
            yes &= ~(contains[i] & contains[i + d])
    return yes


def borders(target):
    # Pick the orientation with fewer holes on the top and bottom combined.
    # K is their total number of holes, E the number of empty corners.
    # 4*K - E <= 4*H. K = H+1 is possible only with all four corners empty.
    H = 125 - target
    corners = (0, 13, 14, 27)
    inside = [p for p in range(28) if p not in corners]
    flip = [int(f'{n:014b}'[::-1], 2) for n in range(1 << 14)]
    for e in range(1, 5):
        for empty in combinations(corners, e):
            for h in range(H + e // 4 - e + 1):
                for gaps in combinations(inside, h):
                    holes = sum(1 << j for j in empty + gaps)
                    x, y = holes & FULL, holes >> N
                    # One representative up to horizontal and vertical flips.
                    if (x, y) != min((x, y), (y, x), (flip[x], flip[y]), (flip[y], flip[x])):
                        continue
                    # The two upper limits count interior holes on the left and right.
                    left, right = (H - max(x.bit_count() + (y >> j & 1),
                                           y.bit_count() + (x >> j & 1))
                                   for j in (0, LAST))
                    if min(left, right) >= 0 and h <= left + right:
                        yield FULL ^ x, FULL ^ y, left, right, h


def feasible(domains, need, left, right):
    if min(left, right) < 0:
        return False
    if not domains:
        return need <= 0
    if not left:
        domains = {i: a & contains[0] for i, a in domains.items()}
    if not right:
        domains = {i: a & contains[LAST] for i, a in domains.items()}
    if not all(domains.values()):
        return False
    caps = {i: rows[a.bit_length() - 1].bit_count() for i, a in domains.items()}
    total = sum(caps.values())
    if total < need:
        return False
    # Try a row with few options at its current maximum.
    i = min(domains, key=lambda j: (domains[j] & weight[caps[j]]).bit_count())
    level = weight[caps[i]]
    best = domains[i] & level
    rest = {j: a for j, a in domains.items() if j != i}
    while best:
        k = best.bit_length() - 1
        best ^= 1 << k
        v = rows[k]
        sub = {j: a & allowed(v, abs(i-j)) for j, a in rest.items()}
        if feasible(sub, need - caps[i], left - 1 + (v & 1), right - 1 + (v >> LAST)):
            return True
    # One more branch covers all choices below the current maximum.
    below = domains[i] & ~level
    if total > need and below:
        rest[i] = below
        return feasible(rest, need, left, right)
    return False


def possible(top, bottom, left, right, target):
    domains = {i: allowed(top, i) & allowed(bottom, LAST-i) for i in range(1, LAST)}
    return feasible(domains, target - top.bit_count() - bottom.bit_count(), left, right)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('target', type=int, choices=(118, 119, 120, 121))
    parser.add_argument('--part', default='1/1', help='1-based share, such as 3/64')
    args = parser.parse_args()
    try:
        part, count = map(int, args.part.split('/'))
        if not 1 <= part <= count <= 4096:
            raise ValueError
    except ValueError:
        parser.error('Use --part I/N with 1 <= I <= N <= 4096.')
    stats = Counter()
    # Same ordering as corners.mjs for a numbered share.
    stream = borders(args.target)
    if count > 1:
        stream = sorted(stream, key=lambda v: (-v[0], -v[1]))
    first = last = None
    seen = 0
    for number, (a, b, l, r, h) in enumerate(stream):
        seen += 1
        if number % count != part - 1:
            continue
        if first is None:
            first = (a, b)
        last = (a, b)
        stats[h] += 1
        if possible(a, b, l, r, args.target):
            raise SystemExit(f'Surviving relaxed boundary {a}, {b}. No bound certified.')
        if stats.total() % 10000 == 0:
            print('Excluded', stats.total(), flush=True)
    if not stats:
        parser.error("This share contains no boundaries. Choose fewer shares.")
    if args.target == 118 and seen != 161864:
        raise SystemExit("Unexpected number of boundaries. No bound certified.")
    if count > 1:
        print('First and last pairs of marked rows', first, last)
    print('Target', args.target, 'share', args.part, 'excluded', stats.total())
    print('By number of noncorner holes', dict(sorted(stats.items())))
    if count == 1:
        print('Assuming a(13) <= 98, a(14) <=', args.target - 1)
    else:
        print('Partial check only. All shares must pass to exclude the target.')


if __name__ == '__main__':
    main()
