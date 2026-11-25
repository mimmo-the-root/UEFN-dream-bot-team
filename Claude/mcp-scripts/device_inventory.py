import json
# ARGS is injected by tools/mcp_script.py as a dict.
MAX = 15
def ex(n, a): return execute_tool(n, json.dumps(a))["returnValue"]
# Device classes whose name contains a filter. ARGS: filter (str).
def run():
    devs = ex("ValkyrieToolset.DeviceToolset.ListDeviceAssets", {"nameFilter": ARGS.get("filter", "")})
    return {"devices": devs[:MAX], "total": len(devs)}
