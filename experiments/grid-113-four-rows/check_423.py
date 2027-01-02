"""An offline, standard-library check of the 423 sum-119 cases. Python 3.10+.
Run from this folder with python check_423.py. No website or model is used.
Bit 0 is column 1. Row numbers in certificates start at 1.

This is a subproblem of the conditional 117-point bound. It does not verify
a(13) <= 98 or exclude *other* boundary sums. Relay Math + Codex.
"""
from collections import Counter
from functools import lru_cache
from itertools import combinations
import csv
import sys

ALL = (1 << 14) - 1
ENDS = 1 | (1 << 13)


def boundary_pairs():
    """A direct check of the four adjacent side inequalities.

    x, y represent holes. In the chosen orientation K <= V. Adding the
    two opposite unions gives K+V <= 14+2, hence K <= 8. Each individual
    side has <= 7 holes. A full outer square is forbidden.
    """
    by_count = [[x for x in range(1 << 14) if x.bit_count() == k] for k in range(8)]
    reverse = [int(f'{x:014b}'[::-1], 2) for x in range(1 << 14)]
    # Distinct interior edge patterns with the same counts never enter
    # the four tests below. Cache by counts and corner holes only.
    @lru_cache(None)
    def can_orient(t, b, top, bottom):
        # For at least one pair of feasible whole-side hole counts L,R
        # we can have L+R >= K. The corners are already fixed.
        for L in range((top & 1) + (bottom & 1), 8):
            if t + L - (top & 1) > 7 or b + L - (bottom & 1) > 7:
                continue
            for R in range((top >> 13) + (bottom >> 13), 8):
                if t + R - (top >> 13) > 7 or b + R - (bottom >> 13) > 7:
                    continue
                if L + R >= t + b:
                    return True
        return False

    for t in range(8):
        for b in range(min(7, 8-t) + 1):
            for x in by_count[t]:
                for y in by_count[b]:
                    if not (x | y) & ENDS:
                        continue
                    # Reflections of the two horizontal edges.
                    if x > y or (x, y) > tuple(sorted((reverse[x], reverse[y]))):
                        continue
                    if can_orient(t, b, x & ENDS, y & ENDS):
                        yield ALL ^ x, ALL ^ y


@lru_cache(None)
def optimum(d, from_top, from_bottom):
    """Optimize a single row as paths on a broken 13-cycle.

    The only forbidden column gaps are d and 13-d. Work modulo 13 on
    columns 0..12. Since 13 is prime, adding d visits all residues once.
    Columns 0 and 13 are copies of residue zero. Condition on both.
    The remaining vertices, in the order d, 2d, ..., 12d modulo 13, form
    a path with some edges deleted. Count the best choice of vertices.
    """
    def edge(i, j):
        a, b = min(i, j), max(i, j)
        if b-a == d:
            return (from_top >> a) & 1
        if b-a == 13-d:
            return (from_bottom >> a) & 1
        return 0

    def best(values):
        score, common = -1, ALL
        for n, required in values:
            if n > score:
                score, common = n, required
            elif n == score:
                common &= required
        return score, common

    order = [(j*d) % 13 for j in range(1, 13)]
    totals = []
    for ends in (0, 1, 1 << 13, ENDS):
        state = {0: (ends.bit_count(), ends)}
        previous = 0
        for col in order:
            # Leave this column blank, or use it when all constraints permit.
            nxt = {0:best(state.values())}
            if not ((ends & 1 and edge(0, col)) or (ends >> 13 and edge(13, col))):
                count, forced = state[0] if edge(previous, col) else nxt[0]
                nxt[1] = (count+1, forced | 1 << col)
            previous, state = col, nxt
        totals.append(best(state.values()))
    return best(totals)


def summarize(a, b):
    return [optimum(d, a & (a >> d), b & (b >> (13-d))) for d in range(1, 13)]


def squares(stats):
    for i, j in combinations(range(2, 14), 2):
        common = stats[i-2][1] & stats[j-2][1]
        first = common & (common >> (j-i))
        if first:
            col = (first & -first).bit_length()
            yield i, j, col, col+j-i


def compatible(x, y, distance):
    common = x & y
    return not common & (common >> distance)


def small_test(a, b, ids, stats, loss):
    """Can these rows lose fewer than loss dots in all?

    Only maxima and values one below them can matter. Other interior
    rows stay empty. No restrictions on the sides are used.
    """
    opts = {}
    for r in ids:
        cap = stats[r-2][0]
        for gap in range(loss):
            opts[r,gap] = [m for m in range(1 << 14) if
                m.bit_count() == cap-gap and compatible(m,a,r-1) and compatible(m,b,14-r)]
        if not opts[r,0]:
            raise ValueError("empty maximizing set")

    def feasible(todo, budget, placed):
        if not todo:
            return True
        r, *rest = todo
        for delta in range(budget+1):
            for m in opts[r,delta]:
                if all(compatible(m,y,abs(i-r)) for i,y in placed):
                    if feasible(rest, budget-delta, placed+[(r,m)]):
                        return True
        return False
    order = sorted(ids, key=lambda i:len(opts[i,0]))
    if feasible(order, loss-1, []):
        raise ValueError((a,b,ids,'invalid certificate'))


# Six pairs of independent one-point losses, then three joint losses.
EXCEPTIONS = {
    (16379,7662): ((2,10),(3,11)),
    (16351,8172): ((2,3),(7,10)),
    (16351,7932): ((2,3),(8,9)),
    (16347,8188): ((3,11),(7,10)),
    (15870,14331): ((2,5),(3,4)),
    (15358,14331): ((2,5),(6,7)),
    (15855,8188): ((3,4,6),),
    (14331,8158): ((3,11,12),),
    (16351,7612): ((2,3,5,7),),
}


def verify(a, b, stats):
    conflicts = list(squares(stats))
    for e,f in combinations(conflicts,2):
        if set(e[:2]).isdisjoint(f[:2]):
            return 'two squares', (e,f)
    # Pairwise intersecting edges with no common vertex form a triangle.
    if conflicts and not set.intersection(*(set(e[:2]) for e in conflicts)):
        if len(set.union(*(set(e[:2]) for e in conflicts))) != 3:
            raise ValueError('not a triangle')
        return 'triangle', tuple(conflicts)
    groups = EXCEPTIONS[a,b]
    if len(set().union(*groups)) != sum(map(len,groups)):
        raise ValueError('overlapping tests')
    for group in groups:
        small_test(a,b,group,stats,2 if len(groups)==1 else 1)
    return ('two pairs' if len(groups)==2 else 'three rows' if len(groups[0])==3 else 'four rows'), groups


def run(output=None):
    total = 0
    counts = Counter()
    details = []
    for a,b in boundary_pairs():
        total += 1
        stats = summarize(a,b)
        score = a.bit_count()+b.bit_count()+sum(c for c,_ in stats)
        if score != 119:
            continue
        tag, pieces = verify(a,b,stats)
        counts[tag] += 1
        desc = ' / '.join(' '.join(map(str,x)) for x in pieces)
        details.append([a,b,tag,desc,' '.join(str(c) for c,_ in stats),
                        ' '.join(str(f) for _,f in stats)])
    expected = {'two squares':411, 'triangle':3, 'two pairs':6,'three rows':2,'four rows':1}
    if total != 161864 or counts != expected or len(set((r[0],r[1])for r in details))!=423:
        raise SystemExit('Counts differ. Do not infer a bound.')
    print('Boundary pairs:', total, 'sum 119:', sum(counts.values()))
    for name in expected:
        print(name, counts[name])
    if output:
        with open(output,'x',newline='',encoding='utf8') as dest:
            w = csv.writer(dest,lineterminator='\n')
            w.writerow(['top','bottom','certificate','groups','maxima_2_to_13','forced_masks_2_to_13'])
            w.writerows(sorted(details,reverse=True))


if __name__=='__main__':
    if sys.argv[1:] not in ([], ['--csv']):
        raise SystemExit('usage: python check_423.py [--csv]')
    run('cases_423.csv' if sys.argv[1:] else None)

