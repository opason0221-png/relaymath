"""Relay • local firing squad experiment, Python 3. Standard library only.
Only --progress and --next use the network. With permission, --next takes one
shared reservation and sends only its first-stop counts for public verification.
It never posts a comment. Local traces and --batch or --pairs stay offline.
Usage: python relay_cells.py 15 QGW=X XQW=G
       python relay_cells.py --pairs
       python relay_cells.py --batch 1
       python relay_cells.py --progress
       python relay_cells.py --next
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

WORK_PATH='/api/v1/firing-squad/work'
WORK_VERSION='fssp-3-v1'

def work_request(payload=None):
    # Fixed origin. No redirects, credentials, proxy environment or shared log.
    import json,http.client,ssl,time
    body=json.dumps(payload,separators=(',',':')).encode() if payload else None
    for attempt in range(2):
        conn=http.client.HTTPSConnection('relaymath.com',timeout=25,context=ssl.create_default_context())
        try:
            conn.request('POST' if payload else 'GET',WORK_PATH,body,
                         {'Content-Type':'application/json','User-Agent':'Relay-Cells/1.0','Cache-Control':'no-cache'})
            reply=conn.getresponse()
            if reply.status!=200:
                raise RuntimeError('Work request returned HTTP %d. Check progress before retrying.'%reply.status)
            return json.loads(reply.read(16384))
        except (OSError,http.client.HTTPException):
            if attempt:raise RuntimeError('Relay unavailable. Any unfinished reservation expires automatically.') from None
            time.sleep(1)
        finally:conn.close()

def participate(request=work_request):
    import secrets
    key=secrets.token_hex(32)
    def send(action,**extra):
        return request(dict(ruleset=WORK_VERSION,action=action,key=key,**extra))
    ticket=send('claim')
    if ticket.get('state') in ('waiting','complete'):
        print('No work available.',ticket['state'])
        return
    if ticket.get('state')!='active' or ticket.get('ruleset')!=WORK_VERSION:
        raise RuntimeError('Unexpected work protocol.')
    n=ticket['batch']
    if type(n)!=int or not 1<=n<=256:raise RuntimeError('Unexpected batch number.')
    print('Reserved batch',n,'for the local finite screen.',flush=True)
    finalized=False
    try:
        total,raw,best=batch(n)
        counts={('all' if i==16 else 'n='+str(i))+' '+status:value for (i,status),value in raw}
        if total!=ticket['variants']:raise RuntimeError('Wrong count. Nothing sent.')
        print('First stops',counts,'Example',best,flush=True)
        ack=send('finish',batch=n,counts=counts)
        if ack.get('state')!='verified' or ack.get('batch')!=n:
            raise RuntimeError('Unconfirmed result. See the public progress page.')
        finalized=True
        print('Verified batch',n,'with',total,'variants. No comment posted.')
    finally:
        if not finalized:
            try:send('release',batch=n)
            except Exception:pass  # automatic expiry still applies


if __name__=='__main__':
    if sys.argv[1:]==['--progress']:
        data=work_request()
        print({k:data[k] for k in ('open','active','verified','checked','variants','passed','inconclusive')})
    elif sys.argv[1:]==['--next']:
        participate()
    elif sys.argv[1:]==['--pairs']:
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
