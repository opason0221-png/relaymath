"""Which first rows should a solver keep? Python 3.10+, standard library.

Fixed rows 2, 5, 7 adapted from Peter Karpov, OEIS A227133
https://oeis.org/A227133 (CC BY-SA 4.0). Experiment by Relay Math with Codex.
https://creativecommons.org/licenses/by-sa/4.0/
"""
from functools import lru_cache
from itertools import combinations

BASE = {2: 7786, 5: 13811, 7: 15166, 8: 3403, 9: 10149}
FREE = (3, 4, 6, 10, 11, 12, 13, 14)
MASKS = sorted(range(1 << 14), key=int.bit_count)


def fits(a, b, gap):
    both = a & b
    return (both & (both >> gap)) == 0


def legal(r):
    for i, m in enumerate(MASKS):
        if all(fits(m, b, abs(r - j)) for j, b in BASE.items()):
            yield i


# Bit i represents the whole row MASKS[i]. Heavier rows have larger indices.
def pack(indices):
    return sum(1 << i for i in indices)


WEIGHT = [pack(i for i, m in enumerate(MASKS) if m.bit_count() == n)
          for n in range(15)]
COLUMN = [pack(i for i, m in enumerate(MASKS) if (m >> c) & 1)
          for c in range(14)]


@lru_cache(maxsize=10000)
def allowed(m, gap):
    bad = 0
    for c in range(14 - gap):
        if (m >> c) & (m >> (c + gap)) & 1:
            bad |= COLUMN[c] & COLUMN[c + gap]
    return ~bad


def cap(options):
    return MASKS[options.bit_length() - 1].bit_count()


def find(rows, target):
    """Return one layout reaching target, or None after exhausting the cases."""
    if not rows:
        return {} if target <= 0 else None
    upper = {r: cap(options) for r, options in rows.items()}
    total = sum(upper.values())
    if total < target:
        return None
    # Try the row with the fewest maximum-weight options first.
    r = min(rows, key=lambda j: (rows[j] & WEIGHT[upper[j]]).bit_count())
    candidates = rows[r] & WEIGHT[upper[r]]
    while candidates:
        i = candidates.bit_length() - 1
        candidates ^= 1 << i
        m = MASKS[i]
        tail = {j: options & allowed(m, abs(j - r))
                for j, options in rows.items() if j != r}
        result = find(tail, target - upper[r])
        if result is not None:
            return {r: m, **result}
    # This last branch covers every lighter option for row r.
    if total > target and upper[r]:
        return find({**rows, r: rows[r] & ~WEIGHT[upper[r]]}, target)
    return None


def check(layout):
    assert all(fits(a, b, abs(i - j))
               for (i, a), (j, b) in combinations(layout.items(), 2))


def solve(first, rows, subset):
    best, winners = -1, set()
    for m in first:
        options = {r: rows[r] & allowed(m, r - 1) for r in subset}
        upper = sum(map(cap, options.values()))
        for target in range(upper, max(0, best) - 1, -1):
            result = find(options, target)
            if result is None:
                continue
            check({**BASE, 1: m, **result})
            assert set(result) == set(subset)
            assert sum(v.bit_count() for v in result.values()) == target
            if target > best:
                best, winners = target, set()
            winners.add(m)
            break
    assert winners
    return best, winners


def covers(first, outcomes):
    for size in range(1, len(first) + 1):
        good = [p for p in combinations(first, size)
                if all(win.intersection(p) for _, win in outcomes.values())]
        if good:
            return good


def two_squares(first):
    """Why rows 3, 10, 11, 12, 13, 14 single out one first row."""
    def top(r, fixed):
        good = [MASKS[i] for i in legal(r)
                if all(fits(MASKS[i], m, abs(r - j)) for j, m in fixed.items())]
        return [m for m in good if m.bit_count() == good[-1].bit_count()]

    def pair(options, c):
        return all((v >> (c - 1)) & (v >> (c + 1)) & 1 for v in options)

    # Can rows 10, 12 and 14 all be full, even if we omit row 1?
    a, b, c = (top(r, {}) for r in (10, 12, 14))
    assert [x[0].bit_count() for x in (a, b, c)] == [8, 7, 8]
    assert len(a) == 6
    kept = []
    for m in a:
        left = [v for v in b if fits(m, v, 2)]
        right = [v for v in c if fits(m, v, 4)]
        if left and right:
            kept.append(m)
            assert pair(left + right, 8)  # square on columns 8 and 10
    assert kept == [13405, 15445]

    # To reach 43 we now need row 3 to have seven points.
    assert [max(top(r, {1: x})[0].bit_count() for x in first)
            for r in (3, 11, 13)] == [7, 6, 8]
    assert [x for x in first if top(3, {1: x})[0].bit_count() == 7] == [10462, 12510]
    assert top(3, {1: 12510}) == [4813]
    # With 12510 the individual caps already sum to just 43.
    rows = (3, 10, 11, 12, 13, 14)
    candidates = {r: top(r, {1: 12510}) for r in rows}
    assert [candidates[r][0].bit_count() for r in rows] == [7, 7, 6, 7, 8, 8]
    a, b, c = ([m for m in candidates[r] if fits(4813, m, r - 3)]
               for r in (10, 11, 13))
    b = [m for m in b if any(fits(x, m, 1) for x in a)]
    assert [len(x) for x in (a, b, c)] == [3, 4, 6]
    assert pair(b + c, 3)  # square on columns 3 and 5
    witness = dict(zip(rows, [4813, 13389, 11364, 6612, 3735, 15050]))
    check({**BASE, 1: 10462, **witness})
    assert sum(m.bit_count() for m in witness.values()) == 43
    print("Two forced squares checked. A layout for 43 with 10462:", witness)


def main():
    if not __debug__:
        raise SystemExit("Please enable assertions (omit -O).")
    check(BASE)
    first = [MASKS[i] for i in legal(1) if MASKS[i].bit_count() == 8]
    assert len(first) == 8
    smallest = min(first, key=lambda x: f"{x:014b}"[::-1])
    assert smallest == 13014
    rows = {r: pack(legal(r)) for r in FREE}
    print("First rows:", first)
    for r in (3, 6):
        assert solve([smallest], rows, (r,))[0] == 6
        assert solve([12510], rows, (r,))[0] == 7
    results = {}
    print("Max rows | Subsets so far | Min kept | Ways to choose")
    for k in range(1, 9):
        for subset in combinations(FREE, k):
            results[subset] = solve(first, rows, subset)
        options = covers(first, results)
        print(k, len(results), len(options[0]), len(options))
        assert len(options[0]) == (2 if k <= 5 else 3)
        assert len(options) == (6, 2, 2, 2, 2, 1, 1, 1)[k - 1]
    assert options == [(10462, 12510, 12999)]
    two_squares(first)
    misses = [s for s, (_, w) in results.items() if not w.intersection({12510, 12999})]
    assert misses == [(3, 10, 11, 12, 13, 14)]
    print("Only minimum cover:", options[0])
    print("Subsets missed by (12510, 12999):", misses)
    for s in [(4, 6), (3, 4, 6, 10, 11, 13), misses[0]]:
        score, win = results[s]
        assert len(win) == 1
        print("Rows", s, "best", score, "only with", min(win))
    return results


if __name__ == "__main__":
    main()

