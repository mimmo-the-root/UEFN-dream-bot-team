"""T-171: golden MCP safe set validates and replays offline; bad answers are caught."""
import json, os, subprocess, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(R, "tools"))
import mcp_golden as G
fails = []
def check(n, c):
    print(("PASS " if c else "FAIL ") + n)
    if not c: fails.append(n)
d = G.load()
check("golden.json validates", G.validate(d) == [])
check("about 30 recipes, each read-only", 28 <= len(d["recipes"]) <= 32 and all(r["safe"] == "read-only" for r in d["recipes"]))
check("each recipe names toolset and why", all(r["toolset"] and r["why"] for r in d["recipes"]))
p = subprocess.run([sys.executable, os.path.join(R, "tools", "mcp_golden.py"), "offline"], capture_output=True, text=True)
check("offline replay passes", p.returncode == 0 and "ok offline" in p.stdout)
r0 = d["recipes"][0]
check("wrong type is caught", G.judge(r0, "text") != "")
check("error key is caught", G.judge(r0, {"error": "x"}) != "")
check("good answer passes", G.judge(r0, []) == "")
sys.exit(1 if fails else 0)
