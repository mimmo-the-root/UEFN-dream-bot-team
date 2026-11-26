#!/usr/bin/env python3
"""T-199: router benches the 50%+ provider and exposes the SLA to the Models page; Architecture lists benched providers."""
import json, os, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "user-level-hooks"))
sys.path.insert(0, os.path.join(ROOT, "project-template", "Claude", "hooks"))
HOME = tempfile.mkdtemp()
os.environ["DREAM_ROUTER_HOME"] = HOME
import dream_router as dr
import architecture_data as ad
dr.HOME = HOME
bad = []

USAGE = {"models": {
    "goodprov/a": {"provider": "goodprov", "model": "a", "input": 10, "output": 5, "requests": 100, "errors": 5},
    "badprov/b": {"provider": "badprov", "model": "b", "input": 1, "output": 1, "requests": 50, "errors": 45}}}
CHAIN = ["goodprov", "badprov"]
dr.settings = lambda: {"chain": CHAIN, "scan_dir": ""}
dr.keys = lambda: {"K": "fake-key-123456"}
dr.providers = lambda: {n: {"key": "K", "label": n, "base": "https://example.invalid/v1"} for n in CHAIN}
dr.provider_key = lambda prov, ks: "fake-key-123456"
dr.recent_errors = lambda: []
dr.recent_models = lambda: []
dr.plan_available = lambda: True
dr.size_summary = lambda: None
orig = dr._read_json
dr._read_json = lambda name, default, keep=False: USAGE if name == "usage.json" else orig(name, default, keep)
dr.STATE["checked"].update({n: 1 for n in CHAIN})

if dr.provider_sla is None:
    bad.append("router did not import provider_sla")
else:
    if not dr.available("goodprov"): bad.append("good provider must stay available")
    if dr.available("badprov"): bad.append("provider above 50% errors must be benched")
    sv = {p["name"]: p for p in dr.state_view()["providers"]}
    if sv["badprov"]["status"] != "paused": bad.append("benched provider shows as paused: %r" % sv["badprov"]["status"])
    if not (sv["badprov"]["sla"] or {}).get("benched"): bad.append("sla.benched missing")
    if round(sv["badprov"]["sla"]["error_rate"], 2) != 0.9: bad.append("error rate shown wrong")
    if sv["goodprov"]["sla"]["benched"]: bad.append("good provider flagged benched")
    if not os.path.isfile(os.path.join(HOME, "sla-bench.json")): bad.append("bench file not written")
    # Architecture reads the bench file
    now = time.time()
    lst = ad.sla_benched(now)
    if [r["provider"] for r in lst] != ["badprov"]: bad.append("architecture benched list: %r" % lst)
    if lst and (lst[0]["left_s"] <= 0 or round(lst[0]["rate"], 2) != 0.9): bad.append("architecture benched detail: %r" % lst)
    if ad.sla_benched(now + 7 * 3600): bad.append("expired bench must disappear")

pages = os.path.join(ROOT, "project-template", "Claude", "hooks")
if "slaLine(x.sla)" not in open(os.path.join(pages, "agent-console-models.html"), encoding="utf-8").read(): bad.append("Models page has no SLA line")
if "b.benched" not in open(os.path.join(pages, "agent-console-flow.html"), encoding="utf-8").read(): bad.append("Architecture page has no benched rows")
print(("PASS " if not bad else "FAIL ") + "provider SLA benching and display" + ("" if not bad else ": " + "; ".join(bad)))
sys.exit(1 if bad else 0)
