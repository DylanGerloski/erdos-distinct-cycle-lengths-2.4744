"""A second exact checker for a certificate in my_cert.py's format, sharing no code with my_cert.py.

    python exact_check.py CERT.json OUT.json

It counts cycles differently: it builds a spanning tree, takes every non-empty sum of the fundamental cycles, and keeps
a sum only when it is a single cycle (every degree 2, connected). my_cert.py instead finds cycles by direct search.
It reads only certificates in which every edge of a graph has the same length r/e, where r = e - v + 1 is the graph's
cycle rank and e its number of edges, so that a cycle of s edges has length s r / e; any other certificate is refused.
Then, in exact Fractions: R = sum r w (v - u), M = sum r w (v^2 - u^2) / 2, and the cycle-length density, accumulated
over sorted jump points, must never exceed 1. The bound is 4(R - M), with R^2/M beside it.

The counting and the density sum are copied from the search code that produced the certificate (space_hist and
exact_value); only the reading of the JSON file is new here. Standard library only."""
import json, sys
from fractions import Fraction as F


def space_hist(edges):
    vs = sorted({v for e in edges for v in e}); parent = {vs[0]: None}; order = [vs[0]]; tree = set()
    adj = {}
    for i, (u, v) in enumerate(edges):
        adj.setdefault(u, []).append((v, i)); adj.setdefault(v, []).append((u, i))
    for x in order:
        for y, i in adj[x]:
            if y not in parent:
                parent[y] = (x, i); order.append(y); tree.add(i)

    def path(x):  # edge mask from x to the root
        m = 0
        while parent[x] is not None:
            x, i = parent[x]; m ^= 1 << i
        return m
    fund = [path(u) ^ path(v) ^ (1 << i) for i, (u, v) in enumerate(edges) if i not in tree]
    h = {}
    for k in range(1, 1 << len(fund)):
        m = 0
        for b in range(len(fund)):
            if k >> b & 1:
                m ^= fund[b]
        es = [edges[i] for i in range(len(edges)) if m >> i & 1]
        deg = {}
        for u, v in es:
            deg[u] = deg.get(u, 0) + 1; deg[v] = deg.get(v, 0) + 1
        if any(d != 2 for d in deg.values()):
            continue
        nb = {}
        for u, v in es:
            nb.setdefault(u, []).append(v); nb.setdefault(v, []).append(u)
        seen, st = set(), [es[0][0]]
        while st:
            x = st.pop()
            if x not in seen:
                seen.add(x); st.extend(nb[x])
        if len(seen) == len(deg):
            h[len(es)] = h.get(len(es), 0) + 1
    return dict(sorted(h.items()))


def connected(edges):
    vs = {v for e in edges for v in e}; seen, st = set(), [next(iter(vs))]
    nb = {}
    for u, v in edges:
        nb.setdefault(u, []).append(v); nb.setdefault(v, []).append(u)
    while st:
        x = st.pop()
        if x not in seen:
            seen.add(x); st.extend(nb[x])
    return seen == vs


def exact_value(prof, rows):
    """rows: (name, u, v, w) Fractions. Returns (4(R-M), R, M, max density, #intervals) in exact arithmetic."""
    R = M = F(0); ch = {}
    for n, u, v, w in rows:
        r, e = prof[n]["r"], prof[n]["e"]
        assert 0 <= u < v and w > 0
        R += r * w * (v - u); M += r * w * (v * v - u * u) / 2
        for s, m in prof[n]["hist"].items():
            lam = F(s * r, e)
            ch[lam * u] = ch.get(lam * u, 0) + w * m / lam
            ch[lam * v] = ch.get(lam * v, 0) - w * m / lam
    ch.setdefault(F(0), F(0))
    h = mx = F(0)
    for x in sorted(ch):
        h += ch[x]; mx = max(mx, h)
    assert h == 0
    return 4 * (R - M), R, M, mx, len(ch) - 1


def vertex(x):
    return tuple(x) if isinstance(x, list) else x


def main(cert_path, out_path):
    cert = json.load(open(cert_path))
    prof, refused = {}, []
    for name, g in cert["graphs"].items():
        edges = [(vertex(a), vertex(b)) for a, b, _ in g["edges"]]
        e = len(edges); r = e - len({v for ed in edges for v in ed}) + 1
        if not connected(edges) or any(a == b for a, b in edges) or any(F(x) != F(r, e) for _, _, x in g["edges"]):
            refused.append(name)
            continue
        prof[name] = {"r": r, "e": e, "hist": space_hist(edges)}
    res = {"label": "TRIAGE", "refused_graphs": refused}
    if not refused:
        rows = [(n, F(u), F(v), F(w)) for n, u, v, w in cert["rows"]]
        val, R, M, mx, nint = exact_value(prof, rows)
        res.update({"four_R_minus_M": str(val), "four_R_minus_M_float": float(val), "R": str(R), "M": str(M),
                    "R2_over_M": str(R * R / M), "max_density": str(mx), "cap_ok": mx <= 1, "rows": len(rows),
                    "graphs": len(prof), "intervals": nint,
                    "n_cycles": {n: sum(p["hist"].values()) for n, p in prof.items()}})
    json.dump(res, open(out_path, "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "n_cycles"}))
    return 0 if not refused else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
