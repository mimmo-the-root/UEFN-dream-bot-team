import json
# ARGS is injected by tools/mcp_script.py as a dict.
MAX = 15
def ex(n, a): return execute_tool(n, json.dumps(a))["returnValue"]
# Verse files under a path. ARGS: path (str), recursive (bool, default true).
def run():
    files = ex("ValkyrieToolset.VerseToolset.ListFiles", {"path": ARGS.get("path", ""), "bRecursive": ARGS.get("recursive", True)})
    return {"files": files[:MAX], "total": len(files)}
