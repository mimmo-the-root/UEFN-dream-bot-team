#!/usr/bin/env python3
"""T-033 tests: per-provider load report on simulated ledgers only, no network and no keys."""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
TOOL = os.path.join(ROOT, "tools", "load_report.py")
FIXTURE = os.path.join(ROOT, "tests", "fixtures", "load-simulated-usage.json")
ok = True


def check(name, cond):
    global ok
    print(("ok   " if cond else "FAIL ") + name)
    ok = ok and cond


def run(*args):
    return subprocess.run([sys.executable] + list(args), capture_output=True, text=True, cwd=ROOT)


def dump(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f)
    return path


base = [TOOL, "--input", FIXTURE, "--simulated"]
r = run(*base)
check("targeted CLI exits 0", r.returncode == 0)
check("simulated label", "LOAD REPORT data=simulated source=load-simulated-usage.json window=month" in r.stdout)
check("top3 by requests", "top3=groq, kilo, openrouter" in r.stdout)
check("top3 share of requests and tokens", "top3_share requests=95.0% tokens=96.5%" in r.stdout)
check("groq counts, error rate and tokens", "groq" in r.stdout and " 50 " in r.stdout and " 1 " in r.stdout
      and "2.0%" in r.stdout and "180000" in r.stdout)
check("kilo counts, error rate and tokens", "kilo" in r.stdout and "10.0%" in r.stdout and "100000" in r.stdout)
check("openrouter counts, error rate and tokens", "openrouter" in r.stdout and "40.0%" in r.stdout and "55000" in r.stdout)
check("total line", "total providers=4 models=6 requests=100 errors=10 error_rate=10.0% tokens=347000" in r.stdout)
check("honest source and no live calls", "Simulated fixture, not measured." in r.stdout
      and "No live provider calls; no keys read or printed." in r.stdout)

r = run(*(base + ["--json"]))
data = json.loads(r.stdout)
check("JSON keeps the same numbers", data["data"] == "simulated" and data["totals"] == {
    "providers": 4, "models": 6, "requests": 100, "errors": 10, "error_rate_percent": 10.0, "tokens": 347000})
check("JSON top3", data["top3"]["providers"] == ["groq", "kilo", "openrouter"]
      and data["top3"]["request_share_percent"] == 95.0 and data["top3"]["token_share_percent"] == 96.5)
check("JSON per-provider rows", [(x["provider"], x["requests"], x["errors"], x["tokens"], x["error_rate_percent"])
                                 for x in data["providers"]] == [
    ("groq", 50, 1, 180000, 2.0), ("kilo", 30, 3, 100000, 10.0),
    ("openrouter", 15, 6, 55000, 40.0), ("gemini", 5, 0, 12000, 0.0)])
check("no full input path in output", FIXTURE not in r.stdout)

r = run(TOOL, "--input", FIXTURE, "--json")
data = json.loads(r.stdout)
check("provided data is not called measured", data["data"] == "provided" and "Simulated" not in data["note"]
      and data["probe"].startswith("No live provider calls"))

with tempfile.TemporaryDirectory() as d:
    recent = dump(os.path.join(d, "usage-72h.json"), {
        "groq/g": {"provider": "groq", "model": "g", "hours": {"100": [1000, 200, 5, 1], "101": [500, 100, 5, 0]}},
        "kilo/k": {"provider": "kilo", "model": "k", "hours": {"101": [2000, 300, 10, 2]}},
        "junk": "x"})
    r = run(TOOL, "--input", FIXTURE, "--usage-72h", recent, "--simulated", "--json")
    data = json.loads(r.stdout)
    check("72h window labelled", data["window"] == "72h" and data["source"] == "usage-72h.json" and data["data"] == "simulated")
    check("72h hour buckets summed per provider", [(x["provider"], x["requests"], x["errors"], x["tokens"])
                                                    for x in data["providers"]] == [("kilo", 10, 2, 2300), ("groq", 10, 1, 1800)])
    check("72h totals", data["totals"]["requests"] == 20 and data["totals"]["errors"] == 3
          and data["totals"]["error_rate_percent"] == 15.0 and data["totals"]["tokens"] == 4100)
    check("top3 with fewer than three providers", data["top3"]["providers"] == ["kilo", "groq"]
          and data["top3"]["request_share_percent"] == 100.0 and data["top3"]["token_share_percent"] == 100.0)

    for name, content in (("empty.json", "{}"), ("broken.json", "{broken")):
        path = os.path.join(d, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        r = run(TOOL, "--input", path, "--simulated")
        check("no data gives n/a shares (%s)" % name, r.returncode == 0 and "top3=none" in r.stdout
              and "top3_share requests=n/a tokens=n/a" in r.stdout
              and "total providers=0 models=0 requests=0 errors=0 error_rate=n/a tokens=0" in r.stdout)

r = run(TOOL)
check("missing input is refused", r.returncode != 0)
sys.exit(0 if ok else 1)
