import json
# ARGS is injected by tools/mcp_script.py as a dict.
MAX = 15
def ex(n, a): return execute_tool(n, json.dumps(a))["returnValue"]
# Label, tags and transform of actors found by name. ARGS: name (str).
def run():
    found = ex("editor_toolset.toolsets.scene.SceneTools.find_actors", {"collision_channels": [], "name": ARGS.get("name", "")})
    rows = []
    for a in found[:MAX]:
        ref = {"actor": {"refPath": a if isinstance(a, str) else a.get("refPath", "")}}
        rows.append({"label": ex("editor_toolset.toolsets.actor.ActorTools.get_label", ref),
                     "tags": ex("editor_toolset.toolsets.actor.ActorTools.get_tags", ref),
                     "at": ex("editor_toolset.toolsets.actor.ActorTools.get_actor_transform", ref)})
    return {"actors": rows, "more": max(0, len(found) - MAX)}
