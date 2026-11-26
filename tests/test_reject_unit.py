#!/usr/bin/env python3
"""T-192: a rejection returns the unit (five fields), never the batch. Temp dirs only."""
import json, os, subprocess, sys, tempfile
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import gate

ok = True
def check(name, cond):
    global ok
    print(("ok   " if cond else "FAIL ") + name)
    ok = ok and cond

FIELDS = ("UNIT", "VERDICT", "REASON", "EVIDENCE", "SCOPE")
with tempfile.TemporaryDirectory() as d:
    for n, code in (("ok.py", 0), ("bad.py", 1)):
        with open(os.path.join(d, n), "w") as f:
            f.write("raise SystemExit(%d)\n" % code)
    plan = {"items": [{"id": "S-%d" % i, "command": "python %s" % ("bad.py" if i == 3 else "ok.py")} for i in range(1, 5)]}
    st = os.path.join(d, "s.json")
    rej = gate.check_batch(gate.build_contracts(plan), st, cwd=d)
    check("4 slices, 1 failing returns exactly 1", len(rej) == 1 and rej[0]["UNIT"] == "S-3")
    check("five fields present", all(rej[0].get(k) for k in FIELDS))
    check("scope says this unit only", rej[0]["SCOPE"] == "fix S-3 only")
    check("accepted units absent", not any(r["UNIT"] in ("S-1", "S-2", "S-4") for r in rej))
    for _ in range(2):
        rej = gate.check_batch(gate.build_contracts(plan), st, cwd=d)
    check("three failures: plan problem to planner", rej[0]["VERDICT"] == "BLOCKED" and "planner" in rej[0]["SCOPE"])
    pj = os.path.join(d, "plan.json")
    json.dump(plan, open(pj, "w"))
    st2 = os.path.join(d, "s2.json")
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "gate.py"), "check", "--plan", pj, "--task", "S-3",
                        "--state", st2, "--cwd", d], capture_output=True, text=True)
    check("cli prints the five fields", all(k + ":" in r.stdout for k in FIELDS))
    # auditor
    plan2 = {"items": [{"id": "T-1", "title": "a"}, {"id": "T-2", "title": "b"}]}
    q = {"queue": [{"id": "T-1", "wave": 1}], "max_parallel": 3}
    json.dump(plan2, open(pj, "w")); qp = os.path.join(d, "q.json"); json.dump(q, open(qp, "w"))
    res = os.path.join(d, "r.json")
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "auditor.py"), "--plan", pj, "--queue", qp, "--result", res],
                       capture_output=True, text=True)
    rj = json.load(open(res))
    check("auditor reject carries five fields for T-2 only", r.returncode == 1 and len(rj["rejects"]) == 1
          and rj["rejects"][0]["UNIT"] == "T-2" and all(rj["rejects"][0].get(k) for k in FIELDS))
sys.exit(0 if ok else 1)
