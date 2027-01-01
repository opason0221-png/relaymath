"""A one-dot move on a 14 by 14 grid. Offline, standard library, Python 3.10+."""
# Case 002 data adapted from Peter Karpov, OEIS A227133, CC BY-SA 4.0.
# https://oeis.org/A227133   https://creativecommons.org/licenses/by-sa/4.0/
from itertools import combinations

FIXED = {2: 7786, 5: 13811, 7: 15166, 9: 10149}
OPEN = (1, 3, 4)
WITNESSES = {10571: (13466, 2711, 1885), 3403: (10462, 4813, 853)}


def allowed(x, y, distance):
    common = x & y
    return not (common & (common >> distance))


def valid(rows):
    return all(allowed(rows[i], rows[j], j - i)
               for i, j in combinations(sorted(rows), 2))


def candidates(fixed, r):
    return [x for x in range(1 << 14)
            if all(allowed(x, y, abs(r - s)) for s, y in fixed.items())]


def compatible_pairs(rows, r, s, sizes=None):
    for a in rows[r]:
        for b in rows[s]:
            if sizes and (a.bit_count(), b.bit_count()) != sizes:
                continue
            if allowed(a, b, s - r):
                yield a, b


def verify(r8):
    fixed = FIXED | {8: r8}
    assert valid(fixed)
    rows = {r: candidates(fixed, r) for r in OPEN}
    single = [max(map(int.bit_count, rows[r])) for r in OPEN]
    pair = [max(a.bit_count() + b.bit_count()
                for a, b in compatible_pairs(rows, r, s))
            for r, s in combinations(OPEN, 2)]

    witness = WITNESSES[r8]
    assert valid(fixed | dict(zip(OPEN, witness)))
    lower = sum(v.bit_count() for v in witness)
    upper = sum(pair) // 2  # Each selected row is counted twice.
    assert lower <= upper
    print("row 8", r8, "single caps", single, "pair caps", pair)
    if r8 == 10571:
        assert single == [7, 8, 8] and pair == [14, 15, 15]
        assert lower == upper == 22
        return lower

    assert r8 == 3403 and single == [8, 8, 7] and pair == [15, 15, 14]
    assert lower == 21 and upper == 22
    # Reaching 22 would force equality in all three pair bounds.
    assert tuple(upper - k for k in reversed(pair)) == (8, 7, 7)
    first_third = list(compatible_pairs(rows, 1, 3, (8, 7)))
    assert first_third == [(10462, 4813), (12510, 4813)]
    for a, b in first_third:
        possible = [c for c in rows[4] if c.bit_count() == 7 and allowed(a, c, 3)]
        assert possible == [1821, 9757, 11293]
        # Columns 3 and 4 in both adjacent rows complete a unit square.
        assert all((b & c & 12) == 12 for c in possible)
    return lower


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so that the checks are enabled.")
    assert (10571 ^ (1 << 13) ^ (1 << 10)) == 3403
    for number in WITNESSES:
        print("exact three-row maximum", verify(number))
