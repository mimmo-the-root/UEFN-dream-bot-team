#!/usr/bin/env python3
"""pkg-489 / T-291: keeper probes untested free models; no daily cap; spacing 5; free-only."""
import json
import os
import shutil
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import model_keeper as mk  # noqa: E402

LAB_CFG = os.environ.get("UEFN_LAB_CONFIG",
                         r"C:\UEFN_Progetti\root_ai_lab\Content\Claude\config\kit-settings.json")
RELEASE_TOOL = os.path.join(ROOT, "tools", "model_keeper.py")
results = []


def record(name, fn):
    try:
        fn()
        results.append((name, True, ""))
        print("ok    " + name)
    except Exception as exc:
        results.append((name, False, str(exc)))
        print("FAIL  " + name + " | " + str(exc))


def caller_factory(calls, text="OK\n5\n1,2,3"):
    def call(provider, model, prompt):
        calls.append((provider, model, prompt))
        return {"ok": True, "text": text, "latency_ms": 9}
    return call


class FakeRoute:
    def current_route(self, lab, worker, pkg=None, now=None, health_path=None, require_cli=True):
        return {"mode": "paid", "route_tier": "paid", "status": "unrouted", "provider": "", "model": "",
                "free_names": [], "reason": "no healthy model in the T-216 table", "source": "model_route"}


def test_due_model_found_with_paid_unrouted_route_and_no_lab_catalog():
    tmp = tempfile.mkdtemp(prefix="pkg489-repo-due-")
    try:
        lab = os.path.join(tmp, "Claude")
        os.makedirs(os.path.join(lab, "logs"))
        data = os.path.join(tmp, "data")
        os.makedirs(data)
        paths = {"health": os.path.join(data, "model-health.json"),
                 "state": os.path.join(data, "model-keeper.json"),
                 "catalog": os.path.join(data, "provider-catalog.json"),
                 "activity": os.path.join(lab, "logs", "cod-activity.jsonl"),
                 "heartbeat": os.path.join(lab, "relay", "outbox", "HEARTBEAT-opencode.md")}
        calls = []
        original = mk.mr
        mk.mr = FakeRoute()
        try:
            result = mk.run_once(lab=lab, paths=paths, settings={"busy_min": 10}, catalog=None,
                                 caller=caller_factory(calls), now=1795745000)
        finally:
            mk.mr = original
        assert result.get("probe") is not None, str(result)
        assert len(calls) == 1, str(calls)
        with open(paths["health"], encoding="utf-8") as handle:
            health = json.load(handle)
        assert health, "data/model-health.json was not written"
        assert any(r.get("state") in ("working", "failing") for r in health.values()), str(health)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_busy_heartbeat_does_not_block_probe():
    tmp = tempfile.mkdtemp(prefix="pkg489-repo-busy-")
    try:
        lab = os.path.join(tmp, "Claude")
        hb_dir = os.path.join(lab, "relay", "outbox")
        os.makedirs(hb_dir)
        with open(os.path.join(hb_dir, "HEARTBEAT-opencode.md"), "w", encoding="utf-8", newline="\n") as handle:
            handle.write("state: working\ncurrent: 489\nlast_poll: 2026-11-27 03:13:36\n")
        calls = []
        busy_now = mk._parse_time("2026-11-27 03:13:36") + 60
        result = mk.probe({}, {}, {"a": ["m1:free"]}, caller_factory(calls), now=busy_now,
                          settings={"spacing_min": 0}, lab=lab,
                          paths={"heartbeat": os.path.join(hb_dir, "HEARTBEAT-opencode.md")})
        assert len(calls) == 1, str(result)
        assert result.get("probe") is not None, str(result)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_no_daily_cap_by_default():
    assert "daily_quota" not in mk.DEFAULT_SETTINGS, str(mk.DEFAULT_SETTINGS)
    assert "quota_share" not in mk.DEFAULT_SETTINGS, str(mk.DEFAULT_SETTINGS)
    store, state, calls = {}, {}, []
    for tick in range(4):
        mk.probe(store, state, {"a": ["c%d:free" % tick]}, caller_factory(calls),
                 now=1000 + tick * 400, settings={})
    assert len(calls) == 4, str(calls)


def test_spacing_default_is_five_minutes():
    assert mk.DEFAULT_SETTINGS.get("spacing_min") == 5, str(mk.DEFAULT_SETTINGS)
    assert mk.setting({}, "spacing_min") == 5


def test_paid_and_unknown_still_refused():
    calls = []
    result = mk.probe({}, {}, {"paidprov": ["gpt-4o", {"model": "claude-3", "price": 3}],
                               "unknown": ["mystery"]}, caller_factory(calls), now=0, settings={})
    assert calls == [], str(calls)
    assert len(result["skipped"]) >= 3, str(result)
    assert mk.is_free("paidprov", "gpt-4o")[0] is False


def test_settings_path_is_release_tip():
    if not os.path.isfile(LAB_CFG):
        return
    with open(LAB_CFG, encoding="utf-8") as handle:
        cfg = json.load(handle)
    component = next(c for c in cfg["pipeline"]["components"]
                     if isinstance(c, dict) and c.get("name") == "model_keeper")
    configured = str(component["cmd"][1]).replace("/", "\\").lower()
    assert configured.endswith("tools\\model_keeper.py") and ".par" not in configured, str(component)
    assert component.get("interval_min") == 10, str(component)
    assert not any(".par\\464" in str(c) for c in cfg["pipeline"]["components"])


for name, fn in (
    ("due model found on paid/unrouted route with no lab catalog", test_due_model_found_with_paid_unrouted_route_and_no_lab_catalog),
    ("busy heartbeat does not block a free probe", test_busy_heartbeat_does_not_block_probe),
    ("no daily cap by default", test_no_daily_cap_by_default),
    ("spacing default is 5 minutes", test_spacing_default_is_five_minutes),
    ("paid and unknown price still refused", test_paid_and_unknown_still_refused),
    ("lab settings path is release tip", test_settings_path_is_release_tip),
):
    record(name, fn)

passed = sum(1 for _, ok, _ in results if ok)
print("pkg489-repo-tests: %d/%d passed" % (passed, len(results)))
sys.exit(0 if passed == len(results) else 1)
