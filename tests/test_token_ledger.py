#!/usr/bin/env python3
"""Tests for the server-side token ledger (T-105) in agent-console-server.py: pure functions, no network."""
import importlib.util
import os
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC = importlib.util.spec_from_file_location("console_server", os.path.join(ROOT, "project-template", "Claude", "hooks", "agent-console-server.py"))
srv = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(srv)


def state(paid_in, paid_out, free_in, free_out):
    return {"models": [
        {"provider": "claude-plan", "model": "opus", "input": paid_in, "output": paid_out, "requests": 1},
        {"provider": "groq", "model": "llama", "input": free_in, "output": free_out, "requests": 1},
    ]}


# delta computation + paid/free split
prev = srv.ledger_totals(state(100, 10, 50, 5)["models"])
cur = srv.ledger_totals(state(160, 20, 80, 9)["models"])
assert srv.ledger_deltas(prev, cur) == (70, 34), srv.ledger_deltas(prev, cur)

# a counter reset or a new model never gives negative numbers
assert srv.ledger_deltas(cur, srv.ledger_totals(state(5, 1, 0, 0)["models"])) == (0, 0)
assert srv.ledger_deltas({}, cur) == (0, 0)

# ledger accumulation per task, reset in the middle
led = {}
srv.ledger_apply(led, state(100, 10, 50, 5)["models"], "T-1")
srv.ledger_apply(led, state(160, 20, 80, 9)["models"], "T-1")
srv.ledger_apply(led, state(10, 0, 0, 0)["models"], "T-1")      # reset
srv.ledger_apply(led, state(30, 0, 10, 0)["models"], "T-2")
assert led["tasks"]["T-1"] == {"paid": 70, "free": 34}, led
assert led["tasks"]["T-2"] == {"paid": 20, "free": 10}, led
assert led["total"] == {"paid": 90, "free": 44}, led
assert all(v >= 0 for t in led["tasks"].values() for v in t.values())

# the file survives a restart: the second "process" continues from the saved baseline
path = os.path.join(tempfile.mkdtemp(), "logs", "token-ledger.json")
assert srv.ledger_poll_once(path, lambda: state(100, 0, 0, 0), "T-1")["total"] == {"paid": 0, "free": 0}
assert srv.ledger_poll_once(path, lambda: state(150, 0, 20, 0), "T-1")["total"] == {"paid": 50, "free": 20}
again = srv.ledger_poll_once(path, lambda: state(170, 0, 20, 0), "T-1")   # same file, fresh call
assert again["total"] == {"paid": 70, "free": 20} and again["tasks"]["T-1"]["paid"] == 70
assert srv.ledger_load(path)["tasks"]["T-1"]["paid"] == 70

def cached_state(paid_in, paid_out, free_in, free_out, paid_cr, paid_cc, free_cr, free_cc):
    return {"models": [
        {"provider": "claude-plan", "model": "opus", "input": paid_in, "output": paid_out, "requests": 1,
         "cache_read": paid_cr, "cache_creation": paid_cc},
        {"provider": "groq", "model": "llama", "input": free_in, "output": free_out, "requests": 1,
         "cache_read": free_cr, "cache_creation": free_cc},
    ]}


led2 = {}
srv.ledger_apply(led2, cached_state(100, 10, 50, 5, 5, 1, 7, 2)["models"], "RELEASE-CLOSED", "P0-R12")
srv.ledger_apply(led2, cached_state(160, 20, 80, 9, 6, 2, 9, 3)["models"], "RELEASE-CLOSED", "P0-R13")
assert "RELEASE-CLOSED" not in led2["tasks"], led2
assert led2["active_release"] == "P0-R13", led2
assert led2["total"] == {"paid": 72, "free": 37}, led2
assert led2["cache_total"] == {"paid": 2, "free": 3, "cache_read": 3, "cache_creation": 2}, led2
assert led2["releases"]["P0-R13"] == {"paid": 72, "free": 37, "cache_read": 3, "cache_creation": 2}, led2

roadmap = os.path.join(tempfile.mkdtemp(), "ROADMAP.md")
with open(roadmap, "w", encoding="utf-8", newline="\n") as f:
    f.write("| Task | What | Release | Status | Why | Owner | Where | Status |\n")
    f.write("| --- | --- | --- | --- | --- | --- | --- | --- |\n")
    f.write("| T-1 | x | Done | acc | P1 | P0-R12 | feature | src |\n")
    f.write("| T-2 | x | To do | acc | P1 | P0-R13 | feature | src |\n")
    f.write("| T-3 | x | To do | acc | P1 | P0-R14 | feature | src |\n")
assert srv._active_release(roadmap) == "P0-R13", srv._active_release(roadmap)

# router down: no crash, no change
def boom():
    raise OSError("down")
assert srv.ledger_poll_once(path, boom, "T-1") is None
assert srv.ledger_load(path)["total"]["paid"] == 70
# the file is in the project folder, where each write becomes a revision: written only on a change, at most every 5 minutes
quiet = os.path.join(tempfile.mkdtemp(), "logs", "token-ledger.json")
srv.ledger_poll_once(quiet, lambda: state(100, 0, 0, 0), "T-1", min_gap=300)
os.utime(quiet, (1000, 1000))
srv.ledger_poll_once(quiet, lambda: state(100, 0, 0, 0), "T-1", min_gap=300)
assert os.path.getmtime(quiet) == 1000, "written although nothing changed"
srv.ledger_poll_once(quiet, lambda: state(150, 0, 0, 0), "T-1", min_gap=300)
assert srv.ledger_load(quiet)["total"]["paid"] == 50
srv.ledger_poll_once(quiet, lambda: state(170, 0, 0, 0), "T-1", min_gap=300)
assert srv.ledger_load(quiet)["total"]["paid"] == 50, "written again inside the 5 minutes"
os.utime(quiet, (1000, 1000))
srv.ledger_poll_once(quiet, lambda: state(170, 0, 0, 0), "T-1", min_gap=300)
assert srv.ledger_load(quiet)["total"]["paid"] == 70, "tokens of a skipped write were lost"

kit = tempfile.mkdtemp()
template = os.path.join(kit, "project-template")
assert not srv.is_kit_template(template)  # no publish.ps1 beside it: a user folder with the same name
open(os.path.join(kit, "publish.ps1"), "w").close()
assert srv.is_kit_template(template)
assert not srv.is_kit_template(os.path.join(kit, "MyIsland"))
print("test_token_ledger: ok")
