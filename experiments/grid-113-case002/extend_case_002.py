"""Verify extension counts for Relay case 002. Python 3.10+, offline.

Dragon's question: https://anp2.com/e/a2fca639b2e1b65fc49f081faf33ddf52a93a9b8abac97c050965ab57af2e80d#focus
Problem: https://relaymath.com/challenge-grid-113.html?case=2#lab
Rows and columns start at one. Bit k in a set of layouts stands for the
whole 14-bit row pattern k. Omitted sites need not be occupied.
"""

from collections import Counter
from functools import lru_cache

N = 14
PINS = {2: '01010110011110', 5: '11001111101011', 7: '01111100110111'}
CORE = (1, 3, 4, 8, 9, 10)
ALL = (1 << (1 << N)) - 1
SIZES = [0]*(N+1)
COLUMNS = [0]*N
for m in range(1 << N):
    SIZES[m.bit_count()] |= 1 << m
    for i in range(N):
        if m & (1 << i):
            COLUMNS[i] |= 1 << m


def indices(bits):
    while bits:
        low = bits & -bits
        yield low.bit_length()-1
        bits -= low


@lru_cache(8192)
def compatible(pattern, distance):
    # Forbid the two endpoints of every pair at the specified distance.
    masks = ALL
    for c in indices(pattern & (pattern >> distance)):
        masks &= ~(COLUMNS[c] & COLUMNS[c+distance])
    return masks


def domain(i):
    possible = ALL
    for j, s in PINS.items():
        possible &= compatible(int(s[::-1], 2), abs(i-j))
    return possible


def maximum(options):
    return next(k for k in range(N, -1, -1) if options & SIZES[k])


def layouts(rows, goal):
    """Yield every layout with exactly goal points on the chosen rows."""
    def search(available, need):
        if not available:
            if need == 0:
                yield {}
            return
        caps = {r: maximum(options) for r, options in available.items()}
        gap = sum(caps.values())-need
        if gap < 0:
            return
        # Choose the row with the fewest options at its own maximum.
        i = min(available, key=lambda r: ((SIZES[caps[r]] & available[r]).bit_count(), -caps[r], r))
        # Even with every other row at its maximum we need caps[i]-gap.
        for k in range(min(need, caps[i]), max(-1, caps[i]-gap-1), -1):
            for m in indices(available[i] & SIZES[k]):
                others = {r: opts & compatible(m, abs(i-r))
                          for r, opts in available.items() if r != i}
                for rest in search(others, need-k):
                    yield {i: m} | rest
    yield from search({r: domain(r) for r in rows}, goal)


def extension(layout, extra):
    masks = domain(extra)
    for i, m in layout.items():
        masks &= compatible(m, abs(i-extra))
    return maximum(masks)


def check(layout, target):
    sites = {(i, c) for i, m in layout.items() for c in indices(m)}
    assert len(sites) == target
    sites.update((i, c) for i, s in PINS.items() for c, b in enumerate(s) if b == '1')
    assert len(sites) == 28+target
    for d in range(1, N):
        for r in range(1, N-d+1):
            for c in range(N-d):
                assert not {(r,c), (r+d,c), (r,c+d), (r+d,c+d)} <= sites


def main():
    if not __debug__:
        raise SystemExit("Run without -O so that verification is enabled.")
    # Erasing points cannot create a square. Excluding 45 excludes larger totals.
    assert next(layouts(CORE, 45), None) is None
    best = list(layouts(CORE, 44))
    assert len(best) == len({tuple(p[r] for r in CORE) for p in best}) == 428
    for p in best:
        check(p, 44)
    print('Six-row maximum 44. Layouts:', len(best))
    for j in (6, 11):
        cap = maximum(domain(j))
        assert cap == 8
        hist = Counter(extension(p, j) for p in best)
        # A 52-point solution needs 44+8. No such extension exists.
        assert hist == ({4:2, 5:320, 6:101, 7:5} if j == 6 else {5:14, 6:414})
        assert max(hist) < 8
        splits = Counter()
        for p in layouts(CORE+(j,), 51):
            check(p, 51)
            splits[p[j].bit_count()] += 1
        assert splits == ({7:10, 8:2} if j == 6 else {8:75})
        print('Add row', j, 'max additions at 44', dict(sorted(hist.items())),
              '51 via 44+7:', splits[7], 'via 43+8:', splits[8])


if __name__ == '__main__':
    main()
