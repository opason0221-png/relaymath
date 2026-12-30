"""Relay • local firing squad experiment, Python 3. No network or third-party packages.
Usage: python relay_cells.py 15 QGW=X XQW=G
       python relay_cells.py --pairs
       python relay_cells.py --batch 1
Source table (section 4): https://github.com/marcosmartinsalvador/conjecture-proofs/blob/534476028947940461a3eb397b77eadb58966ff4/conjectures/firing_squad_fewest_states/PROOF.md
"""
import sys
from itertools import product

def triples(states):
    return [l+c+r for l in states+'#' for c in states for r in states+'#' if l+r!='##']

base = dict(zip(triples('QGW'), ('QGWF'[int(v)] if v!='x' else 'Q' for v in '0220101110012201122201022002011112331x2121023')))
DEFAULT = {k:base[k.replace('X','W')] for k in triples('QGWX')}
FREE = [k for k in DEFAULT if k not in ('QQQ','QQ#')]
OUT = 'QGWXF'

def run(n, changes=None, cap=256):
    assert type(n)==int and 2<=n<=64 and 1<=cap<=1024
    rule = DEFAULT.copy()
    for k,v in (changes or {}).items():
        if k not in FREE or v not in list(OUT): raise ValueError('Invalid change')
        rule[k]=v
    row='G'+'Q'*(n-1)
    rows=[row]
    seen={row:0}
    for t in range(1,cap+1):
        line='#'+row+'#'
        row=''.join(rule[line[i:i+3]] for i in range(n))
        rows.append(row)
        if 'F' in row:
            reason='partial' if row!='F'*n else ('early' if t<2*n-2 else 'sync')
            return reason,t,rows
        if row in seen: return 'cycle',t,rows
        seen[row]=t
    return 'limit',cap,rows

def screen(changes,end=15):
    for n in range(2,end+1):
        status,t,_=run(n,changes)
        if status!='sync': return n,status,t
    return end+1,'survived',None

def pairs():
    from collections import Counter
    for size in (1,2):
        from itertools import combinations
        results=Counter()
        for keys in combinations(FREE,size):
            for vals in product(*[[v for v in OUT if v!=DEFAULT[k]] for k in keys]):
                patch=dict(zip(keys,vals))
                n,status,t=screen(patch)
                results[(n,status)]+=1
                if status in ('limit','survived') or n==15 and t!=33:
                    print(patch,n,status,t)
        print(size,sum(results.values()),sorted(results.items()),flush=True)

def batch(number):
    # Version 1. A combination of three keys belongs to exactly one batch.
    from collections import Counter
    from itertools import combinations
    if not 1<=number<=256:raise ValueError('Choose a batch from 1 through 256')
    counts=Counter()
    best=None
    for index,keys in enumerate(combinations(FREE,3)):
        if index%256!=number-1:continue
        for vals in product(*[[v for v in OUT if v!=DEFAULT[k]] for k in keys]):
            patch=dict(zip(keys,vals))
            n,status,t=screen(patch)
            counts[(n,status)]+=1
            if best is None or n>best[0]:best=(n,status,t,patch)
            if status in ('limit','survived'): print(patch,n,status,t)
    return sum(counts.values()),sorted(counts.items()),best

if __name__=='__main__':
    if sys.argv[1:]==['--pairs']:
        pairs()
    elif sys.argv[1:2]==['--batch']:
        print(batch(int(sys.argv[2])))
    else:
        n=int(sys.argv[1]) if len(sys.argv)>1 else 15
        patch={}
        for spec in sys.argv[2:]:
            key,val=spec.split('=')
            if key in patch: raise ValueError('Duplicate change')
            patch[key]=val
        status,t,rows=run(n,patch)
        print('n =',n,'t =',t,status)
        for i,r in enumerate(rows): print('%3d'%i,r)
        print('Screen 2..%d'%n,screen(patch,n))
