"""Re-run every check in this folder and compare each with the answer it must print.
    python check.py            (Python 3.9+, standard library only)
Step 0 checks every file against MANIFEST.sha256. Each later step runs as a separate process and passes only
if its exit code and output match what is written beside it here. The last line is ALL AS EXPECTED or the
number of steps that did not match."""
import json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable


def has(*subs):
    return lambda out, d: all(s in out for s in subs)


def json_out(path, test):
    def f(out, d):
        try:
            return test(json.load(open(os.path.join(d, path))))
        except Exception:
            return False
    return f


R4 = lambda r: r["result"]
STEPS = [
    (".", ["my_cert.py", "certificate.json", "out_claim.json"], 0,
     json_out("out_claim.json", lambda r: R4(r)["four_R_minus_M"] == "15810791/6400000" and R4(r)["cap_ok"]),
     "the claim: C^2 >= 15810791/6400000 = 2.47043609375, capacity at most 1"),
    (".", ["my_cert.py", "--paper", "out_paper.json"], 0,
     json_out("out_paper.json", lambda r: r["paper"]["four_R_minus_M"] == "15680687/6400000"),
     "control: the paper's own Table 2 gives its printed 2.450107..."),
    (".", ["my_cert.py", "plant_row_raised.json", "out_plant1.json"], 0,
     json_out("out_plant1.json", lambda r: not R4(r)["cap_ok"]),
     "plant: one row's weight raised by 1/10000 breaks the capacity"),
    (".", ["my_cert.py", "plant_graph_rewired.json", "out_plant2.json"], 0,
     json_out("out_plant2.json", lambda r: not R4(r)["cap_ok"]),
     "plant: one added graph with an edge rewired breaks the capacity"),
]

def manifest():
    """Step 0: every file listed in MANIFEST.sha256 has the listed sha256, read as raw bytes (no line-end change)."""
    import hashlib
    n = wrong = 0
    for line in open(os.path.join(HERE, "MANIFEST.sha256"), "rb").read().decode("ascii").splitlines():
        h, name = line.split(None, 1)
        p = os.path.join(HERE, name.lstrip("*"))
        n += 1
        if not os.path.exists(p) or hashlib.sha256(open(p, "rb").read()).hexdigest() != h:
            wrong += 1
            print("     MANIFEST mismatch:", name)
    return n, wrong


nm, wm = manifest()
bad = 1 if wm or nm == 0 else 0
print("%-4s %-19s %-45s %5s   every file matches MANIFEST.sha256 (%d files)" % ("OK" if not bad else "FAIL", ".",
      "sha256 of each listed file", "", nm), flush=True)
for d, args, rc_want, test, what in STEPS:
    t = time.time()
    p = subprocess.run([PY, "-I"] + args, cwd=os.path.join(HERE, d), capture_output=True, text=True)
    ok = p.returncode == rc_want and test(p.stdout, os.path.join(HERE, d))
    bad += not ok
    print("%-4s %-19s %-45s %5.1fs  %s" % ("OK" if ok else "FAIL", d, " ".join(args)[:45], time.time() - t, what),
          flush=True)
    if not ok:
        print("     rc %s; last output: %s" % (p.returncode, (p.stdout + p.stderr).strip()[-600:]))
print("ALL AS EXPECTED" if bad == 0 else "%d of %d steps did not match" % (bad, len(STEPS) + 1))
sys.exit(0 if bad == 0 else 1)
