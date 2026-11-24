#!/usr/bin/env python3
"""Tests for tools/gate.py on temp files with fake commands."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import gate

ok = True
def check(name, cond):
    global ok
    print(("ok   " if cond else "FAIL ") + name)
    ok = ok and cond

PY = '"%s"' % sys.executable
with tempfile.TemporaryDirectory() as d:
    ok_script = os.path.join(d, "ok.py")
    fail_script = os.path.join(d, "fail.py")
    with open(ok_script, "w", encoding="utf-8") as f:
        f.write("raise SystemExit(0)\n")
    with open(fail_script, "w", encoding="utf-8") as f:
        f.write("raise SystemExit(1)\n")
    ok_cmd = "%s \"%s\"" % (sys.executable, ok_script)
    fail_cmd = "%s \"%s\"" % (sys.executable, fail_script)
    plan = {"items": [
        {"id": "T-1", "command": ok_cmd},
        {"id": "T-2", "command": fail_cmd, "tier": "T1", "outputs": ["o.txt"]},
        {"id": "T-3", "command": "rm -rf /tmp/never"},
        {"id": "T-4", "command": fail_cmd},
    ]}
    cs = gate.build_contracts(plan)
    check("contract fields", set(cs[0]) == {"id", "inputs", "outputs", "acceptance", "tier"} and cs[0]["tier"] == "T2" and cs[1]["tier"] == "T1")
    st = os.path.join(d, "s.json")
    check("pass", gate.gate(cs[0], st, cwd=d)[0] == "PASS")
    check("dry-run prints only", gate.gate(cs[1], st, dry_run=True, cwd=d)[0] == "DRY-RUN" and not os.path.exists(st))
    v, first = gate.gate(cs[1], st, cwd=d)
    check("fail reports feedback", v == "FAIL" and all(x in first for x in ("EXPECTED:", "SAW:", "DEAD ENDS:")))
    v, repeated = gate.gate(cs[1], st, cwd=d)
    check("same result twice blocks", v == "BLOCKED" and "repeated" in repeated)
    check("blocked stays blocked", gate.gate(cs[1], st, cwd=d)[0] == "BLOCKED")
    check("counter in file", json.load(open(st))["T-2"]["fails"] == 3)
    check("disallowed command fails", gate.gate(cs[2], st, cwd=d)[0] == "FAIL")
    check("different result first fail", gate.gate(cs[3], st, cwd=d)[0] == "FAIL")
    cs[3]["acceptance"] = "rm -rf /tmp/never"
    check("different result second fail", gate.gate(cs[3], st, cwd=d)[0] == "FAIL")
    cs[3]["acceptance"] = "rm -rf /tmp/never-again"
    check("different result escalates at the third failure", gate.gate(cs[3], st, cwd=d)[0] == "BLOCKED")
    open(os.path.join(d, "o.txt"), "w").close()
    cs[1]["id"] = "T-9"
    cs[1]["acceptance"] = ok_cmd
    check("missing output then present", gate.gate(dict(cs[1], outputs=["nope"]), st, cwd=d)[0] == "FAIL"
          and gate.gate(cs[1], st, cwd=d)[0] == "PASS")
sys.exit(0 if ok else 1)
