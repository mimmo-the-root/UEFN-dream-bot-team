#!/usr/bin/env python3
"""T-1048: the memory measure takes one sample per step and sums up first, last and max. No process is read."""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import memory_measure as mm  # noqa: E402

rows = mm.kit_rows([{"ProcessId": 2, "CommandLine": "python dream_router.py serve", "PrivatePageCount": 10485760},
                    {"ProcessId": 3, "CommandLine": "python other.py", "PrivatePageCount": 1}])
assert rows == [(2, "dream_router.py", 10.0)], rows
out = os.path.join(tempfile.mkdtemp(prefix="t1048-"), "m.csv")
values = iter([10.0, 12.0, 11.0])
slept = []
assert mm.main(["--minutes", "3", "--out", out], read=lambda: [(2, "dream_router.py", next(values))], sleep=slept.append) == 0
assert len(open(out).read().splitlines()) == 4 and slept == [60, 60], (open(out).read(), slept)
assert mm.summary([(0, 2, "a", 10.0), (1, 2, "a", 12.0), (2, 2, "a", 11.0)])[(2, "a")] == (3, 10.0, 11.0, 12.0)
print("test_memory_measure: ok")
