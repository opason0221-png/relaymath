"""Replay a boundary-condition comparison with the public ten-replay.zip."""
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from zipfile import ZipFile

DIGEST = "3882f59ad563c05c84ff015f5a4960380e3a8ab0470852bfabd5b849cdf020a7"


def check(ok):
    if not ok:
        raise ValueError("Unexpected data or trace")


def replay(d, n, seen, partial=False):
    row = "G" + "L" * (n-1)
    rows = [row]
    for t in range(1, 2*n-1):
        s = "#" + row + "#"
        inputs = [s[i:i+3] for i in range(n)]
        seen.update(inputs)
        row = "".join(d.get(k, "?") for k in inputs)
        if not partial:
            check("?" not in row and (row == "F"*n if t == 2*n-2 else "F" not in row))
        rows.append(row)
    return rows


def audit(path):
    data = path.read_bytes()
    check(sha256(data).hexdigest() == DIGEST)
    with ZipFile(BytesIO(data)) as f:
        base = json.loads(f.read("firing-frontier.json"))["rules"]
        edits = json.loads(f.read("ten-tables.json"))
    seen = set()
    for n in range(2, 22):
        replay(base, n, seen)
    check("#LL" not in seen)
    uses = Counter()
    for index, (_, _, text) in enumerate(edits):
        rule = dict(base)
        rule.update({text[i:i+3]: text[i+3] for i in range(0, len(text), 4)})
        seen = set()
        for n in range(2, 11):
            rows = replay(rule, n, seen)
            if index == 0 and n == 8:
                here = set()
                replay(rule, n, here)
                check("LGG" in here and rule["LGG"] == "L")
            if index == 0 and n == 9:
                changed = {k: rule[k] for k in seen}
                changed["#LL"] = "L"
                alt = replay(changed, n, set(), True)
                check(alt[:15] == rows[:15] and rows[-3:] == ["LLGBBLGLB", "G"*9, "F"*9])
                check(alt[-2:] == ["L"+"G"*8, "?L"+"F"*7])
                for i in range(14, 17):
                    print(i, rows[i], alt[i])
        uses[rule["#LL"] if "#LL" in seen else "unused"] += 1
    check(len(edits) == 838 and uses["unused"] == 591 and uses["L"] == 22)
    print("Preserved", uses["unused"]+uses["L"], "of", len(edits))
    print("Outputs on #LL", dict(uses))


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
