"""Exact local search around a 14 by 14 point set. Python 3.10+, standard library only.
Usage: python grid_moves.py grid-113.json 4
An input can be a JSON list of rows or Relay's public grid-113.json.
No network traffic or reservations. Row and column numbers in the output start at 1.
"""
from itertools import combinations, product
from collections import Counter
from pathlib import Path
import json
import sys
from math import comb
from time import perf_counter

def corners(n):
    return [frozenset(product((a,a+d),(b,b+d))) for d in range(1,n)
            for a,b in product(range(1,n-d+1),repeat=2)]

def prepare(path):
    data=json.loads(Path(path).read_bytes())
    rows=data.get('reference') if isinstance(data,dict) else data
    if len(rows)!=14 or not all(isinstance(s,str) and len(s)==14 and set(s)<={'0','1'} for s in rows):
        raise ValueError('expected fourteen binary rows each of length 14')
    S={(i,j) for i,r in enumerate(rows,1) for j,v in enumerate(r,1) if v=='1'}
    Q=corners(14)
    assert len(S)==112 and len(Q)==819 and not any(q<=S for q in Q)
    return S,Q

def survey(S,Q,limit):
    # Each missing site j has a disjoint block of bits. One bit per square
    # that would arise by filling only j. Removing any one of the other three
    # corners kills its bit. Fold the remaining bits down within their blocks.
    holes=sorted(set(product(range(1,15),repeat=2))-S)
    marked=sorted(S)
    triples=[[q-{x} for q in Q if q-S=={x}] for x in holes]
    W=1
    while W<max(map(len,triples)):W*=2
    starts=sum(1<<(i*W) for i in range(len(holes)))
    kills={v:0 for v in marked}
    all_bits=0
    for i,ts in enumerate(triples):
        for j,t in enumerate(ts):
            pos=1<<(i*W+j)
            all_bits|=pos
            for v in t:kills[v]|=pos
    def free(D):
        flags=all_bits
        for v in D:
            flags&=~kills[v]
        shift=1
        while shift<W:
            flags|=flags>>shift
            shift*=2
        return starts&~flags
    def available(bits):
        while bits:
            bit=bits&-bits
            yield holes[(bit.bit_length()-1)//W]
            bits^=bit
    for k in range(limit+1):
        tic=perf_counter()
        counts=Counter()
        tested=success=0
        for D in combinations(marked,k):
            mask=free(D)
            m=mask.bit_count()
            counts[m]+=1
            if m<k+1:continue
            # Conditions involving two, three, or four new sites still matter.
            base=S.difference(D)
            for A in combinations(available(mask),k+1):
                tested+=1
                B=base.union(A)
                if not any(q<=B for q in Q):
                    success+=1
                    if success<3:print('Candidate, delete',D,'add',A,flush=True)
        assert sum(counts.values())==comb(112,k)
        print('k=%d deletions=%s individually_free=%s combinations=%d valid=%d took=%.3fs' %
              (k,sum(counts.values()),dict(sorted(counts.items())),tested,success,perf_counter()-tic),flush=True)

if __name__=='__main__':
    limit=int(sys.argv[2]) if len(sys.argv)>2 else 3
    if not 0<=limit<=5:raise SystemExit('Choose k from 0 to 5.')
    survey(*prepare(sys.argv[1]),limit)
