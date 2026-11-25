import json
# ARGS is injected by tools/mcp_script.py as a dict. Live names/arguments checked against the open editor (T-178).
MAX = 15
async def ex(n, a): return (await execute_tool(n, json.dumps(a)))["returnValue"]
# Info of one widget class. ARGS: widget_class (str, a class path).
async def run():
    info = await ex("UMGToolSet.UMGToolSet.GetWidgetClassInfo", {"widgetClass": {"refPath": ARGS.get("widget_class", "/Script/UMG.Overlay")}})
    if isinstance(info, dict):
        keys = list(info)[:MAX]
        return {"keys": keys, "info": {k: info[k] for k in keys}, "more": max(0, len(info) - MAX)}
    return {"info": info}
