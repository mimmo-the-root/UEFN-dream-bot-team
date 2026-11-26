import json
# ARGS is injected by tools/mcp_script.py as a dict. Live names/arguments checked against the open editor (T-178).
MAX = 15
async def ex(n, a): return (await execute_tool(n, json.dumps(a)))["returnValue"]
# Device classes whose name contains a filter. ARGS: filter (str).
async def run():
    devs = await ex("ValkyrieFortniteToolset.DeviceToolset.ListDeviceAssets", {"nameFilter": ARGS.get("filter", "")})
    return {"devices": devs[:MAX], "total": len(devs)}
