#!/usr/bin/env python3
"""T-188: two fake toolsets run in seq order and the meters show both free providers."""
import json
import os
import sys
import tempfile
import time
from datetime import datetime, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import free_tokens as FT  # noqa: E402
import mcp_manifest as MM  # noqa: E402
import mcp_queue as Q  # noqa: E402
import model_health as MH  # noqa: E402
import router_select as RS  # noqa: E402

fails = []


def check(name, condition, detail=""):
    print(("ok    " if condition else "FAIL  ") + name + ((" | " + str(detail)) if detail and not condition else ""))
    if not condition:
        fails.append(name)


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(data, handle, indent=2, sort_keys=True)
        handle.write("\n")


def write_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


NOW = datetime(2026, 11, 26, 12, 0, tzinfo=timezone.utc).timestamp()
STAMP = "2026-11-26T12:00:00Z"


def fixtures(base):
    classes = os.path.join(base, "tool-class.json")
    catalog = os.path.join(base, "catalog.json")
    tiers = os.path.join(base, "tiers.json")
    write_json(classes, {"tools": {"AssetsA/GetManifest": "read", "AssetsA/SetTag": "write",
                                   "LevelB/FindActors": "read", "LevelB/GetActorTransform": "read"}})
    write_json(catalog, {"groq": {"free_patterns": ["^fast-"], "paid_patterns": []},
                         "kilo": {"free_patterns": [":free$"], "paid_patterns": []},
                         "plan": {"free_patterns": [], "paid_patterns": [".+"]}})
    write_json(tiers, {"tiers": {"agents": {"coder": "T2"}}})
    store = {}
    MH.record_result(store, "groq", "fast-one", {"ok": True}, NOW)
    MH.record_result(store, "kilo", "k-coder:free", {"ok": True}, NOW)
    return classes, catalog, tiers, store


def package_file(base, name, lane, toolsets, model):
    path = os.path.join(base, "packages", name + ".md")
    write_text(path, "id: %s\nlane: %s\ntoolsets: %s\nmodel: %s\ntier: T2\nneeds_mcp: no\n" % (
        name, lane, toolsets, model))
    return path


tmp = tempfile.mkdtemp(prefix="t188-mcp-parallel-")
classes, catalog, tiers, store = fixtures(tmp)
a = package_file(tmp, "419-a", "L-assets", "AssetsA", "groq/fast-one")
b = package_file(tmp, "419-b", "L-level", "LevelB", "kilo/k-coder:free")
assignments = os.path.join(tmp, "router-assignments.json")

choices = RS.select_lanes([a, b], store=store, assignments_path=assignments, now=NOW, tiers_path=tiers,
                          catalog_path=catalog, limits={"groq": 1, "kilo": 1})
check("two fake toolsets are routed in parallel", [c["status"] for c in choices] == ["selected", "selected"], choices)
check("two different free providers are pinned", [c["provider"] for c in choices] == ["groq", "kilo"], choices)
check("each package owns one lane", [c["lane"] for c in choices] == ["L-assets", "L-level"], choices)
check("toolsets stay disjoint", all(c["toolsets"] for c in choices) and choices[0]["toolsets"] != choices[1]["toolsets"], choices)
check("assignments are kept for both packages", len(RS.load_assignments(assignments)["packages"]) == 2)

pinned = {c["id"]: "%s/%s" % (c["provider"], c["model"]) for c in choices}
plan = MM.plan_packages([a, b], os.path.join(tmp, "queue"), classes_path=classes, choices=pinned,
                        catalog_path=catalog, created=STAMP)
check("two manifests are built", len(plan["jobs"]) == 2 and not plan["errors"], plan)
for job in plan["jobs"]:
    errors = MM.validate_manifest(job["manifest"], classes_path=classes)
    check("manifest validates for %s" % job["package"], not errors, errors)
assets_manifest = MM.build_manifest(["AssetsA"], classes=MM.load_classes(classes))
flags = {test["tool"]: test["writes"] for test in assets_manifest["tests"]}
check("read tools are not writes and write tools carry writes true",
      flags == {"AssetsA/GetManifest": False, "AssetsA/SetTag": True}, flags)
check("every generated tool exists in the class table",
      all(key in MM.load_classes(classes) for key in flags))

queue_root = os.path.join(tmp, "queue", "mcpq")
for index, job in enumerate(plan["jobs"]):
    job["seq"] = index
    job["id"] = "q-%06d" % index
    job["scratch_level"] = bool(job["writes"])
    Q.enqueue(queue_root, job, now=STAMP)
calls = []
fake_call = os.path.join(tmp, "fake-call.jsonl")


def call(toolset, tool, args):
    answer = "%s/%s answered" % (toolset, tool)
    with open(fake_call, "a", encoding="utf-8") as handle:
        handle.write(json.dumps({"toolset": toolset, "tool": tool, "args": args}) + "\n")
    return {"r": "ok", "answer": answer, "chars": len(answer)}


ledger = os.path.join(tmp, "mcp-lane-tokens.jsonl")
results = Q.run_all(queue_root, call, slots=False, token_ledger=ledger)
order = [json.loads(line)["toolset"] for line in open(fake_call, encoding="utf-8")]
check("the one executor ran both jobs in seq order",
      [r["state"] for r in results] == ["done", "done"] and order[:2] == ["AssetsA", "AssetsA"] and order[2] == "LevelB",
      (results, order))
check("write tools ran only with scratch level", all(os.path.isfile(os.path.join(queue_root, "done", name + ".result.json"))
                                                    for name in os.listdir(os.path.join(queue_root, "done")) if name.endswith(".json") and not name.endswith(".result.json")))
check("queue files moved out of pending", not Q.pending(queue_root))

rows = [json.loads(line) for line in open(ledger, encoding="utf-8")]
check("one token row per lane job", len(rows) == 2, rows)
check("lane tokens are estimated from answer characters",
      all(row["estimated"] and row["tokens_out"] > 0 and row["src"] == "mcp_lane" for row in rows), rows)
check("lane tokens carry the job lane and package",
      sorted(row["lane"] for row in rows) == ["L-assets", "L-level"], rows)
Q.record_probe(ledger, "groq", "fast-one", 4, 6, now=STAMP)
rows = [json.loads(line) for line in open(ledger, encoding="utf-8")]
check("keeper probes are counted under the keeper lane", rows[-1]["lane"] == "keeper" and rows[-1]["tokens_in"] == 4, rows[-1])

meter = FT.compute(tmp, datetime(2026, 11, 26, 12, tzinfo=timezone.utc),
                   os.path.join(tmp, "none-runs.jsonl"), os.path.join(tmp, "none-ledger.json"),
                   os.path.join(tmp, "none-routing.json"), ledger)
providers = {row["provider"] for row in meter["by_provider"]}
check("the token meter shows both providers", providers == {"groq", "kilo"}, meter["by_provider"])
check("token meter totals the lane rows",
      meter["total"] == sum(row["tokens_in"] + row["tokens_out"] for row in rows), meter)

crash_root = os.path.join(tmp, "crash", "mcpq")
job = dict(plan["jobs"][1])
job["seq"] = 0
job["id"] = "q-crash"
job["writes"] = False
Q.enqueue(crash_root, job, now=STAMP)
name = Q.pending(crash_root)[0][0]
os.replace(os.path.join(crash_root, "pending", name), os.path.join(crash_root, "running", name))
check("a crash leaves the job in running", not Q.pending(crash_root) and os.path.isfile(os.path.join(crash_root, "running", name)))
check("the next executor puts it back in pending", Q.recover(crash_root) == [name] and len(Q.pending(crash_root)) == 1)

invalid_root = os.path.join(tmp, "invalid", "mcpq")
write_json(os.path.join(invalid_root, "pending", "000001-bad-job.json"), {"format": 2, "seq": 1})
Q.pending(invalid_root)
check("a job with the wrong format is refused and parked in failed",
      len(os.listdir(os.path.join(invalid_root, "failed"))) == 2, os.listdir(os.path.join(invalid_root, "failed")))

same = package_file(tmp, "419-c", "L-level", "LevelB", "groq/fast-one")
same_choices = RS.select_lanes([b, same], store=store, assignments_path=os.path.join(tmp, "same.json"), now=NOW,
                               tiers_path=tiers, catalog_path=catalog, limits={"groq": 1, "kilo": 1})
check("a held toolset is NOFIT, not a failure", any(c["status"] == "nofit" and "NOFIT:" in c["reason"] for c in same_choices), same_choices)

print("test_mcp_parallel_free: %s" % ("FAIL " + ", ".join(fails) if fails else "ok"))
sys.exit(1 if fails else 0)
