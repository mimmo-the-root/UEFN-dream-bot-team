import json
# ARGS is injected by tools/mcp_script.py as a dict. Live names/arguments checked against the open editor (T-178).
MAX = 15
async def ex(n, a): return (await execute_tool(n, json.dumps(a)))["returnValue"]
# Which of many asset paths exist, in one call. ARGS: paths (list of str).
async def run():
    paths = ARGS.get("paths", [])
    out = {}
    for p in paths[:MAX]:
        out[p] = await ex("EditorToolset.AssetToolset.Exists", {"path": p})
    return {"exists": out, "more": max(0, len(paths) - MAX)}
