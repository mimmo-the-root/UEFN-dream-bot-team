import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "check_runs.py")
d = tempfile.mkdtemp()

def run(rows, extra=""):
    p = os.path.join(d, "runs.jsonl")
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write((json.dumps(r) if isinstance(r, dict) else r) + "\n")
        f.write(extra)
    return subprocess.run([sys.executable, TOOL, p], capture_output=True, text=True).returncode

old = {"ts_start": "2026-11-18T10:00:00Z", "model": "unknown"}
good = [{"ts_start": "2026-11-19T0%d:00:00Z" % (4 + i % 5), "model": "nvidia/m%d" % i} for i in range(20)]
assert run(good) == 0, "20 simulated runs with real models must pass"
assert run([old] + good) == 0, "an old unknown row is history and is left alone"
assert run(good + [{"ts_start": "2026-11-19T09:00:00Z", "model": "unknown"}]) == 1, "a new unknown row must fail"
assert run(good, extra='{"model":"x","http_code":000,"broken\n') == 0, "a damaged old line does not fail the check"
assert subprocess.run([sys.executable, TOOL, os.path.join(d, "missing.jsonl")], capture_output=True).returncode == 2
print("OK check_runs")
