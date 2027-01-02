"""Audit the marked input lists for the 117 experiment. Python 3.10+.

Run from this directory. Uses no network, no shell commands and no packages.
It checks inputs and reported counts, not the search for interior rows.
"""
import argparse
import sys
import csv
import hashlib
from pathlib import Path
from frames import table, unpack, part_stats
from count_frames import totals

if not __debug__:
    raise SystemExit("Run with assertions enabled")
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--stdin", action="store_true", help="compare all 488996 top,bottom,L,R,h lines from one of the two solvers")
opt = parser.parse_args()
root = Path(__file__).resolve().parent
def mirror(x):
    return sum(((x >> i) & 1) << (13-i) for i in range(14))

rev = [mirror(i) for i in range(16384)]
for m, v in enumerate(rev):
    assert rev[v] == m and m.bit_count() == v.bit_count()
    assert v == int(format(m, '014b')[::-1], 2)

# Independent count by orbits. The four comparisons are the ones in Boundary.lean.
bins = list(totals(117))
assert [sum(r[i] for r in bins) for i in range(1,6)] == [1954243,677,387,677,488996]
assert [r[-1] for r in bins] == [6,90,1062,7590,39246,129162,202940,108900]
pool = table(117)
H = hashlib.sha256()
for key in pool:
    top, bottom = unpack(key)
    x, y = 16383-top, 16383-bottom
    X,Y = rev[x],rev[y]
    assert x<=X and x<=y and x<=Y and (x!=X or y<=Y)
    assert (x,y) == min((x,y),(y,x),(X,Y),(Y,X))
    t,b = x.bit_count(),y.bit_count()
    e = (x & 8193).bit_count() + (y & 8193).bit_count()
    L = 8 - max(t+(y&1), b+(x&1))
    R = 8 - max(t+(y>>13), b+(x>>13))
    assert e>=1 and t<=8 and b<=8 and t+b<=9 and t+b-e<=7
    assert min(L,R)>=0 and t+b-e<=L+R
    if opt.stdin:
        row = sys.stdin.readline().strip()
        assert row == f"{top},{bottom},{L},{R},{t+b-e}", (top, bottom, row)
    H.update(f"{top},{bottom}\n".encode('ascii'))
if opt.stdin:
    assert not sys.stdin.read(), "extra rows after all boundary pairs"
    print("All marked pairs, side allowances and h values match in order.")
assert H.hexdigest() == "090425f77eb7b498b688c32526b2e7306b387d100026f68bfa9ec1a71693d15c"
with (root/'parts-117.csv').open('r',encoding='utf-8',newline='') as f:
    cols,*jobs = list(csv.reader(f))
assert len(jobs)==1024
for i,job in enumerate(jobs):
    assert job==[f"{i+1}/1024",*map(str,part_stats(pool[i::1024]))]
print('Mask reversals 16384, boundary pairs 488996, batch records 1024. All checks passed.')
print('Marked boundary input SHA-256',H.hexdigest())

