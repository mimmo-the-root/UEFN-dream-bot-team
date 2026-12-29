#!/usr/bin/env python3
"""T-1056: the call log says which requests are the safety check, and the kit's own paid checks pick the newest Haiku.
No network: the model list is a stand-in."""
import io
import json
import os
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
os.environ["DREAM_ROUTER_DIR"] = tempfile.mkdtemp(prefix="t1056-")
lab = tempfile.mkdtemp(prefix="t1056-lab-")
os.environ["DREAM_ROUTER_LAB"] = lab
sys.path.insert(0, os.path.join(ROOT, "user-level-hooks"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import dream_router as dr  # noqa: E402
import classify  # noqa: E402

dr.record_call({"messages": [{"role": "user", "content": "<transcript>x</transcript>"}]}, {}, "claude-plan/claude-sonnet-5")
dr.record_call({"tools": [{"name": "a"}], "messages": []}, {}, "claude-plan/claude-sonnet-5-6")
dr.flush_calls(True)
rows = [json.loads(x) for x in open(dr._call_log_path(), encoding="utf-8")][-2:]  # the suite may share the log
assert [r.get("kind", "") for r in rows] == ["safety", ""], rows

listing = io.BytesIO(json.dumps({"data": [{"id": "claude-sonnet-9"}, {"id": "claude-haiku-7-1"}, {"id": "claude-haiku-4-5"}]}).encode())
assert dr.newest_haiku("k", opener=lambda rq, timeout: listing) == "claude-haiku-7-1"
dr._HAIKU.clear()


def broken(rq, timeout):
    raise OSError("no network")


assert dr.newest_haiku("k", opener=broken) == dr.HAIKU_FALLBACK == "claude-haiku-5-5"
for path in ("tools/classify.py", "user-level-hooks/dream_router.py"):
    assert "claude-haiku-4-5" not in open(os.path.join(ROOT, path), encoding="utf-8").read(), path
print("test_latest_models: ok")
