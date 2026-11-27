"""T-084/T-293: cod.cmd has the paid/mixed/free starts and passes the mode to session-settings; docs/START-COD.md lists them."""
import os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
bad = 0


def ok(c, m):
    global bad
    print(("PASS " if c else "FAIL ") + m)
    bad += 0 if c else 1


cmd = open(os.path.join(ROOT, "user-level-hooks", "cod.cmd"), encoding="utf-8").read()
for f in ("--paid", "--mixed", "--free"):
    ok('"%~1"=="' + f + '"' in cmd and "set MODE=" + f[2:] in cmd, "cod.cmd has " + f)
ok("session-settings %MODE%" in cmd, "cod.cmd passes the mode to session-settings")
for f in ("--auto", "--plan", "--safe", "--hybrid"):
    ok('"%~1"=="' + f + '"' not in cmd, "cod.cmd has no " + f)
doc = open(os.path.join(ROOT, "docs", "START-COD.md"), encoding="utf-8").read()
for c in ("cod.cmd", "cod.cmd --paid", "cod.cmd --mixed", "cod.cmd --free"):
    ok("`" + c + "`" in doc, "START-COD.md lists " + c)
sys.exit(1 if bad else 0)
