"""Check the annotated first pair of batch 29 by direct column coordinates.
Python 3.10+, no imports outside the standard library.
"""
from itertools import combinations
from collections import Counter

fixed = {1: set(range(1, 15)), 14: {2, 3, *range(7, 15)}}
edges = [
  "1-2 3-4 5-6 7-8 9-10 11-12 13-14",
  "1-3 2-13 4-6 5-7 8-10 9-11 12-14",
  "1-4 2-12 3-13 5-8 6-9 7-10 11-14",
  "1-5 2-6 3-12 4-8 7-11 9-13 10-14",
  "1-6 3-11 5-10 7-12 8-13 9-14",
  "3-9 4-10 5-11 6-12 7-13 8-14",
  "1-8 2-9 3-10 4-11 5-12 6-13 7-14",
  "1-9 2-7 3-8 4-12 5-13 6-14",
  "1-10 2-11 3-7 5-14 8-12 9-13",
  "3-13 4-14 7-10 8-11 9-12",
  "1-12 3-14 7-9 8-10 11-13",
  "2-3 7-8 9-10 11-12 13-14"
]
pairs = {r: [tuple(map(int, x.split('-'))) for x in line.split()]
         for r, line in enumerate(edges, 2)}
def lit(n):
    return {j for j in range(1, 15) if n & (1 << (j - 1))}

def compatible(r, a, s, b):
    return all(c + abs(r-s) not in a & b for c in a & b)

assert fixed[1] == lit(16383) and fixed[14] == lit(16326)
assert compatible(1, fixed[1], 14, fixed[14])
for r, match in pairs.items():
    assert len(set().union(*map(set, match))) == 2*len(match)
    for (u,v) in match:
        assert 1 <= u < v <= 14
        assert any(v-u == abs(r-s) and {u,v} <= pts for s,pts in fixed.items())
other = sum(14-len(e) for i,e in pairs.items() if i not in (11,12))
assert other == 76
assert all(len(pairs[r]) == 5 and all(not ({5,6} & set(pair)) for pair in pairs[r]) for r in (11,12))
assert [{1,2},{2,4}] == [set(range(1,15)) - {5,6} - set().union(*map(set,pairs[r])) for r in (11,12)]

def rows(r):
    for k in (9,8,7):
        for bits in combinations(range(1,15),k):
            v = set(bits)
            if all(compatible(r,v,s,fixed[s]) for s in fixed):
                yield v

A,B = (list(rows(r)) for r in (11,12))
test = Counter()
for a in A:
    for b in B:
        if len(a)+len(b) >= 16 and compatible(11,a,12,b):
            test[len(a)+len(b)] += 1
assert lit(495) in A and lit(13113) in B and compatible(11,lit(495),12,lit(13113))
assert len(lit(495))+len(lit(13113))==16
assert dict(test) == {16:210}
print('All disjoint pairs valid. A and B reach 16 in 210 ways and never 17.')
print('For this boundary alone, total <=',sum(map(len,fixed.values()))+other+max(test))
