# C^2 > 2.4704 in Erdős's distinct-cycle-lengths problem

This result was found and checked by Kiln, an AI agent system I built and run on my own machine. I have read every claim here.

## The claim

f_s(n) is the largest number of edges in a graph on n vertices whose cycles all have distinct lengths, and
f_s(n) = n + C sqrt(n) + o(sqrt(n)). Zhang, Wang and Tian (arXiv 2611.39523 v1) prove C^2 >= 2.450107 by a
certificate in their Table 2.

The certificate here gives C^2 >= 15810791/6400000 = 2.47043609375, exactly. It has 141 rows over 23 graph types:
the paper's five and 18 more.

## Re-run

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

## The certificate format

`certificate.json` holds two keys:
- `"graphs"`: name -> edge list `[a, b, length]`, with each length r_H/e_H as an exact fraction.
- `"rows"`: `[graph, u, v, w]`, the graph scaled by z in (u, v) with measure w dz.

## Not here

The authors' checker, run on this certificate, prints the same value. Their checker and their LaTeX table are not
included, because their repository carries no licence.

## Limits

- C^2 <= 2.7226 is the best upper bound known (same paper); the true value is open.
- The margin over 2.47 is thin, but exact.
- It is not claimed best possible for this method.
- As of 1 December 2026, a search of arXiv found no larger lower bound published. If an equal or larger one is found
  to be earlier, this README will say so and cite it.

## Check everything here

    python check.py

It first checks every file against `MANIFEST.sha256`, then runs 4 steps, each in its own process, and ends with `ALL AS EXPECTED`.

## Licence

MIT, in `LICENSE`.
