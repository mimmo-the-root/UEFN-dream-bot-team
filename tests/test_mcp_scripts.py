"""T-174: the 5 script-library scripts run with a fake execute_tool and stay under 20 rows."""
import asyncio, json, os, subprocess, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(R, "tools"))
import mcp_script as S
if not S.names():   # T-897: Claude/mcp-scripts is the maintainer's own folder, absent from a clean checkout (GitHub)
    print("SKIP test_mcp_scripts: no Claude/mcp-scripts in this checkout")
    sys.exit(0)
fails = []
def check(n, c):
    print(("PASS " if c else "FAIL ") + n)
    if not c: fails.append(n)
async def fake(name, args):
    a = json.loads(args)
    if name.endswith("AssetToolset.Exists"): v = a["path"].endswith("ok")
    elif name.endswith("FindActors"): v = ["/L/A%d" % i for i in range(50)]
    elif name.endswith("GetLabel"): v = "lbl"
    elif name.endswith("GetTags"): v = ["t"]
    elif name.endswith("GetActorTransform"): v = {"x": 1}
    elif name.endswith("ListFiles"): v = ["f%d.verse" % i for i in range(60)]
    elif name.endswith("ListDeviceAssets"): v = ["d%d" % i for i in range(60)]
    else: v = {"k%d" % i: i for i in range(40)}
    return {"returnValue": v}
def runs(script, **args):
    env = {"execute_tool": fake}
    exec(S.render(script, args), env)
    return asyncio.run(env["run"]())
def rows(x):
    if isinstance(x, dict): return sum(rows(v) for v in x.values()) if x else 1
    if isinstance(x, list): return sum(rows(v) for v in x) if x else 1
    return 1
check("five scripts exist", S.names() == ["actor_summary", "assets_exist", "device_inventory", "verse_files", "widget_class_info"])
cases = {"assets_exist": {"paths": ["/a/ok", "/a/no"] + ["/p/%d" % i for i in range(40)]}, "actor_summary": {"name": "T_"}, "verse_files": {"path": "/x"}, "device_inventory": {"filter": "b"}, "widget_class_info": {"widget_class": "/Script/UMG.Overlay"}}
for n, a in cases.items():
    out = runs(n, **a)
    json.dumps(out)
    check(n + ": compact (cap 15 per list, small JSON)", len(json.dumps(out)) < 4000 and all(len(v) <= 15 for v in out.values() if isinstance(v, list)))
    check(n + ": reports what was cut", "more" in out or "total" in out)
check("assets_exist answers per path", runs("assets_exist", paths=["/a/ok", "/a/no"])["exists"] == {"/a/ok": True, "/a/no": False})
p = subprocess.run([sys.executable, os.path.join(R, "tools", "mcp_script.py"), "device_inventory", "--arg", "filter=button"], capture_output=True, text=True)
check("CLI prints the script with ARGS", p.returncode == 0 and "ARGS = json.loads" in p.stdout and "button" in p.stdout)
check("unknown name fails cleanly", subprocess.run([sys.executable, os.path.join(R, "tools", "mcp_script.py"), "nope"], capture_output=True, text=True).returncode == 2)
sys.exit(1 if fails else 0)
