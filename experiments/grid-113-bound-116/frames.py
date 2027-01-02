"""Independent list of boundary pairs for the Relay 14 x 14 experiment.

Uses only itertools and the standard Python library, 3.10 or later.
Examples: python frames.py 117 --part 37/1024
          python frames.py 117 --manifest > parts-117.csv
This does not search interior rows.
"""
import argparse
import csv
import hashlib
from itertools import combinations, product
import sys
from count_frames import totals

LAST, FULL = 13, 16383


def table(target):
    # Count holes in a row away from its 2 ends. Build the row for every
    # choice of both ends and every possible number of interior holes.
    cap = 125 - target
    source = {}
    for a, b in product((0, 1), repeat=2):
        for p in range(cap + 1):
            source[a,b,p] = [a + (b << LAST) + sum(1 << i for i in c)
                             for c in combinations(range(1,LAST),p)]
    flip = [int(format(i, '014b')[::-1],2) for i in range(1<<14)]
    output = []
    # A corner appears in exactly three of the four unions. A noncorner
    # top or bottom hole appears in two. We use the reflected copies of
    # the ordered pair only after the feasibility test on the counts.
    for nw, ne, sw, se in product((0,1),repeat=4):
        e = nw+ne+sw+se
        if not e:
            continue
        for p,q in product(range(cap+1),repeat=2):
            west = cap - e - max(p-se, q-ne)
            east = cap - e - max(p-sw, q-nw)
            if min(west,east)<0 or p+q>west+east:
                continue
            for t,b in product(source[nw,ne,p],source[sw,se,q]):
                if (t,b)==min((t,b),(b,t),(flip[t],flip[b]),(flip[b],flip[t])):
                    output.append(t<<14|b)
    output.sort()
    if len(output)!=len(set(output)) or len(output)!=sum(x[-1] for x in totals(target)):
        raise ValueError("Boundary orbit counts do not agree")
    return output


def unpack(x):
    return FULL-(x>>14), FULL-(x&FULL)


def part_stats(part):
    bins = [0]*8
    digest = hashlib.sha256()
    for key in part:
        a,b = unpack(key)
        h = 24-(a&8190).bit_count()-(b&8190).bit_count()
        bins[h] += 1
        digest.update(f"{a},{b}\n".encode('ascii'))
    return [len(part),*unpack(part[0]),*unpack(part[-1]),*bins,digest.hexdigest()]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("target",type=int,choices=(117,118))
    opts = ap.add_mutually_exclusive_group()
    opts.add_argument("--part",default="1/1",help="one-based job e.g. 37/1024")
    opts.add_argument("--manifest",action="store_true",help="summary of all 1024 jobs")
    cfg = ap.parse_args()
    try:
        j,n = map(int,cfg.part.split("/"))
        if not 1<=j<=n<=65536:
            raise ValueError
    except ValueError:
        ap.error("Use --part J/N with 1 <= J <= N <= 65536")
    pool = table(cfg.target)
    out = csv.writer(sys.stdout,lineterminator="\n")
    out.writerow(["part","n","first_top","first_bottom","last_top","last_bottom",
                  *(f"h{i}" for i in range(8)),"sha256"])
    if cfg.manifest:
        for i in range(1024):
            out.writerow([f"{i+1}/1024",*part_stats(pool[i::1024])])
    else:
        out.writerow([cfg.part,*part_stats(pool[j-1::n])])

