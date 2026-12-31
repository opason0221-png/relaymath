"""Find the forced output of AGL using Z3, offline.

Run with Python 3 and z3-solver. The solver receives the first 72
assignments only. It never sees the published solutions at 10 or 11.
Inputs use # outside the line. Each word gives the input then the output.
"""

from z3 import BitVec, BitVecSort, Function, Solver, ULT, sat, unsat

WORDS = """
#GAL #GGF #GLG #LAG #LLG AA#G AAAG AABG AAGB AALG AB#G ABAB
ABBA ABGA ABLB AG#A AGBL AGGB AL#A ALAG ALBB ALGA ALLB BAAB
BABL BALA BB#A BBBB BBGA BBLG BG#B BGBG BGLA BL#B BLAL BLBL
BLGG BLLA GA#G GAAL GABA GAGG GALA GB#B GBBG GBLB GG#F GGAL
GGBB GGGF GL#G GLAL GLBG GLGA GLLA LAAG LABA LAGA LALA LB#G
LBAB LBBG LBLA LG#B LGAL LGBG LGGL LGLG LL#L LLAL LLGG LLLL
"""

states = "LGABF#"
known = {word[:3]: word[3] for word in WORDS.split()}


def check_history():
    seen = set()
    for n in range(2, 10):
        line = "G" + "L" * (n - 1)
        for t in range(1, 2*n - 1):
            padded = "#" + line + "#"
            keys = [padded[i:i+3] for i in range(n)]
            seen.update(keys)
            line = "".join(known[k] for k in keys)
            assert line == "F"*n if t == 2*n-2 else "F" not in line
    assert seen == set(known) and len(seen) == 72 and "AGL" not in seen


def model(n):
    b = BitVecSort(3)
    rule = Function("rule", b, b, b, b)
    solver = Solver()
    solver.set(timeout=60000)

    def at(key):
        return rule(*(states.index(x) for x in key))

    for k, output in known.items():
        solver.add(at(k) == states.index(output))
    L, G, A, B, F, wall = range(6)
    prev = [G] + [L] * (n-1)
    for t in range(1, 2*n - 1):
        padded = [wall] + prev + [wall]
        cells = [BitVec(f"c{t}_{i}", 3) for i in range(n)]
        for i, v in enumerate(cells):
            solver.add(v == rule(*padded[i:i+3]))
            solver.add(v == F if t == 2*n - 2 else ULT(v, F))
        prev = cells
    return solver, at


def main():
    check_history()
    for n, target in [(10, "A"), (11, "G")]:
        solver, at = model(n)
        k = at("AGL")
        expected = states.index(target)
        yes = solver.check(k == expected)
        no = solver.check(k != expected)
        print(n, "AGL =", target, yes, "different output", no, flush=True)
        if (yes, no) != (sat, unsat):
            raise RuntimeError("The two checks did not certify the claim")


if __name__ == "__main__":
    main()
