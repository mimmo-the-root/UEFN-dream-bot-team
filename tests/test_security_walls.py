import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import gate

ok = True
def check(name, cond):
    global ok
    print(("ok   " if cond else "FAIL ") + name)
    ok = ok and cond

def text(rel):
    return (ROOT / rel).read_text(encoding="utf-8", errors="replace")

check("python.exe -c rejected", gate.runnable('python.exe -c "print(1)"') is None)
check("node -e rejected", gate.runnable('node -e "1"') is None)
check("unsafe outputs rejected", not gate.safe_output("/tmp/x") and not gate.safe_output("..\\x") and not gate.safe_output("C:\\x"))
check("relative output allowed", gate.safe_output("out.txt"))

with tempfile.TemporaryDirectory() as d:
    st = os.path.join(d, "s.json")
    c = {"id": "T-X", "acceptance": "python -c pass", "outputs": ["../out.txt"], "tier": "T2", "inputs": []}
    v, detail = gate.gate(c, st, cwd=d)
    check("unsafe output blocked", v == "FAIL" and "unsafe output paths" in detail)
    check("no command ran", not os.path.exists(st) or json.load(open(st))["T-X"]["fails"] == 1)

publish = text("publish.ps1")
check("publish has no git add -A", "git add -A" not in publish)
check("publish stages explicit paths", "Run-Git add -- $p" in publish and "$allowed =" in publish)

reset = text("reset-lab.ps1")
check("reset verifies hashes", "Get-FileHash" in reset and "CheckHash $Zip" in reset and "SaveHash $FarmZip" in reset)
check("reset needs typed confirmation", "Type RESET " in reset and "$r -ne (\"RESET \" + $LabName)" in reset)
check("reset guards the mirror with hash, count and restore confirmation", "GuardRestore $Zip $src $Lab" in reset and "Nothing was mirrored." in reset and "Type RESTORE " in reset and "$r -ne (\"RESTORE \" + $LabName)" in reset and reset.index("GuardRestore $Zip $src $Lab") < reset.index("Robo $src $Lab @(\"/MIR\")"))

console = text("project-template/Claude/hooks/agent-console-server.py")
check("python CORS scoped", '"Access-Control-Allow-Origin", "*"' not in console and "def cors_origin" in console)
check("quit requires action", "X-Router-Action" in console and "forbidden origin" in console)
ps1 = text("project-template/Claude/hooks/agent-console-server.ps1")
check("powershell CORS scoped", '"Access-Control-Allow-Origin", "*"' not in ps1 and "$allowed -contains $origin" in ps1)
fab = text("user-level-hooks/fab_lab.py")
check("quit caller sends headers", '"X-Router-Action": "1"' in fab and '"Origin": "http://127.0.0.1:%d" % port' in fab)

spec = importlib.util.spec_from_file_location("console_server", str(ROOT / "project-template" / "Claude" / "hooks" / "agent-console-server.py"))
srv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(srv)
check("own origin reflected", srv.cors_origin("http://127.0.0.1:8765", 8765) == "http://127.0.0.1:8765")
check("foreign origin not reflected", srv.cors_origin("https://example.test", 8765) is None)
sys.exit(0 if ok else 1)
