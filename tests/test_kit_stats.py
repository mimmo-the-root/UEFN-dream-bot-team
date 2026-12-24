"""The README badges read docs/kit-stats.json: it must match the repo (run tools/build_kit_stats.py if not)."""
import json, os, re, subprocess, sys
root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
r = subprocess.run([sys.executable, os.path.join(root, "tools", "build_kit_stats.py"), "--check"], capture_output=True, text=True)
print(("PASS " if r.returncode == 0 else "FAIL ") + "docs/kit-stats.json matches the repo: " + r.stdout.strip())
def rd(*p): return open(os.path.join(root, *p), encoding="utf-8").read()
bad = []
stats = json.loads(rd("docs", "kit-stats.json"))
said = re.search(r"109 toolsets and (\d+) tools", rd("README.md"))   # the number the README states for the current UEFN
if not said or int(said.group(1)) != stats["mcp_tools"]:
    bad.append("mcp_tools %s, README says %s" % (stats["mcp_tools"], said and said.group(1)))
if stats["agents"] != len([f for f in os.listdir(os.path.join(root, "user-level-agents")) if f.endswith(".md")]):
    bad.append("agents %s is not the number of agent files" % stats["agents"])
page = rd("project-template", "Claude", "hooks", "agent-console.html")
if re.search(r"(?i)(thirty-\w+|\b\d+) agents\. one chief", page) or 'id="hdrAgents"' not in page or 'd.agents' not in page:
    bad.append("the console header does not take its agent count from /kit-numbers")
print(("PASS " if not bad else "FAIL ") + "tool and agent counts shown are the real ones" + ("" if not bad else ": " + "; ".join(bad)))
sys.exit(1 if r.returncode or bad else 0)
