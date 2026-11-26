import json
# ARGS is injected by tools/mcp_script.py as a dict. Live names/arguments checked against the open editor (T-178).
MAX = 15
async def ex(n, a): return (await execute_tool(n, json.dumps(a)))["returnValue"]
# Label, tags and transform of actors found by name. ARGS: name (str).
async def run():
    found = await ex("EditorToolset.LevelToolset.FindActors", {"collisionChannels": [], "name": ARGS.get("name", "")})
    rows = []
    for a in found[:MAX]:
        ref = {"actor": {"refPath": a if isinstance(a, str) else (a.get("actorPath") or a.get("refPath", ""))}}
        rows.append({"label": await ex("EditorToolset.ActorToolset.GetLabel", ref),
                     "tags": await ex("EditorToolset.ActorToolset.GetTags", ref),
                     "at": await ex("EditorToolset.ActorToolset.GetActorTransform", ref)})
    return {"actors": rows, "more": max(0, len(found) - MAX)}
