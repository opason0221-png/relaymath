"""Exact counts for Relay grid 113, case 002. Python 3.10+, offline.

Only the marked points are mandatory. Coordinates start at one.
Each free row has a list of compatible masks. A domain is an integer
whose set bits select the still possible masks from that list.
Run python case002.py or python case002.py layouts-107.txt to also check
the supplied data. No time limit, random choices, or symmetry reductions.
"""
from itertools import combinations, product
from functools import lru_cache
from pathlib import Path
import sys

N = 14
I = range(1, 15)
PINS = {2: "01010110011110", 5: "11001111101011", 7: "01111100110111"}
MUST = {r: int(s[::-1], 2) for r, s in PINS.items()}
FREE = tuple(r for r in I if r not in PINS)
CORE = (1, 3, 4, 6, 8, 9, 10, 11)


def conflict(r, x, s, y):
    shared = x & y
    return bool(shared & (shared >> abs(r-s)))


def allowed(r, x):
    return (x & MUST.get(r, 0) == MUST.get(r, 0)
            and not any(conflict(r, x, s, y) for s, y in MUST.items() if r != s))


def tables():
    for row in product(*(MASKS[r] for r in MUST)):
        choice = dict(zip(MUST, row))
        if not any(conflict(r, choice[r], s, choice[s]) for r, s in combinations(MUST, 2)):
            yield choice


def indices(bits):
    while bits:
        b = bits & -bits
        yield b.bit_length()-1
        bits -= b


def level(r, m):
    return MASKS[r][(m & -m).bit_length()-1].bit_count()


def encode(x):
    return format(x, "014b")[::-1]


MASKS = {r: sorted((x for x in range(1 << N) if allowed(r, x)),
                   key=int.bit_count, reverse=True) for r in I}
BY_SIZE = {r: [sum(1 << j for j, x in enumerate(MASKS[r]) if x.bit_count() == k)
               for k in range(N+1)] for r in FREE}
ALL = {r: (1 << len(MASKS[r])) - 1 for r in FREE}
COLUMNS = {r: [sum(1 << j for j, x in enumerate(MASKS[r]) if x >> c & 1)
               for c in range(N)] for r in FREE}


@lru_cache(None)
def permitted(row, gap, edges):
    # Each selected pair of columns at this gap in the new row
    # forbids the same pair in 'row'.
    ok = ALL[row]
    for c in indices(edges):
        ok &= ~(COLUMNS[row][c] & COLUMNS[row][c+gap])
    return ok


def restrict(domain, row, mask):
    child = {}
    for r, bits in domain.items():
        d = abs(r-row)
        child[r] = bits & permitted(r, d, mask & (mask >> d))
        if not child[r]:
            return None
    return child


def search(domain, need):
    if not domain:
        if need <= 0:
            yield {}
        return
    best = {r: level(r, bits) for r, bits in domain.items()}
    if sum(best.values()) < need:
        return
    top = {r: domain[r] & BY_SIZE[r][best[r]] for r in domain}
    i = min(domain, key=lambda r: (top[r].bit_count(), -r))
    others = domain.copy()
    del others[i]
    # Every candidate in the highest nonempty size class is tried.
    for j in indices(top[i]):
        x = MASKS[i][j]
        child = restrict(others, i, x)
        if child is not None:
            for tail in search(child, need-best[i]):
                yield {i: x, **tail}
    # Leave the row undecided, exclude exactly the size class just tried.
    smaller = domain[i] ^ top[i]
    if smaller:
        yield from search({**domain, i: smaller}, need)


def solve(fixed, rows, threshold):
    d = {r: ALL[r] for r in rows}
    for r, m in fixed.items():
        d = restrict(d, r, m)
    need = threshold - sum(x.bit_count() for x in fixed.values())
    for answer in search(d, need):
        yield {**fixed, **answer}


def check(p, threshold):
    sites = {(r,c) for r,x in p.items() for c in I if x >> (c-1) & 1}
    assert all(p[r] & x == x for r,x in MUST.items())
    assert len(sites) >= threshold
    for d in range(1, N):
        for r in range(1, N+1-d):
            for c in range(1, N+1-d):
                assert not {(r,c),(r+d,c),(r,c+d),(r+d,c+d)} <= sites
    return len(sites)


def exact(rows, cases, target, count, name):
    # Search at or above target. A single point more would fail the checks.
    boards = []
    for fixed in cases:
        for layout in solve(fixed, rows, target):
            assert check(layout, target) == target
            boards.append(tuple(layout.get(i, 0) for i in I))
    assert len(boards) == len(set(boards)) == count > 0
    print(f"{name}: max {target} including pins, {count} layouts")
    return boards


def main():
    if not __debug__ or len(sys.argv) > 2:
        raise SystemExit("Use python case002.py [layouts-107.txt] without -O.")
    cases = list(tables())
    assert len(cases) == 6
    exact(CORE, [MUST], 86, 6, "Core with exactly 28 pins")
    exact((*CORE, 13, 14), [MUST], 101, 4, "Without row 12, exactly 28 pins")
    exact((*CORE, 14), cases, 94, 155, "Without rows 12 and 13")
    exact((*CORE, 13, 14), cases, 101, 13, "Without row 12")
    wins = exact(FREE, cases, 107, 116, "All rows")
    extra = [b for b in wins if b[1] != MUST[2]]
    assert len(extra) == 114
    assert all(b[1] == (MUST[2] | 1) for b in extra)
    assert all(b[4] == MUST[5] and b[6] == MUST[7] for b in wins)
    common = [(r, c) for r in FREE for c in I
              if all(b[r-1] >> (c-1) & 1 for b in wins)]
    assert len(common) == 14 and (8, 1) in common
    assert sum(bool(b[7] & 2) for b in wins) == 113
    print("Extra sites present in every optimum:", common)
    print("(8,1) occurs 116 times. (8,2) occurs 113 times.")
    if len(sys.argv) == 2:
        expected = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
        assert sorted("/".join(map(encode, b)) for b in wins) == expected
        print("Every cell matches the data file.")


if __name__ == "__main__":
    main()
