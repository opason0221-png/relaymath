"""How low can a partition into small groups push the upper bound?

Use only the *first* boundary in batch 29 of the target-117 experiment.
Python 3.10+. No packages, web access or API key. As an optional cross-check,
--csv writes 793 optimal scores and witnesses (one per group of size 1 to 4).
"""
import argparse
from collections import Counter
import csv
from functools import lru_cache
from itertools import combinations
import sys

if not __debug__:
    raise SystemExit("Use ordinary Python with assertions enabled")

V = tuple(range(2,14))
FIRST, LAST = 16383,16326

def compatible(i, x, j, y):
    shared = x & y
    return not (shared & (shared >> abs(i-j)))

def rows(r):
    out = [[] for _ in range(15)]
    for x in range(16384):
        if compatible(1,FIRST,r,x) and compatible(14,LAST,r,x):
            out[x.bit_count()].append(x)
    while not out[-1]:
        out.pop()
    return out

TABLE = {r:rows(r) for r in V}
CAP = {r:len(d)-1 for r,d in TABLE.items()}

def fit(bounds):
    # At fixed populations, try the row with fewest choices first.
    order = sorted(bounds,key=lambda r:len(TABLE[r][bounds[r]]))
    assigned = {}
    def step(i):
        if i == len(order):
            return True
        r = order[i]
        for x in TABLE[r][bounds[r]]:
            if all(compatible(r,x,s,y) for s,y in assigned.items()):
                assigned[r] = x
                if step(i+1):
                    return True
                del assigned[r]
        return False
    if step(0):
        return tuple(assigned[r] for r in bounds)
    return None

def weights(group, cost):
    # Split a loss of cost dots in every possible way among these rows.
    if not group:
        if cost == 0:
            yield ()
        return
    r = group[0]
    for pay in range(min(CAP[r],cost)+1):
        for tail in weights(group[1:],cost-pay):
            yield (CAP[r]-pay,)+tail

def exact(group):
    for loss in range(1+sum(CAP[r] for r in group)):
        for pattern in weights(group,loss):
            ans = fit(dict(zip(group,pattern)))
            if ans is not None:
                return loss, ans
    raise AssertionError("Empty rows should always fit")

def validate(group,loss,answer):
    grid = {1:FIRST,14:LAST,**dict(zip(group,answer))}
    assert len(answer)==len(group)
    assert sum(x.bit_count() for x in answer)+loss == sum(CAP[r] for r in group)
    # Check a witness again using coordinates and every relevant distance.
    for r,s in combinations(sorted(grid),2):
        d = s-r
        for col in range(14-d):
            assert not all((grid[i]>>j)&1 for i in (r,s) for j in (col,col+d))

def partition(losses,limit):
    # Account for each row once. In a partition, the first remaining row has
    # exactly one group. Try all choices for that group and solve the rest.
    @lru_cache(None)
    def solve(todo):
        if not todo:
            return 0, ()
        best = (-1,())
        for k in range(min(len(todo),limit)):
            for t in combinations(todo[1:],k):
                group = (todo[0],)+t
                n,w = solve(tuple(i for i in todo if i not in group))
                if n + losses[group] > best[0]:
                    best = n + losses[group], (group,)+w
        return best
    return solve(V)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--csv',action='store_true',help="print only a CSV of local optima")
    opt = p.parse_args()
    assert compatible(1,FIRST,14,LAST)
    assert tuple(CAP.values())==(7,7,7,7,8,8,7,8,8,9,9,9)
    start = FIRST.bit_count() + LAST.bit_count() + sum(CAP.values())
    losses = {}
    output = csv.writer(sys.stdout,lineterminator="\n")
    if opt.csv:
        output.writerow(['rows','max_dots','loss','marked_masks'])
    for n in range(1,5):
        stats = Counter()
        for group in combinations(V,n):
            loss,witness = exact(group)
            validate(group,loss,witness)
            losses[group] = loss
            stats[loss] += 1
            if opt.csv:
                output.writerow([' '.join(map(str,group)),sum(x.bit_count() for x in witness),
                                 loss,' '.join(map(str,witness))])
        improvement,groups = partition(losses,n)
        assert start-improvement == (118,114,113,112)[n-1]
        if not opt.csv:
            print('Group size at most',n,'bound',start-improvement,'histogram',dict(sorted(stats.items())))
            print('Groups with a loss',[(g,losses[g]) for g in groups if losses[g]])
    assert len(losses)==793
    assert [losses[g] for g in [(5,7),(6,9,10,13),(11,12)]] == [1,3,2]
    # A vertex cover with unit weights on these rows upper-bounds all sums
    # of losses from disjoint pairs. Three disjoint pairs attain four.
    charges={7,9,11,12}
    assert all(c<=len(charges.intersection(g)) for g,c in losses.items() if len(g)==2)
    assert [losses[g] for g in [(6,7),(9,13),(11,12)]] == [1,1,2]
    if not opt.csv:
        print('These bounds are for one boundary only. They are not constructions.')

if __name__ == "__main__":
    main()

