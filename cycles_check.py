"""Test the cycle counts of the two checkers that certify C^2 >= 63345457/25600000, on their own. See CHECKERS.md.

    python cycles_check.py OUT.json

Checker 1 counts with my_cert.cycles (depth-first search). Checker 2 counts with exact_check.space_hist (cycle space).
brute_count.count is a third route (every edge subset).
  T1  both counts equal closed forms: K_n, K_{m,n}, wheels W_n, dipoles D_k; and Petersen 57, Heawood 213.
  T2  both counts equal brute_count on every graph of certificate_1_160.json with at most 21 edges.
  T3  three plants on GP(10,2): one edge deleted, one parallel edge added, one endpoint moved. Each changes the count
      from 1168 in both checkers alike. Substituted into the certificate, each is refused or gives another value.
  T4  mutants: each checker's count with the longest cycles of each graph dropped; checker 1 deduplicating by vertex
      set; checker 1 with no dedupe. Each must turn T1 or T2 red.
Exit 0 only if T1-T4 all pass."""
import contextlib, io, json, os, sys, time, types
from fractions import Fraction as F
from itertools import combinations
from math import comb, factorial

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import my_cert  # noqa: E402
import exact_check  # noqa: E402
import brute_count  # noqa: E402

CLAIM = "63345457/25600000"


def T(x):
    return tuple(x) if isinstance(x, list) else x


def cyc1(edges, mod=my_cert):
    """Checker 1's cycles, each as a list of edge ids."""
    return mod.cycles([(T(a), T(b), F(1)) for a, b in edges])


def count1(edges, mod=my_cert):
    return len(cyc1(edges, mod))


def count2(edges):
    return sum(exact_check.space_hist([(T(a), T(b)) for a, b in edges]).values())


def drop_longest1(edges):
    """Mutant of checker 1: the cycles of the largest number of edges are dropped."""
    cs = cyc1(edges)
    top = max(map(len, cs), default=0)
    return sum(1 for c in cs if len(c) != top)


def drop_longest2(edges):
    """Mutant of checker 2: the same, on its histogram by number of edges."""
    h = exact_check.space_hist([(T(a), T(b)) for a, b in edges])
    return sum(v for s, v in h.items() if s != max(h, default=0))


# ---- T1: closed forms, each with its derivation in one line ----
def K(n):
    return list(combinations(range(n), 2))


def K_form(n):
    # a k-cycle of K_n: choose k vertices, arrange them in a cycle: (k-1)!/2 ways
    return sum(comb(n, k) * factorial(k - 1) // 2 for k in range(3, n + 1))


def Kmn(m, n):
    return [(a, m + b) for a in range(m) for b in range(n)]


def Kmn_form(m, n):
    # a 2k-cycle of K_{m,n} alternates k vertices of each side: C(m,k) C(n,k) orderings k! k!, over 2k rotations/flips
    return sum(comb(m, k) * comb(n, k) * factorial(k) ** 2 // (2 * k) for k in range(2, min(m, n) + 1))


def W(n):
    return [(i, (i + 1) % n) for i in range(n)] + [(i, n) for i in range(n)]


def W_form(n):
    # the rim, plus one cycle per rim arc (start, length 1..n-1) through the hub: 1 + n(n-1)
    return n * n - n + 1


def D(k):
    return [(0, 1)] * k


def D_form(k):
    # any two of the k parallel edges make a 2-cycle, and nothing else is a cycle
    return comb(k, 2)


def petersen():
    S = [frozenset(c) for c in combinations(range(5), 2)]
    return [(i, j) for i in range(10) for j in range(i + 1, 10) if not (S[i] & S[j])]


def heawood():
    lines = [{i % 7, (i + 1) % 7, (i + 3) % 7} for i in range(7)]
    return [(p, 7 + l) for l in range(7) for p in sorted(lines[l])]


def t1_cases():
    out = [("K%d" % n, K(n), K_form(n)) for n in range(3, 8)]
    out += [("K%d,%d" % (m, n), Kmn(m, n), Kmn_form(m, n)) for m in range(2, 5) for n in range(m, 5)]
    out += [("W%d" % n, W(n), W_form(n)) for n in range(3, 8)]
    out += [("D%d" % k, D(k), D_form(k)) for k in range(2, 7)]
    out += [("Petersen", petersen(), 57), ("Heawood", heawood(), 213)]   # cited in CHECKERS.md
    return out


def t1(c1=count1, c2=count2):
    rows = [{"graph": n, "want": w, "checker1": c1(E), "checker2": c2(E)} for n, E, w in t1_cases()]
    for r in rows:
        r["ok"] = r["checker1"] == r["want"] == r["checker2"]
    return all(r["ok"] for r in rows), rows


def t2(G, c1=count1, c2=count2, brute=None):
    brute = brute if brute is not None else {}
    rows = []
    for n, E in G.items():
        if len(E) > brute_count.MAX_EDGES:
            rows.append({"graph": n, "edges": len(E), "brute": "not run (LIMIT)", "checker1": c1(E),
                         "checker2": c2(E), "ok": c1(E) == c2(E)})
            continue
        if n not in brute:
            brute[n] = brute_count.count([(T(a), T(b)) for a, b in E])
        rows.append({"graph": n, "edges": len(E), "brute": brute[n], "checker1": c1(E), "checker2": c2(E)})
        rows[-1]["ok"] = rows[-1]["checker1"] == brute[n] == rows[-1]["checker2"]
    return all(r["ok"] for r in rows), rows


def connected(E):
    vs = {v for e in E for v in e}; seen, st = set(), [next(iter(vs))]
    while st:
        x = st.pop()
        if x not in seen:
            seen.add(x); st.extend(b if a == x else a for a, b in E if x in (a, b))
    return seen == vs


def plants(gp):
    """The three GP(10,2) plants, each chosen deterministically and checked to fit its definition."""
    out = {}
    for i in range(len(gp)):
        E = gp[:i] + gp[i + 1:]
        if connected(E):
            out["(a) one edge deleted: %s" % (gp[i],)] = E
            break
    out["(b) one parallel edge added beside %s" % (gp[0],)] = gp + [gp[0]]
    pairs = {frozenset(e) for e in gp}
    vs = sorted({v for e in gp for v in e}, key=repr)
    for i, (a, b) in enumerate(gp):
        for c in vs:
            if c not in (a, b) and frozenset((a, c)) not in pairs:
                E = gp[:i] + [(a, c)] + gp[i + 1:]
                if connected(E):
                    out["(c) edge %s moved to %s" % ((a, b), (a, c))] = E
                    break
        if len(out) == 3:
            break
    return out


def run_both(cert):
    q = json.loads(json.dumps(cert))
    for g in q["graphs"].values():
        g["edges"] = [[T(a), T(b), x] for a, b, x in g["edges"]]
    m = my_cert.check(q)
    tmp, out = os.path.join(HERE, "_t3_cert.json"), os.path.join(HERE, "_t3_out.json")
    json.dump(cert, open(tmp, "w"))
    with contextlib.redirect_stdout(io.StringIO()):
        exact_check.main(tmp, out)
    x = json.load(open(out))
    os.remove(tmp); os.remove(out)
    return [m["four_R_minus_M"], m["cap_ok"]], [x.get("four_R_minus_M"), x.get("cap_ok")]


def t3(cert, G):
    gp = G["GP10_2"]
    base = (count1(gp), count2(gp))
    rows = []
    for label, E in plants(gp).items():
        a, b = count1(E), count2(E)
        p = json.loads(json.dumps(cert))
        r = len(E) - len({v for e in E for v in map(T, e)}) + 1
        p["graphs"]["GP10_2"] = {"edges": [[x, y, str(F(r, len(E)))] for x, y in E]}
        one, two = run_both(p)
        held = lambda res: res[1] is True and res[0] == CLAIM     # the plant would pass as the claim
        rows.append({"plant": label, "n_cycles_before": list(base), "n_cycles_after": [a, b], "checker1": one,
                     "checker2": two, "ok": a == b and a != 1168 and not held(one) and not held(two)})
    return len(rows) == 3 and base == (1168, 1168) and all(r["ok"] for r in rows), rows


def mutant(mod, old, new):
    src = open(mod.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType(mod.__name__ + "_mutant")
    exec(compile(src.replace(old, new), mod.__file__ + " (mutant)", "exec"), m.__dict__)
    return m


def t4(G, brute):
    vset = mutant(my_cert, "found.add(frozenset(ep + (i,)))", "found.add(frozenset(vp))")
    nodd = mutant(my_cert, "found.add(frozenset(ep + (i,)))", "found.add(tuple(ep + (i,)))")
    cases = [("checker 1, longest cycles dropped", drop_longest1, count2),
             ("checker 2, longest cycles dropped", count1, drop_longest2),
             ("checker 1, dedupe by vertex set", lambda E: count1(E, vset), count2),
             ("checker 1, no dedupe", lambda E: count1(E, nodd), count2)]
    rows = []
    for label, c1, c2 in cases:
        ok1, r1 = t1(c1, c2)
        ok2, _ = t2(G, c1, c2, brute)
        rows.append({"mutant": label, "T1_red": not ok1, "T2_red": not ok2,
                     "T1_red_lines": [r["graph"] for r in r1 if not r["ok"]]})
        rows[-1]["ok"] = rows[-1]["T1_red"] or rows[-1]["T2_red"]
    dip = [r for r in rows if "vertex set" in r["mutant"]][0]
    dip_ok = any(g.startswith("D") for g in dip["T1_red_lines"])
    return all(r["ok"] for r in rows) and dip_ok, rows


def main(out_path):
    t0 = time.time()
    cert = json.load(open(os.path.join(HERE, "certificate_1_160.json")))
    G = {n: [(T(a), T(b)) for a, b, _ in g["edges"]] for n, g in cert["graphs"].items()}
    res, brute = {"label": "TRIAGE"}, {}
    ok1, res["T1"] = t1()
    ok2, res["T2"] = t2(G, brute=brute)
    ok3, res["T3"] = t3(cert, G)
    ok4, res["T4"] = t4(G, brute)
    res["pass"] = {"T1": ok1, "T2": ok2, "T3": ok3, "T4": ok4}
    res["all_pass"] = all(res["pass"].values())
    res["seconds"] = round(time.time() - t0, 1)
    json.dump(res, open(out_path, "w"), indent=1)
    print(json.dumps(res["pass"]), "%.1f s" % res["seconds"], "ALL PASS" if res["all_pass"] else "NOT ALL PASS")
    return 0 if res["all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
