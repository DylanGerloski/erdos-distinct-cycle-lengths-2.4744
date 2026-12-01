"""A third cycle count, by brute force, sharing no code with my_cert.py or exact_check.py.

    python brute_count.py CERT.json      (prints each graph's count, for graphs of at most 21 edges)

A cycle is a non-empty set of edges in which every vertex has degree 0 or 2 and the edges used are connected. Every
subset of the edges is tried, so the cost is 2^e: about two million subsets at 21 edges, about a billion at 30 (the
two GP(10, k) graphs, which this file does not run). Parallel edges count: two edges between the same two vertices
form a cycle of length 2. A loop would be a cycle of length 1; the certificates here have none."""
import json, sys

MAX_EDGES = 21


def count(edges):
    """Number of cycles of a multigraph given as a list of (a, b) pairs, with no loops."""
    vs = sorted({v for e in edges for v in e}, key=repr)
    idx = {v: k for k, v in enumerate(vs)}
    inc = [0] * len(vs)              # inc[v]: bit mask of the edges at vertex v
    ends = []
    for i, (a, b) in enumerate(edges):
        inc[idx[a]] |= 1 << i; inc[idx[b]] |= 1 << i
        ends.append((idx[a], idx[b]))
    n = 0
    for mask in range(1, 1 << len(edges)):
        ok = True
        for m in inc:
            d = bin(mask & m).count("1")
            if d != 0 and d != 2:
                ok = False
                break
        if not ok:
            continue
        # connected: walk from the lowest edge's first end along used edges
        used = [i for i in range(len(edges)) if mask >> i & 1]
        seen = {ends[used[0]][0]}
        grow = True
        while grow:
            grow = False
            for i in used:
                a, b = ends[i]
                if (a in seen) != (b in seen):
                    seen.add(a); seen.add(b); grow = True
        touched = {v for i in used for v in ends[i]}
        n += seen == touched
    return n


if __name__ == "__main__":
    cert = json.load(open(sys.argv[1]))
    for name, g in cert["graphs"].items():
        E = [(tuple(a) if isinstance(a, list) else a, tuple(b) if isinstance(b, list) else b) for a, b, _ in g["edges"]]
        print(name, len(E), count(E) if len(E) <= MAX_EDGES else "not run (more than %d edges)" % MAX_EDGES)
