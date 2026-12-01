# The checkers, and how their cycle counts are tested

Both bounds come from the same computation: add up the rank and length of each graph in the certificate, and check
that the lengths of all their cycles never pile up at a density above 1. If a checker missed a cycle, it would see
too little density and could pass a certificate that is false. So the part of each checker that most needs testing
is its cycle count, and `cycles_check.py` tests that count on its own. `check.py` runs it.

## The three ways cycles are counted here

**Checker 1, `my_cert.py` (direct search).**
- Each loop is a cycle by itself.
- For each starting vertex s, it walks paths that leave s and visit only vertices larger than s, never reusing an
  edge, and records a cycle each time an edge leads back to s. Two parallel edges between s and one other vertex
  close a cycle of two edges. Such 2-cycles are cycles in the paper's sense: a multigraph's cycle-length measure
  counts every cycle, with multiplicity.
- Each cycle is found twice, once in each direction, and twice is not counted twice. Cycles are kept as the SET OF
  EDGES they use, so both directions give one entry.
- The set is of edges, not vertices, because in a multigraph two different cycles can pass through the same vertices.
  Two parallel 2-cycles between the same pair are an example.

`my_cert_lists.py` runs `my_cert.py` unchanged. It only turns vertex labels written as lists into tuples first.

**Checker 2, `exact_check.py` (cycle space).**
- It grows a spanning tree. Each edge outside the tree closes one fundamental cycle.
- It then forms every non-empty sum of the fundamental cycles, mod 2 as sets of edges. It keeps a sum when every
  vertex it touches has degree 2 and the sum is connected, which is exactly when it is a single cycle.
- It shares no code with checker 1.

**The third route, `brute_count.py` (every edge subset).**
- It tries every subset of the edges and keeps those in which every vertex has degree 0 or 2 and the edges are
  connected.
- This is the slow route: it costs 2^e for e edges. It runs only on graphs of at most 21 edges.

## What each test shows

| Test | What it runs | What passing shows |
|---|---|---|
| T1 | Both checkers' counts against counts that hold by a formula: K_n (n = 3..7), K_{m,n} (2 <= m <= n <= 4), wheels W_n (n = 3..7), dipoles D_k (k parallel edges, k = 2..6), each with its one-line derivation in `cycles_check.py`; and Petersen 57, Heawood 213 | Both counters are right on graph families whose counts are known by a formula, including multigraphs. |
| T2 | Both checkers against `brute_count.py` on every graph of `certificate_1_160.json` with at most 21 edges (27 of its 30) | On the graphs the certificate uses, three different counts agree. |
| T3 | Three plants on GP(10,2): one edge deleted, one parallel edge added, one edge's endpoint moved. Each is put into the certificate with lengths reset to r/e and run through both checkers | Each plant changes the count from 1168, and the two checkers agree on the new count. No planted certificate passes as the claim: each is refused. |
| T4 | Broken copies of the counters, run through T1 and T2. Each checker loses the cycles of the largest size in each graph. Checker 1 is also run deduplicating by vertex set, and with no dedupe | Every broken copy turns T1 and T2 red, and the vertex-set copy turns the dipole lines red. So a counter that drops or merges cycles would be caught. |

Petersen 57 and Heawood 213 are not cited to a published source here. Each is also counted by the brute-force route,
Petersen in T1 and Heawood in T2, and the three routes agree.

All of T1-T4 take about 5 seconds.

## What is not tested

- GP(8,3), GP(10,2) and GP(10,3) have 24, 30 and 30 edges. That is too many for the brute-force route (2^24 to
  2^30 subsets), and none of them has a closed form here. Their counts rest on the two checkers agreeing.
- Both checkers and the brute-force route were written by the same AI system. They share no code, but they may
  share a misreading of the paper.
- The authors' own checker has not read `certificate_1_160.json`. Its cycle count tests edge subsets and would need
  about a billion subsets for each GP(10, k).
- The density sum and the values R, M and 4(R - M) are checked by the two checkers agreeing exactly. Only the cycle
  count is tested on its own here.
