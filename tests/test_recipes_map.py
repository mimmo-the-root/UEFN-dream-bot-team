"""MCP-1B: recipes hooked to the gateway map: found by toolset_name + tool_name, compared with the schema, renamed or listed to replay.
No HTTP and no editor: a stub client, a fake map and temporary folders. Proves nothing is called except describe_tools and nothing is marked proven."""
import os, sys, json, tempfile, shutil
root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(root, "project-template", "Claude", "hooks"))
import recipes_map as rm, recipes_status as rs  # noqa: E402
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))

MAP = {  # saved map: key -> entry (a = access after the server's accessMode and the contrast rule, c = contrast)
    "Mod.Alpha/GetThing": {"a": "read", "m": "read"},
    "Mod.Alpha/SetThing": {"a": "write", "m": "write"},
    "Mod.Alpha/LoadIt": {"a": "write", "m": "read", "c": 1},
    "New.Beta/DoRun": {"a": "execute", "m": "execute"},
    "Two.One/Make": {"a": "write", "m": "write"},
    "Two.Two/Make": {"a": "write", "m": "write"},
    "Other.Place/Moved": {"a": "write", "m": "write"},
    "Mod.Alpha/Dup": {"a": "write", "m": "write"},
}
SCH = {"Mod.Alpha/GetThing": ["instance", "properties"], "Mod.Alpha/SetThing": ["instance", "values"], "Mod.Alpha/LoadIt": ["path"],
       "New.Beta/DoRun": ["x"], "Two.One/Make": ["a"], "Two.Two/Make": ["b"], "Other.Place/Moved": ["q"], "Mod.Alpha/Dup": ["z"]}
schemas = {k: {"props": v, "required": [], "mode": MAP[k]["m"]} for k, v in SCH.items()}
TABLE = {"old_tools.Thing/set_it": "Mod/SetThing"}
R = lambda **a: {"args": a, "status": "proven", "writes": True}
recipes = {
    "Mod.Alpha/GetThing": R(instance=1, properties=2),                  # same name, same arguments        -> unchanged
    "Mod/SetThing": R(instance=1, values=2),                            # flat module name                 -> renamed
    "old_tools.Thing/set_it": R(instance=1, values=2),                  # names table                      -> renamed
    "Mod/LoadIt#v2": R(path=1),                                         # renamed, keeps its variant mark  -> renamed, contrast
    "Mod.Alpha/SetThing#other": R(instance=1, valuez=2),                # argument no longer there         -> args_changed
    "Old.Space/Moved": R(q=1),                                          # other toolset, unique signature  -> renamed by signature
    "Old.Space/Vanished": R(w=1),                                       # nothing like it                  -> gone
    "Two/Make": R(a=1),                                             # two candidates, signature picks  -> renamed
    "Two/Make#nofit": R(zzz=1),                                       # two candidates fit nothing       -> ambiguous
    "recipe/note of many steps": {"args": {}},                          # a note: not a tool call
    "New/DoRun": R(x=1),
}
rows = {r["key"]: r for r in rm.classify(recipes, MAP, schemas, TABLE)}
ok("recipe/note of many steps" not in rows, "a multi-step note is not matched")
ok(rows["Mod.Alpha/GetThing"]["state"] == "unchanged", "same toolset_name/tool_name and arguments = unchanged")
ok(rows["Mod/SetThing"]["state"] == "renamed" and rows["Mod/SetThing"]["new_key"] == "Mod.Alpha/SetThing", "a module-only toolset becomes Module.Class")
ok(rows["old_tools.Thing/set_it"]["new_key"] == "Mod.Alpha/SetThing", "the shipped names table gives the new name")
ok(rows["Mod/LoadIt#v2"]["new_key"] == "Mod.Alpha/LoadIt#v2" and rows["Mod/LoadIt#v2"]["contrast"] is True, "the variant mark survives; a name/server contrast is reported")
ok(rows["Mod.Alpha/SetThing#other"]["state"] == "args_changed" and rows["Mod.Alpha/SetThing#other"]["missing"] == ["valuez"], "an argument the tool no longer has = args_changed, named")
ok(rows["Old.Space/Moved"]["new_key"] == "Other.Place/Moved" and rows["Old.Space/Moved"]["state"] == "renamed", "same tool name elsewhere: accepted by signature")
ok(rows["Old.Space/Vanished"]["state"] == "gone" and rows["Old.Space/Vanished"]["new_key"] is None, "no tool = gone")
ok(rows["Two/Make"]["new_key"] in ("Two.One/Make",) and rows["Two/Make"]["state"] == "renamed", "two candidates: the one that takes every argument wins")
ok(rows["Two/Make#nofit"]["state"] == "ambiguous", "candidates that fit nothing are ambiguous, not guessed")
cnt = rm.counts(list(rows.values()))
ok(cnt["recipes"] == 10 and cnt["unchanged"] + cnt["renamed"] + cnt["args_changed"] + cnt["gone"] + cnt["ambiguous"] == 10, "every recipe falls in exactly one state")
ok(cnt["mode"].get("execute") == 1 and cnt["write_or_execute_or_contrast"] >= 4 and cnt["contrast"] == 1, "counts of write/execute/contrast recipes")

# renames: new keys, order and content kept, status untouched, collisions left alone
before = json.loads(json.dumps(recipes))
new, n, coll = rm.apply_renames(recipes, list(rows.values()))
ok("Mod.Alpha/SetThing" in new and "Mod/SetThing" not in new, "the renamed recipe has the new key")
ok(sorted(v.get("status", "") for v in new.values()) == sorted(v.get("status", "") for k, v in before.items() if k != "Old.Space/Vanished"), "no status changed and nothing was marked proven")
ok(recipes == before, "the input is not edited in place")
ok("Old.Space/Vanished" not in new and "Two/Make#nofit" in new, "a gone tool leaves the recipes; an ambiguous one stays")
ok(any(o == "old_tools.Thing/set_it" for o, _ in coll), "a second recipe for the same new key is a collision and keeps its old key")

# only describe_tools is ever called
class Stub:
    def __init__(self): self.calls = []
    def call(self, name, args):
        self.calls.append(name)
        return json.dumps({"tools": {n: {"inputSchema": {"properties": {p: {} for p in SCH[k]}}, "annotations": {"accessMode": MAP[k]["m"]}} for n in args["tool_names"] for k in MAP if rm.dotted(k) == n}, "errors": {}})
c = Stub(); got, miss = rm.fetch_schemas(c, ["Mod.Alpha/GetThing", "New.Beta/DoRun"])
ok(miss == [] and set(c.calls) == {"describe_tools"} and set(got) == {"Mod.Alpha/GetThing", "New.Beta/DoRun"} and got["New.Beta/DoRun"]["mode"] == "execute", "schemas come from describe_tools only, for the tools asked")

# logs: the to-replay file, and the console reads it (replay list) without touching the ledger
d = tempfile.mkdtemp()
listed = rm.write_logs(d, list(rows.values()), cnt, True)
md = open(os.path.join(d, "recipes-to-replay.md"), encoding="utf-8").read()
ok(listed == cnt["args_changed"] + cnt["ambiguous"] and cnt["removed"] == cnt["gone"] and "Old.Space/Vanished" in md and "valuez" in md and "Two/Make#nofit" in md, "the to-replay file lists arguments changed and ambiguous; removed ones are named apart")
rj = json.load(open(os.path.join(d, "recipes-replay.json"), encoding="utf-8"))
ok(set(rj["entries"]) >= {"Mod.Alpha/SetThing#other", "Two/Make#nofit"} and "Old.Space/Vanished" not in rj["entries"], "the machine list is keyed by the recipe keys")
rp = os.path.join(d, "recipes.json"); json.dump(new, open(rp, "w", encoding="utf-8"))
led = os.path.join(d, "explore-ledger.jsonl"); open(led, "w").write("")
pr = rs.progress(ledger=led, recipes_path=rp)
ok(pr.get("mapped", {}).get("removed") == cnt["removed"] and pr["replay"] == 0, "the console carries the numbers; a changed tool is not marked as not working without a failed call")
ok(open(led).read() == "", "the ledger (registry of proven calls) was not touched")
# backup helper
b = rm.backup([rp, led, os.path.join(d, "missing.json")], os.path.join(d, "bk"))
ok(sorted(b) == ["explore-ledger.jsonl", "recipes.json"], "backup copies what exists")
# a batch that keeps failing is reported, never guessed; one that fails once is asked again
class Flaky(Stub):
    def __init__(self, fail): super().__init__(); self.fail = fail
    def start(self): pass
    def call(self, name, args):
        if self.fail > 0:
            self.fail -= 1; raise ConnectionResetError("reset")
        return super().call(name, args)
rm.time.sleep = lambda s: None
g, m = rm.fetch_schemas(Flaky(1), ["Mod.Alpha/GetThing"]); ok(not m and "Mod.Alpha/GetThing" in g, "a batch that fails once is asked again")
g, m = rm.fetch_schemas(Flaky(9), ["Mod.Alpha/GetThing"]); ok(m == ["Mod.Alpha/GetThing"] and not g, "a batch that keeps failing is reported as missing")
print("ALL PASS")
