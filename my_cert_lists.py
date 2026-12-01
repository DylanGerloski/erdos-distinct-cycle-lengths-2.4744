"""Run my_cert.py, unchanged, on a certificate whose vertex labels are JSON lists (the Petersen graph's vertices are
2-subsets, written as lists). Lists cannot be dictionary keys, so each is made a tuple first; nothing else changes.

    python my_cert_lists.py CERT.json OUT.json"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import my_cert  # noqa: E402


def T(x):
    return tuple(x) if isinstance(x, list) else x


cert = json.load(open(sys.argv[1]))
for g in cert["graphs"].values():
    g["edges"] = [[T(a), T(b), x] for a, b, x in g["edges"]]
res = {"label": "TRIAGE", "result": my_cert.check(cert)}
json.dump(res, open(sys.argv[2], "w"), indent=1)
print(json.dumps(res)[:3000])
