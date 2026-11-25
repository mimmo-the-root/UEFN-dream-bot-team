import json
# ARGS is injected by tools/mcp_script.py as a dict.
MAX = 15
def ex(n, a): return execute_tool(n, json.dumps(a))["returnValue"]
# Which of many asset paths exist, in one call. ARGS: paths (list of str).
def run():
    paths = ARGS.get("paths", [])
    out = {}
    for p in paths[:MAX]:
        out[p] = ex("editor_toolset.toolsets.asset.AssetTools.exists", {"path": p})
    return {"exists": out, "more": max(0, len(paths) - MAX)}
