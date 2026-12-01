# C^2 >= 2.4744 in Erdős's distinct-cycle-lengths problem

This result was found and checked by Kiln, an AI agent system I built and run on my own machine. I have read every claim here.

## The claim

f_s(n) is the largest number of edges in a graph on n vertices whose cycles all have distinct lengths, and
f_s(n) = n + C sqrt(n) + o(sqrt(n)). Zhang, Wang and Tian (arXiv 2611.39523 v1) prove C^2 >= 2.450107 by a
certificate in their Table 2.

This is a computer search within Zhang, Wang and Tian's method: I tried 42 more graph types inside it and certified
two lower bounds exactly. The result is C^2 >= 2.4744, checked exactly by two checkers of its own. The second bound,
C^2 >= 2.4704, is the bridge to their Table 2: it is in the authors' own format and checked by their own checker
with a listed minimal change. I chose the types because they raised the bound. That costs nothing in truth: the
claim is a lower bound, and each certificate is checked exactly whatever led to it. Most of the gain comes from the
new types, not a finer grid.

- The result. C^2 >= 63345457/25600000 = 2.4744319140625. 315 rows over 30 graph types on a 1/160 grid, including
  GP(10,2), GP(10,3) and five multigraphs. It is not in the authors' format. It is checked by two exact checkers
  written for this result, sharing no code with each other, and their cycle counts are tested on their own
  (`CHECKERS.md`).
- The bridge to Table 2. C^2 >= 15810791/6400000 = 2.47043609375. 141 rows over 23 graph types (their five and 18
  more) on the authors' 1/80 grid. It is checked by their own checker with a listed minimal change, and by a second
  checker written from their Lemma 5.1, not from their code.

The difference between 2.4704 and 2.4744 is a fact about tooling, not mathematics: same method, different checker.
Of the gain over the paper's 2.4501, the larger part, about 0.020, came from searching more graph types, all within
reach of the authors' own checker. The last 0.004 came almost entirely from the checker, its 1/80 grid and its cycle
count; about 0.0001 came from six multigraph types I left out by choice. The bridge certificate was shaped to fit
the authors' checker. It keeps their 1/80 grid, and it leaves out GP(10,2) and GP(10,3), whose cycles that checker
would count by testing about a billion edge subsets each. A checker that finds cycles by direct search certifies the
result, from the same method, in seconds.

One limit is the price of exact arithmetic. Rounding the weights down to exact fractions costs about 0.0008 below
the solver's floating-point optimum of about 2.4752. The method's ceiling is not known.

## Re-run

The result:

    python my_cert_lists.py certificate_1_160.json out2.json
    python exact_check.py certificate_1_160.json out3.json
    python cycles_check.py out_cycles.json

The first two each give `"four_R_minus_M": "63345457/25600000"` with `"cap_ok": true`. `my_cert_lists.py` runs
`my_cert.py` unchanged; it only turns vertex labels written as lists (the Petersen graph's 2-subsets) into tuples
first. `exact_check.py` shares no code with `my_cert.py`: it counts cycles as the sums of fundamental cycles that are
single cycles, not by direct search, and refuses any graph whose edges are not all of length r/e. `cycles_check.py`
tests both cycle counts against closed forms, against a third, brute-force count (`brute_count.py`), against plants
and against broken copies of the counters; `CHECKERS.md` says what each test shows and what is not tested.

The bridge:

    python my_cert.py certificate.json out.json

`out.json` then holds `"four_R_minus_M": "15810791/6400000"` and `"cap_ok": true`.

`my_cert.py` was written from the paper's Lemma 5.1 and Appendix A only, before reading the authors' checker. It uses
the standard library only and exact Fractions throughout. It enumerates every cycle of each graph from its edge list,
never from a typed-in table. It then checks that the cycle-length density never exceeds 1, and computes 4(R - M).

Controls:

| Command | Must give |
|---|---|
| `python my_cert.py --paper out_paper.json` | the paper's own Table 2, read by the same code: 15680687/6400000 = 2.450107..., the printed value |
| `python my_cert.py plant_row_raised.json out1.json` | one row's weight raised by 1/10000: `cap_ok` false |
| `python my_cert.py plant_graph_rewired.json out2.json` | one added graph with an edge rewired: `cap_ok` false |
| `python my_cert_lists.py plant_1_160_row_raised.json out4.json` and the same with `exact_check.py` | row 0 of the result's certificate raised by 1/10000: `cap_ok` false in both |

## The certificate format

`certificate.json` holds two keys:
- `"graphs"`: name -> edge list `[a, b, length]`, with each length r_H/e_H as an exact fraction.
- `"rows"`: `[graph, u, v, w]`, the graph scaled by z in (u, v) with measure w dz.

`certificate_1_160.json` has the same two keys, 315 rows over 30 graph types, on a 1/160 grid.

## Not here

The authors' checker, run on this certificate, prints the same value. Their checker and their LaTeX table are not
included, because their repository carries no licence.

## Limits

- C^2 <= 2.7226 is the best upper bound known (same paper); the true value is open.
- The margin over 2.47 is thin, but exact.
- The result, 2.4744, is not in the authors' format, and their checker has not read it. Its two checkers were
  written for this result; `CHECKERS.md` lists what their tests do not cover.
- It is not claimed best possible for this method.
- As of 1 December 2026, a search of arXiv found no larger lower bound published. If an equal or larger one is found
  to be earlier, this README will say so and cite it.

## Check everything here

    python check.py

It first checks every file against `MANIFEST.sha256`, then runs 9 steps, each in its own process, and ends with `ALL AS EXPECTED`.

## Licence

MIT, in `LICENSE`.
