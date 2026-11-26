#!/usr/bin/env python3
"""T-152: Robustness card on the console home page.

Reader (hooks/robustness_card.py) turns plan/robustness.json into six rows
{key,label,value,target,state}; state is green, amber, red or unknown. Also checks
GET /api/robustness answers 200 on fixtures and the home page carries the card.
"""
import http.server
import importlib.util
import json
import os
import socketserver
import sys
import tempfile
import threading
import urllib.request

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
hooks = os.path.join(root, "project-template", "Claude", "hooks")
sys.path.insert(0, hooks)

fails = []


def check(name, ok):
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


import robustness_card as rc

KEYS = ["blocked_windows_per_day", "context_losses_per_package", "paid_token_share",
        "first_pass_acceptance_free", "weekly_pro_use", "owner_interventions_per_day"]

tmp = tempfile.mkdtemp(prefix="robcard_")
plan = os.path.join(tmp, "plan")
os.makedirs(plan)


def write(numbers):
    with open(os.path.join(plan, "robustness.json"), "w", encoding="utf-8") as f:
        json.dump({"numbers": numbers}, f)


def states():
    return {r["key"]: r["state"] for r in rc.build(plan)["rows"]}


# all four states on fixtures
write({"blocked_windows_per_day": 1.0,
       "context_losses_per_package": 0.5,
       "paid_token_share": 0.25,
       "first_pass_acceptance_free": "unknown",
       "weekly_pro_use": 0.9,
       "owner_interventions_per_day": 3})
card = rc.build(plan)
rows = {r["key"]: r for r in card["rows"]}
check("six rows in fixed order", [r["key"] for r in card["rows"]] == KEYS)
check("green", rows["blocked_windows_per_day"]["state"] == "green")
check("red when target 0 exceeded", rows["context_losses_per_package"]["state"] == "red")
check("amber near target", rows["paid_token_share"]["state"] == "amber")
check("unknown stays unknown", rows["first_pass_acceptance_free"]["state"] == "unknown")
check("red far above max", rows["weekly_pro_use"]["state"] == "red")
check("amber at 1.5x", rows["owner_interventions_per_day"]["state"] == "amber")
check("row has value and target", rows["paid_token_share"]["value"] == 0.25 and rows["paid_token_share"]["target"] == 0.2)
check("row has op and label", rows["paid_token_share"]["op"] == "max" and bool(rows["paid_token_share"]["label"]))

# min-type target
write({"first_pass_acceptance_free": 0.9})
check("min green", states()["first_pass_acceptance_free"] == "green")
write({"first_pass_acceptance_free": 0.7})
check("min amber", states()["first_pass_acceptance_free"] == "amber")
write({"first_pass_acceptance_free": 0.2})
check("min red", states()["first_pass_acceptance_free"] == "red")

# missing / broken file -> six unknown rows, never zero
os.remove(os.path.join(plan, "robustness.json"))
card = rc.build(plan)
check("missing file gives six unknown", len(card["rows"]) == 6 and all(r["state"] == "unknown" and r["value"] is None for r in card["rows"]))
check("missing file flagged", card["available"] is False)
with open(os.path.join(plan, "robustness.json"), "w") as f:
    f.write("{not json")
check("broken file gives six unknown", all(s == "unknown" for s in states().values()))
write({"paid_token_share": True, "weekly_pro_use": "abc"})
check("bool and text are unknown", states()["paid_token_share"] == "unknown" and states()["weekly_pro_use"] == "unknown")

# endpoint
write({"blocked_windows_per_day": 1.0, "paid_token_share": 0.0059})
os.environ["KIT_GLOBAL_SETTINGS"] = os.path.join(tmp, "global.json")
os.environ["CLAUDE_PROJECT_DIR"] = tmp
spec = importlib.util.spec_from_file_location("console_server", os.path.join(hooks, "agent-console-server.py"))
srv = importlib.util.module_from_spec(spec)
saved = sys.argv
sys.argv = ["x", "0"]
spec.loader.exec_module(srv)
sys.argv = saved
srv.PROJECT_DIR = tmp


class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True


httpd = S(("127.0.0.1", 0), srv.Handler)
base = "http://127.0.0.1:%d" % httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
try:
    with urllib.request.urlopen(base + "/api/robustness", timeout=5) as r:
        d = json.loads(r.read())
        check("endpoint 200", r.status == 200)
    check("endpoint six rows", len(d["rows"]) == 6)
    check("endpoint states", {x["key"]: x["state"] for x in d["rows"]}["paid_token_share"] == "green")
    with urllib.request.urlopen(base + "/", timeout=5) as r:
        page = r.read().decode("utf-8", "replace")
        check("home page 200", r.status == 200)
    check("home page has card", 'id="robustCard"' in page and "/api/robustness" in page)
finally:
    httpd.shutdown()

print("%d failed" % len(fails) if fails else "all passed")
sys.exit(1 if fails else 0)
