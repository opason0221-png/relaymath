"""Offline local consistency test for Giam's 15 partial firing-squad tables.

Usage: python check_gap.py /path/to/data [--json]
The two input files, their pinned sources and the argument are in README.md.
Uses Python 3.10+ and the standard library. No network calls or input execution.
"""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys
import argparse

WORK = "LGAB"
OMIT = "*GG AA* AB* AL* BBB BBL BG* BGL GAA GAG GBG GG* GGA GGB GL* GLG LBG LG* LGG LLA LLG".split()
SMALL = sorted(OMIT+["LAA"])
FIXED = ("LLL", "LL*")
DATA = [
    ("five_state_2-21.txt", "0086ccc8b7116c00a19d0500222216011ff3a0bb17eba5a2bd43fee3b79205a0"),
    ("germ0_rules_2-21.txt", "92f462c833bfdf1539cdcaa3e5810e34483b47c6ba120e3fb89cad7c1dc0b09b"),
]
SIZES = [75, 71, 75, 74, 74, 73, 75, 71, 71, 72, 73, 77, 76, 73, 77]


def require(ok):
    if not ok:
        raise ValueError("Inconsistent input or calculation")


def load_tables(folder):
    def lines(name, digest):
        b = (folder / name).read_bytes().replace(b"\r\n", b"\n")
        require(sha256(b).hexdigest() == digest)
        return [r.strip() for r in b.decode("ascii").splitlines()
                if r.strip() and not r.startswith("#")]
    main, other = [lines(*entry) for entry in DATA]
    require(main[0] == "k 5")
    tables = [{"".join(s.split()[:3]): s.split()[3] for s in main[1:]}]
    tables += [dict(p.split("=") for p in r.split()) for r in other]
    require(list(map(len, tables)) == SIZES)
    for d in tables:
        require(d["LLL"] == d["LL*"] == "L")
    return tables


def control(d, n):
    row = "G" + "L" * (n-1)
    for t in range(1, 2*n-1):
        a = "*" + row + "*"
        row = "".join(d[a[i:i+3]] for i in range(n))
        require(row == "F"*n if t == 2*n-2 else "F" not in row)


def propagate(d, n, pin=None, limit=3):
    """Return (pass, time, cell) at the first empty local constraint.

    The first pass only narrows the output. Later passes use support
    on all four positions, alternating backward and forward. Use
    limit=None for iteration to stability. An unresolved
    diagram is not a witness. Time and cells start at 0 and 1 respectively.
    """
    deadline = 2*n-2
    board = [["*"] + list("G" + "L"*(n-1)) + ["*"]]
    board.extend([["*"] + [WORK]*n + ["*"] for _ in range(1, deadline)])
    board.append(["*"] + ["F"]*n + ["*"])
    if pin:
        t, i, v = pin
        require(0 < t < deadline and 1 <= i <= n and v in board[t][i])
        board[t][i] = v
    step = 0
    while limit is None or step < limit:
        step += 1
        changed = False
        times = range(deadline, 0, -1) if step % 2 == 0 else range(1, deadline+1)
        for t in times:
            prev, row = board[t-1], board[t]
            for i in range(1, n+1):
                abc, target = prev[i-1:i+2], row[i]
                if step == 1:
                    allowed = set()
                    for a, b, c in product(*abc):
                        v = d.get(a+b+c)
                        if v is None:
                            allowed.update(target)
                            break
                        if v in target:
                            allowed.add(v)
                    if not allowed:
                        return step, t, i
                    row[i] = "".join(sorted(allowed))
                else:
                    # An unlisted input imposes no relation, even with another
                    # occurrence of the very same triple elsewhere in the run.
                    live = [(a,b,c,v) for a,b,c,v in product(*abc, target)
                            if d.get(a+b+c, v) == v]
                    if not live:
                        return step, t, i
                    keep = ["".join(sorted(set(col))) for col in zip(*live)]
                    if keep[:3] != abc or keep[3] != target:
                        changed = True
                    prev[i-1:i+2] = keep[:3]
                    row[i] = keep[3]
        if step > 1 and not changed:
            break
    return None


def subset(table, omit):
    d = table.copy()
    for k in omit:
        require(k in d and k not in FIXED)
        del d[k]
    return d


def minimum(table):
    """Monotonicity certifies a minimum when the necessary entries suffice."""
    result = []
    for limit, omit in [(3, OMIT), (None, SMALL)]:
        hit = propagate(subset(table, omit), 22, limit=limit)
        require(hit == ((3 if limit else 5), 42, 21))
        need = set(FIXED)
        for k in table:
            if k not in FIXED and propagate(subset(table, [k]), 22, limit=limit) is None:
                need.add(k)
        require(need == set(table)-set(omit))
        result.append(dict(passes=limit or "stable", minimum=len(need),
                           omit=omit, hit=list(hit)))
    return result


def audit(tables):
    result = []
    for j, d in enumerate(tables):
        for n in range(2, 22):
            control(d, n)
            require(propagate(d, n) is None)
        for n in range(22, 47):
            reason = propagate(d, n)
            require(reason is not None)
            result.append([j,n,*reason])
    require(len(result) == 375)
    require([[r[0],r[1]] for r in result if r[2] > 1] == [[13,22],[13,23]])
    return result


def forward_splits(table):
    """Independent first-pass proof of the two exceptional cases."""
    for n in (22, 23):
        t = 2*n - 13
        for symbol in WORK:
            hit = propagate(table, n, (t, 14, symbol), limit=1)
            require(hit and hit[0] == 1)
            print("length", n, "at", (t, 14), symbol, "empty at", hit[1:])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--json", action="store_true")
    p.add_argument("--minimum", action="store_true")
    p.add_argument("--exceptions", action="store_true")
    p.add_argument("--omit", nargs="*")
    p.add_argument("--seed", action="store_true", help="Start with the 51 retained entries")
    p.add_argument("--split", type=int, nargs=2, metavar=("TIME", "CELL"))
    args = p.parse_args()
    tables = load_tables(args.folder)
    if args.exceptions:
        forward_splits(tables[13])
        sys.exit(0)
    if args.minimum:
        print(json.dumps(minimum(tables[13]), indent=2))
        sys.exit(0)
    if args.omit is not None or args.seed or args.split:
        d = subset(tables[13], (SMALL if args.seed else []) + (args.omit or []))
        print("Entries retained", len(d))
        hit = propagate(d, 22, limit=None)
        print("First contradiction (pass, time, cell)", hit if hit else "inconclusive")
        if not hit and args.split:
            for symbol in WORK:
                hit = propagate(d, 22, (*args.split, symbol), limit=None)
                print(symbol, hit if hit else "inconclusive")
        sys.exit(0)
    results = audit(tables)
    if args.json:
        print(json.dumps(results, separators=(",",":")))
    else:
        print("300 successful controls, lengths 2–21")
        for stage in [1, 2, 3]:
            print("Pass", stage, sum(r[2] == stage for r in results))
        print("Table, length, pass, output time, cell")
        for record in results:
            if record[2] != 1:
                print(*record)
        print("Total exclusions for lengths 22–46", len(results))
