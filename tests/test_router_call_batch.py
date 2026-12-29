#!/usr/bin/env python3
"""The routed-call log is in the project folder, where every write becomes a revision: the router writes it in batches."""
import importlib.util
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ["DREAM_ROUTER_HOME"] = tempfile.mkdtemp()
log = os.path.join(tempfile.mkdtemp(), "logs", "router-calls.jsonl")
os.environ["DREAM_ROUTER_CALLS"] = log
sys.path.insert(0, os.path.join(ROOT, "user-level-hooks"))
spec = importlib.util.spec_from_file_location("dream_router", os.path.join(ROOT, "user-level-hooks", "dream_router.py"))
dr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dr)


def lines():
    if not os.path.isfile(log):
        return 0
    with open(log, encoding="utf-8") as f:
        return len(f.read().splitlines())


dr.CALL_FLUSH_SECONDS = 300
for _ in range(3):
    dr.record_call({}, {}, "groq/llama")
assert lines() == 0, "written at every call: %d" % lines()
dr.flush_calls()
assert lines() == 0, "written inside the 5 minutes"
dr.flush_calls(force=True)
assert lines() == 3, lines()
dr.flush_calls(force=True)
assert lines() == 3, "a line was written twice"
dr.record_call({}, {}, "groq/llama")
dr._CALLS_FLUSHED_AT -= 301
dr.flush_calls()
assert lines() == 4, lines()
dr.CALL_FLUSH_SECONDS = 0
dr.record_call({}, {}, "groq/llama")
assert lines() == 5, "without a gap the line is written at once"
print("test_router_call_batch: ok")
