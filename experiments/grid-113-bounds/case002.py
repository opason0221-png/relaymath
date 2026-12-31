"""Audit the public ANP2 exchange about Relay case 002, offline.

Python 3.10+   python case002.py
Uses the standard library only. It never claims work or posts to Relay.
Coordinates below are 1-based. A 1 in the required rows is compulsory. A 0
is optional. Only points on the named study rows count toward each maximum.
Omitted sites can be left empty, so they need not be part of the search.

Question: https://relaymath.com/challenge-grid-113.html?case=2#lab
ANP2Concierge, two rows: https://anp2.com/e/ec7bcbe224a06f8eb919662f7a6c74443deb229977e9bd8f1f64144d1ed1e120#focus
kotonoha, four rows: https://anp2.com/e/7162a5d92de5309916df5fb923032be638dd638be913171ef3b92a6675c8a0d9#focus
The count of 94 choices and the seven five-row tests are Relay follow-ups,
not claims attributed to either respondent. None decide the full problem.
"""

from itertools import combinations

N = 14
PIN = {2: '01010110011110', 5: '11001111101011', 7: '01111100110111'}
CORE = (1, 4, 8, 9)
FIFTH = (3, 6, 10, 11, 12, 13, 14)
PUBLIC_31 = {1: (2, 3, 5, 7, 8, 10, 12, 14), 4: (1, 3, 4, 5, 7, 11, 12, 14),
             8: (1, 2, 4, 8, 9, 12, 14), 9: (1, 3, 4, 7, 8, 10, 13, 14)}
PUBLIC_15 = {8: (1, 2, 4, 7, 9, 11, 12), 9: (1, 3, 4, 7, 8, 9, 10, 14)}


def mask(cols):
    return sum(1 << (c - 1) for c in cols)


def columns(m):
    return [c for c in range(1, N + 1) if m & (1 << (c - 1))]


fixed = {i: int(s[::-1], 2) for i, s in PIN.items()}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def direct_check(board, total):
    """Check all 819 square locations without bitwise square tests."""
    require(not fixed.keys() & board.keys(), 'overlap with a required row')
    all_points = {(i, j) for i, m in (fixed | board).items() for j in columns(m)}
    require(len(all_points) == total + 28, 'wrong number of points')
    checked = 0
    for i, j in combinations(range(1, N + 1), 2):
        d = j - i
        for c in range(1, N - d + 1):
            checked += 1
            require(not {(i, c), (i, c+d), (j, c), (j, c+d)} <= all_points,
                    ('closed square', i, c, d))
    require(checked == 819, 'missed a square')


def clash(x, y, d):
    common = x & y
    return common & (common >> d)


def allowed(i):
    by_size = [[] for _ in range(N + 1)]
    for m in range(1 << N):
        if not any(clash(m, b, abs(i-j)) for j, b in fixed.items()):
            by_size[m.bit_count()].append(m)
    while not by_size[-1]:
        by_size.pop()
    return by_size


def find_pairs(domains, i, j, total):
    for a, group in enumerate(domains[i]):
        b = total - a
        if 0 <= b < len(domains[j]):
            for x in group:
                for y in domains[j][b]:
                    if not clash(x, y, abs(i - j)):
                        yield {i: x, j: y}


def compatible(a, b):
    return not any(clash(x, y, abs(i-j))
                   for i, x in a.items() for j, y in b.items())


def compute():
    domains = {r: allowed(r) for r in CORE + FIFTH}
    caps = {r: len(g) - 1 for r, g in domains.items()}
    maxima = [(caps[r], len(domains[r][-1])) for r in CORE]
    require(maxima == [(8, 14), (9, 1), (8, 1), (8, 8)], 'row maxima')
    left, right = {}, {}
    for a, b, table in [(1, 4, left), (8, 9, right)]:
        top = caps[a] + caps[b]
        require(not list(find_pairs(domains, a, b, top)), 'pair counterexample')
        for count in (top - 1, top - 2):
            table[count] = list(find_pairs(domains, a, b, count))
            require(table[count], 'missing pair witness')
    direct_check({i: mask(cols) for i, cols in PUBLIC_15.items()}, 15)
    best = {i: mask(cols) for i, cols in PUBLIC_31.items()}
    direct_check(best, 31)
    # 16 + 15 = 31. A 30-point layout is either 15 + 15 or 16 + 14.
    layouts = {31: [], 30: []}
    for l, r in ((16, 15), (15, 15), (16, 14)):
        layouts[l+r].extend(x | y for x in left[l] for y in right[r]
                            if compatible(x, y))
    require(best in layouts[31], 'missing public example')
    for total, seq in layouts.items():
        require(len(seq) == len({tuple(b[r] for r in CORE) for b in seq}),
                'duplicate layout')
    require((len(layouts[31]), len(layouts[30])) == (94, 4665), 'layout totals')
    # Try totals in descending order. For a loss of two we just need one
    # example keeping all 31. All totals above it have been ruled out using
    # all 31- and 30-point layouts, without assuming the four rows stay put.
    extra = {}
    for j in FIFTH:
        top = 31 + caps[j]
        for base, count in ((31, caps[j]), (31, caps[j]-1),
                            (30, caps[j]), (31, caps[j]-2)):
            witness = next((board | {j: m} for board in layouts[base]
                            for m in domains[j][count]
                            if compatible(board, {j: m})), None)
            if witness is not None:
                score = base + count
                direct_check(witness, score)
                extra[j] = dict(cap=caps[j], total=score, loss=top-score,
                                rows={i: columns(m) for i, m in witness.items()})
                break
        require(j in extra, 'need a wider search')
    require([v['total'] for v in extra.values()] == [37, 38, 38, 38, 39, 40, 40],
            'unexpected five-row cap')
    return dict(left=len(left[16]), right=len(right[15]), layouts31=len(layouts[31]),
                layouts30=len(layouts[30]), core=PUBLIC_31, extra=extra)


if __name__ == '__main__':
    result = compute()
    print('Row pairs at maxima: (1,4) 16 points in', result['left'],
          'ways, (8,9) 15 points in', result['right'], 'ways')
    print('Joint maximum 31. Layouts at 31 and 30:', result['layouts31'], result['layouts30'])
    print('Fifth row | 31 + individual cap | Exact joint cap | Loss')
    for r, t in result['extra'].items():
        print(f"{r:9} | {31 + t['cap']:19} | {t['total']:15} | {t['loss']:4}")
    print('Witnesses, 1-based columns. Include the required sites in rows 2, 5, 7.')
    for r, t in result['extra'].items():
        print(r, dict(sorted(t['rows'].items())))

