import json
# ARGS is injected by tools/mcp_script.py as a dict. Live names/arguments checked against the open editor (T-178).
MAX = 15
async def ex(n, a): return (await execute_tool(n, json.dumps(a)))["returnValue"]
# Verse files under a path. ARGS: path (str), recursive (bool, default true).
async def run():
    files = await ex("VerseToolset.VerseToolset.ListFiles", {"path": ARGS.get("path", ""), "bRecursive": ARGS.get("recursive", True)})
    return {"files": files[:MAX], "total": len(files)}
