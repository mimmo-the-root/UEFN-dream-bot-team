import json
# ARGS is injected by tools/mcp_script.py as a dict.
MAX = 15
def ex(n, a): return execute_tool(n, json.dumps(a))["returnValue"]
# Info of one widget class. ARGS: widget_class (str, a class path).
def run():
    info = ex("UMGToolSet.UMGToolSet.GetWidgetClassInfo", {"widgetClass": {"refPath": ARGS.get("widget_class", "/Script/UMG.Overlay")}})
    if isinstance(info, dict):
        keys = list(info)[:MAX]
        return {"keys": keys, "info": {k: info[k] for k in keys}, "more": max(0, len(info) - MAX)}
    return {"info": info}
