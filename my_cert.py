"""the exact checker for the (my review control).
Written from the held HTML of arXiv 2611.39523 (sha 5829caa4bbf5), Lemma 5.1 and Appendix A only, before reading any
code or the authors' verify_certificate.py.

Lemma 5.1: a finite measure on (connected multigraph, positive edge lengths) with integrated rank R, integrated total
length M > 0 and cycle-length measure sigma (every cycle counted with multiplicity) with sigma(dt) <= dt gives
P >= R^2 / M, and P = C^2 (Theorem 1.4). The paper's printed bound is the s = 2 point of the same scaling, 4(R - M),
and R^2/M >= 4(R - M) always.
A row = (graph H as an edge list with rational base lengths x_e, u, v, w): edges scaled by z in (u, v), measure w dz.
  R += r_H w (v - u);  M += W_H w (v^2 - u^2) / 2 (W_H = sum x_e);
  each cycle of base length lam puts density w / lam on (lam u, lam v).
Capacity: the running density, accumulated over sorted jump points, never exceeds 1 (endpoints carry no atoms).
Cycles: enumerated from the edge list (loops, parallel pairs and simple cycles of a multigraph), never typed in.
python -I my_cert.py CERT.json OUT.json   (CERT: {"graphs": {name: {"edges": [[a, b, "x"], ...]}}, "rows": [[name, "u", "v", "w"], ...]})
python -I my_cert.py --paper OUT.json      (the paper's five types and Table 2, plus plants)"""
import json, sys
from fractions import Fraction as Fr


def cycles(edges):
    """All cycles of a multigraph, as lists of edge ids: loops, 2-cycles of parallel edges, and simple cycles of
    length >= 3, each once."""
    adj = {}
    for i, (a, b, _) in enumerate(edges):
        adj.setdefault(a, []).append((b, i))
        if a != b:
            adj.setdefault(b, []).append((a, i))
    found = set()
    for i, (a, b, _) in enumerate(edges):
        if a == b:
            found.add(frozenset([i]))
    verts = sorted(adj)
    for s in verts:
        # paths from s through vertices > s, closing at s; dedupe by edge set
        stack = [(s, (s,), ())]
        while stack:
            v, vp, ep = stack.pop()
            for w, i in adj[v]:
                if i in ep or edges[i][0] == edges[i][1]:
                    continue
                if w == s and len(ep) >= 1:
                    found.add(frozenset(ep + (i,)))
                elif w > s and w not in vp:
                    stack.append((w, vp + (w,), ep + (i,)))
    return [sorted(c) for c in found]


def rank(edges):
    vs = {a for a, b, _ in edges} | {b for a, b, _ in edges}
    parent = {v: v for v in vs}

    def f(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    comp = len(vs)
    for a, b, _ in edges:
        ra, rb = f(a), f(b)
        if ra != rb:
            parent[ra] = rb; comp -= 1
    return len(edges) - len(vs) + comp, comp


def check(cert):
    G = {}
    for name, g in cert["graphs"].items():
        E = [(a, b, Fr(x)) for a, b, x in g["edges"]]
        r, comp = rank(E)
        C = cycles(E)
        lens = {}
        for c in C:
            lam = sum(E[i][2] for i in c)
            lens[lam] = lens.get(lam, 0) + 1
        G[name] = {"E": E, "r": r, "connected": comp == 1, "W": sum(x for _, _, x in E), "lens": lens,
                   "n_cycles": len(C), "sizes": {}}
        for c in C:
            G[name]["sizes"][len(c)] = G[name]["sizes"].get(len(c), 0) + 1
    R = Fr(0); M = Fr(0); jumps = {}
    for name, u, v, w in cert["rows"]:
        u, v, w = Fr(u), Fr(v), Fr(w); g = G[name]
        assert 0 <= u < v and w > 0 and g["connected"] and all(x > 0 for _, _, x in g["E"])
        R += g["r"] * w * (v - u); M += g["W"] * w * (v * v - u * u) / 2
        for lam, mult in g["lens"].items():
            d = w * mult / lam
            jumps[lam * u] = jumps.get(lam * u, 0) + d
            jumps[lam * v] = jumps.get(lam * v, 0) - d
    run = Fr(0); mx = Fr(0); n_int = 0
    for t in sorted(jumps):
        run += jumps[t]
        if run != 0:
            n_int += 1
        mx = max(mx, run)
    return {"graphs": {k: {"r": g["r"], "W": str(g["W"]), "n_cycles": g["n_cycles"],
                           "sizes": {str(s): m for s, m in sorted(g["sizes"].items())}} for k, g in G.items()},
            "R": str(R), "M": str(M), "four_R_minus_M": str(4 * (R - M)), "four_R_minus_M_float": float(4 * (R - M)),
            "R2_over_M": str(R * R / M), "R2_over_M_float": float(R * R / M), "max_density": str(mx),
            "cap_ok": mx <= 1, "final_sum": str(run), "nonzero_intervals": n_int, "jump_points": len(jumps)}


def paper_cert():
    def uni(E, r):   # uniform length r/e on every edge
        return {"edges": [[a, b, str(Fr(r, len(E)))] for a, b in E]}
    T = [(0, 1), (1, 2), (2, 0)]
    B = [(0, 1), (0, 1), (0, 1)]
    K = [(a, b) for a in range(4) for b in range(a + 1, 4)]
    Q = [(a, a ^ (1 << i)) for a in range(8) for i in range(3) if a < a ^ (1 << i)]
    import itertools
    S = [frozenset(c) for c in itertools.combinations(range(5), 2)]
    P = [(i, j) for i in range(10) for j in range(i + 1, 10) if not (S[i] & S[j])]
    graphs = {"T": uni(T, 1), "B": uni(B, 2), "K": uni(K, 3), "Q": uni(Q, 5), "Pet": uni(P, 6)}
    tab = [("T", 0, 52, 10000), ("B", 39, 54, 4444), ("K", 48, 60, 3750), ("K", 60, 62, 3185), ("K", 62, 64, 2353),
           ("Q", 54, 56, 418), ("Q", 56, 61, 1034), ("Q", 61, 70, 572), ("Q", 70, 72, 447), ("Q", 72, 73, 321),
           ("Pet", 49, 51, 108), ("Pet", 51, 60, 385), ("Pet", 60, 62, 602), ("Pet", 62, 64, 810),
           ("Pet", 64, 67, 1398), ("Pet", 67, 70, 952), ("Pet", 70, 72, 295), ("Pet", 72, 74, 144)]
    return graphs, tab


def rows_of(tab):
    return [[h, str(Fr(a, 80)), str(Fr(b, 80)), str(Fr(n, 10000))] for h, a, b, n in tab]


if __name__ == "__main__":
    if sys.argv[1] == "--paper":
        graphs, tab = paper_cert()
        res = {"label": "TRIAGE"}
        cert = {"graphs": graphs, "rows": rows_of(tab)}
        check0 = check   # u = 0 is allowed (the T row): density w/lam on (0, lam v) is finite
        res["paper"] = check0(cert)
        res["paper_claim"] = str(Fr(49, 20) + Fr(687, 6400000))
        # plants: one weight raised must break the cap if that row is binding; a wrong graph must change the value
        p1 = {"graphs": graphs, "rows": rows_of([t if i != 1 else ("B", 39, 54, 4445) for i, t in enumerate(tab)])}
        res["plant_B_weight_up"] = check0(p1)
        g2 = dict(graphs); g2["Pet"] = {"edges": graphs["Pet"]["edges"][:-1] + [[0, 1, graphs["Pet"]["edges"][0][2]]]}
        res["plant_bad_petersen"] = check0({"graphs": g2, "rows": rows_of(tab)})
        json.dump(res, open(sys.argv[2], "w"), indent=1)
        print(json.dumps(res)[:3000])
    else:
        res = {"label": "TRIAGE", "result": check(json.load(open(sys.argv[1])))}
        json.dump(res, open(sys.argv[2], "w"), indent=1)
        print(json.dumps(res)[:3000])
