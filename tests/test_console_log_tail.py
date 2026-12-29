#!/usr/bin/env python3
"""T-1042: /log and /mcp read only the new lines. Temp folder only; prints the time before and after."""
import importlib.util
import json
import os
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
spec = importlib.util.spec_from_file_location("acs", os.path.join(ROOT, "project-template", "Claude", "hooks", "agent-console-server.py"))
acs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(acs)

p = os.path.join(tempfile.mkdtemp(prefix="t1042-"), "agent-console.jsonl")


def add(rows, end="\n"):
    with open(p, "ab") as f:
        f.write(("\n".join(json.dumps(r) for r in rows) + end).encode("utf-8"))


add([{"n": i, "pad": "x" * 100} for i in range(50000)])
t = time.perf_counter(); first = acs._read_jsonl(p); full = time.perf_counter() - t
t = time.perf_counter(); again = acs._read_jsonl(p); quick = time.perf_counter() - t
assert len(first) == len(again) == 50000
assert quick < full / 5, (full, quick)
calls = []
real = acs._parse_jsonl
acs._parse_jsonl = lambda lines: calls.append(len(list(lines))) or real(lines)
add([{"n": 50000}])
assert acs._read_jsonl(p)[-1]["n"] == 50000 and calls == [1], calls
acs._parse_jsonl = real
add([{"n": 50001}], end="")
assert acs._read_jsonl(p)[-1]["n"] in (50000, 50001)
add([], end="\n")
rows = acs._read_jsonl(p)
assert rows[-1]["n"] == 50001 and len(rows) == 50002, (len(rows), rows[-1])
open(p, "wb").write(b'{"n": 1}\n')
assert [r["n"] for r in acs._read_jsonl(p)] == [1]
print("test_console_log_tail: ok (full read %.0f ms, next poll %.1f ms)" % (full * 1000, quick * 1000))
