#!/usr/bin/env python3
"""T-713: every HTTP call of the scan tools sends the DreamRouter User-Agent (api.airforce answers 403 to Python-urllib), and the Cloudflare
listing uses models_url (accounts/{account}/ai/models/search, names under result) instead of base_url + /models (405). Fake responses only."""
import io
import json
import os
import sys
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import model_health as mh  # noqa: E402
import model_keeper as mk  # noqa: E402
import model_sweep as ms  # noqa: E402
import provider_scan as ps  # noqa: E402

fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


class Resp(io.BytesIO):
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


SEEN = []
BODY = {}


def fake_urlopen(req, timeout=None):
    SEEN.append({"url": req.full_url, "headers": {k.lower(): v for k, v in req.header_items()}, "method": req.get_method()})
    return Resp(json.dumps(BODY["now"]).encode())


real = urllib.request.urlopen
urllib.request.urlopen = fake_urlopen  # the tools call urllib.request.urlopen through the module
try:
    catalog = json.load(open(os.path.join(ROOT, "data", "provider-catalog.json"), encoding="utf-8"))
    air, cf = dict(catalog["airforce"]), dict(catalog["cloudflare"])
    check("catalog: cloudflare has models_url with {account}", "{account}" in cf.get("models_url", "") and "/ai/models/search" in cf["models_url"])
    check("catalog: airforce keeps /models (no models_url)", "models_url" not in air)

    os.environ["AIRFORCE_API_KEY"] = "fake-airforce-key"
    BODY["now"] = {"data": [{"id": "grok-4.1-mini:free"}, {"id": "gpt-5"}]}
    SEEN.clear()
    rows = ms.fetch_models(air)
    check("airforce: listed through base_url + /models", SEEN[0]["url"] == "https://api.airforce/v1/models", SEEN[0]["url"])
    check("airforce: User-Agent is DreamRouter, not Python-urllib", SEEN[0]["headers"].get("user-agent", "").startswith("DreamRouter/"), str(SEEN[0]["headers"].get("user-agent")))
    check("airforce: bearer key sent", SEEN[0]["headers"].get("authorization") == "Bearer fake-airforce-key")
    check("airforce: two models parsed", [r["id"] for r in rows] == ["grok-4.1-mini:free", "gpt-5"], str(rows))

    os.environ["CLOUDFLARE_API_KEY"] = "ACC123:TOKEN9"
    BODY["now"] = {"result": [{"id": "uuid-1", "name": "@cf/openai/gpt-oss-120b"}, {"id": "uuid-2", "name": "@cf/meta/llama-3.3-70b-instruct-fp8-fast"}], "success": True}
    SEEN.clear()
    rows = ms.fetch_models(cf)
    check("cloudflare: models_url used with the account filled, never base_url + /models",
          SEEN[0]["url"].startswith("https://api.cloudflare.com/client/v4/accounts/ACC123/ai/models/search?") and "/ai/v1/models" not in SEEN[0]["url"], SEEN[0]["url"])
    check("cloudflare: bearer is the token only", SEEN[0]["headers"].get("authorization") == "Bearer TOKEN9")
    check("cloudflare: User-Agent is DreamRouter", SEEN[0]["headers"].get("user-agent", "").startswith("DreamRouter/"))
    check("cloudflare: names under result become the ids", [r["id"] for r in rows] == ["@cf/openai/gpt-oss-120b", "@cf/meta/llama-3.3-70b-instruct-fp8-fast"], str(rows))
    ids, _ = ms.free_models("cloudflare", rows, cf)
    check("cloudflare: free rules keep gpt-oss-120b and llama-3.3-70b", len(ids) == 2, str(ids))

    BODY["now"] = {"choices": [{"message": {"tool_calls": [{"function": {"name": "add", "arguments": "{\"a\":2,\"b\":3}"}}]}}]}
    SEEN.clear()
    ms.tool_call_check(cf, "@cf/openai/gpt-oss-120b")
    check("tool check: User-Agent and {account} filled in the chat URL",
          SEEN[0]["headers"].get("user-agent", "").startswith("DreamRouter/") and "/accounts/ACC123/ai/v1/chat/completions" in SEEN[0]["url"], str(SEEN[0]))

    BODY["now"] = {"choices": [{"message": {"content": "ok"}}]}
    SEEN.clear()
    mh.http_probe({"base_url": "https://api.airforce/v1", "key_env": "AIRFORCE_API_KEY", "model": "grok-4.1-mini:free"})
    check("model_health probe: DreamRouter User-Agent", SEEN and SEEN[0]["headers"].get("user-agent", "").startswith("DreamRouter/"))

    SEEN.clear()
    ps.ping_model("https://api.airforce/v1", "AIRFORCE_API_KEY", "grok-4.1-mini:free")
    check("provider_scan ping: DreamRouter User-Agent", SEEN and SEEN[0]["headers"].get("user-agent", "").startswith("DreamRouter/"))

    SEEN.clear()
    call = mk.http_caller([{"provider": "airforce", "model": "grok-4.1-mini:free", "entry": dict(air)}],
                          providers={"airforce": {"key": "AIRFORCE_API_KEY"}}, keys={"AIRFORCE_API_KEY": "fake-airforce-key"})
    call("airforce", "grok-4.1-mini:free", "ok")
    check("model_keeper probe: DreamRouter User-Agent", SEEN and SEEN[0]["headers"].get("user-agent", "").startswith("DreamRouter/"), str(SEEN))
finally:
    urllib.request.urlopen = real

check("the scan tools share one User-Agent style with the router", mh.USER_AGENT.startswith("DreamRouter/"))
print("\n%d failed" % len(fails) if fails else "\nall ok")
sys.exit(1 if fails else 0)
