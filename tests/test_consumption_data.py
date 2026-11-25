#!/usr/bin/env python3
"""T-204: one simulated working day of consumption snapshots and run attribution."""
import datetime
import importlib.util
import json
import os
import shutil
import sys
import tempfile
import time
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TOOLS = os.path.join(ROOT, "tools")
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
for p in (TOOLS, HOOKS):
    if p not in sys.path:
        sys.path.insert(0, p)
import orchestrate as O
import telemetry_run as T

SPEC = importlib.util.spec_from_file_location("console_server", os.path.join(HOOKS, "agent-console-server.py"))
srv = importlib.util.module_from_spec(SPEC)
_argv = sys.argv
sys.argv = [sys.argv[0]]
try:
    SPEC.loader.exec_module(srv)
finally:
    sys.argv = _argv

HEAD = "| ID | Task | Status | Acceptance | Prio | Release | Kind | Source |\n|---|---|---|---|---|---|---|---|\n"


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def router_models(paid, free):
    return {"models": [
        {"provider": "claude-plan", "model": "opus", "input": paid * 10, "output": paid,
         "requests": paid, "cache_read": paid * 2, "cache_creation": paid},
        {"provider": "groq", "model": "llama", "input": free * 10, "output": free,
         "requests": free, "cache_read": free * 3, "cache_creation": free},
    ]}


def iso(ts):
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).isoformat()


def fake_router_ledger(ts):
    hours = {str(h): (1, 1, 1) for h in (int(ts // 3600) - 1, int(ts // 3600), int(ts // 3600) + 1)}
    return {"claude-plan/opus": {"provider": "claude-plan", "model": "opus", "hours": hours}}


class T204(unittest.TestCase):
    def test_one_simulated_working_day(self):
        with tempfile.TemporaryDirectory() as lab, tempfile.TemporaryDirectory() as repo:
            for sub in ("docs", "logs", "plan", "relay/inbox", "relay/running", "relay/done", "relay/outbox"):
                os.makedirs(os.path.join(lab, sub), exist_ok=True)
            write(os.path.join(lab, "docs", "ROADMAP.md"), HEAD
                  + "| T-001 | done | Done | acc | P1 | P0-R12 | task | src |\n"
                  + "| T-002 | done | Done | acc | P1 | P0-R12 | task | src |\n"
                  + "| T-204 | snapshots | In progress | acc | P1 | P0-R13 | task | src |\n")
            ledger_path = os.path.join(lab, "logs", "token-ledger.json")
            console_path = os.path.join(lab, "logs", "agent-console-tokens.json")
            ledger = {}
            srv.ledger_apply(ledger, router_models(0, 0)["models"], "T-204", "P0-R13", iso(0))
            write(ledger_path, json.dumps(ledger))
            write(console_path, json.dumps({"input": 0, "output": 0, "cache_read": 0, "cache_creation": 0}))

            now = time.time()
            names = [("900-t-001-cod.md", "cod", "coder"),
                     ("901-t-002-opencode.md", "opencode", "coder"),
                     ("902-t-003-background.md", "background", "researcher")]
            moves = []
            for name, worker, agent in names:
                src = os.path.join(lab, "relay", "inbox", name)
                write(src, "id: x\nworker: %s\nagent: %s\n" % (worker, agent))
                write(os.path.join(lab, "relay", "outbox", name[:-3] + ".result.md"),
                      "# result\n\ngate: pending\n\nagent file used: %s\n" % agent)
                shutil.move(src, os.path.join(lab, "relay", "done", name))
                moves.append(("inbox", "done", name))
            O.telemetry_step(lab, moves, lambda msg: None,
                             ledger=fake_router_ledger(now), state={}, now=now)

            for hour in range(8):
                paid, free = 10 * (hour + 1), 7 * (hour + 1)
                stamp = now + hour * 3600
                srv.ledger_apply(ledger, router_models(paid, free)["models"], "T-204", "P0-R13", iso(stamp))
                write(ledger_path, json.dumps(ledger))
                write(console_path, json.dumps({"input": paid * 10, "output": paid,
                                               "cache_read": paid * 2 + free * 3,
                                               "cache_creation": paid + free}))
                O.consumption_step(lab, repo, lambda msg: None, label="P0-R13", force=(hour == 0), now=stamp)

            paid, free = 90, 63
            stamp = now + 8 * 3600
            srv.ledger_apply(ledger, router_models(paid, free)["models"], "T-204", "P0-R12", iso(stamp))
            write(ledger_path, json.dumps(ledger))
            write(console_path, json.dumps({"input": paid * 10, "output": paid,
                                           "cache_read": paid * 2 + free * 3,
                                           "cache_creation": paid + free}))
            O.consumption_step(lab, repo, lambda msg: None, label="P0-R12", force=True, now=stamp)

            rows_path = os.path.join(lab, "plan", "telemetry", "consumption.jsonl")
            with open(rows_path, encoding="utf-8") as f:
                rows = [json.loads(line) for line in f]
            runs, bad = T.read_rows(os.path.join(lab, "plan", "telemetry", "runs.jsonl"))
            self.assertEqual(bad, 0)
            self.assertEqual(len(rows), 9)
            self.assertGreaterEqual(len(rows), 8)
            self.assertTrue(all(r["label"] for r in rows))
            self.assertEqual({r["label"] for r in rows}, {"P0-R13", "P0-R12"})
            self.assertTrue(all(r["ledger"]["paid"] and r["ledger"]["free"] is not None for r in rows))
            last = rows[-1]["ledger"]
            self.assertGreater(last["cache_read"], 0)
            self.assertGreater(last["cache_creation"], 0)
            self.assertGreater(last["releases"]["P0-R13"]["paid"], 0)
            self.assertGreater(last["releases"]["P0-R12"]["paid"], 0)
            self.assertEqual({r["worker"] for r in runs}, {"cod", "opencode", "background"})
            self.assertTrue(all(r["cmd"] and r["agent"] and r["model"] == "claude-plan/opus" for r in runs))
            print("SIMULATED DAY: consumption=%d labels=%s paid=%d free=%d cache_read=%d cache_creation=%d runs=%s"
                  % (len(rows), "/".join(sorted({r["label"] for r in rows})), last["paid"], last["free"],
                     last["cache_read"], last["cache_creation"], ",".join(sorted(r["worker"] for r in runs))))


if __name__ == "__main__":
    unittest.main()
