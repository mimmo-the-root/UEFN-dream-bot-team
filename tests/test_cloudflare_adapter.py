"""T-104: Cloudflare adapter: plain string content, context window skip. No network."""
import os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "user-level-hooks"))
os.environ["DREAM_ROUTER_HOME"] = tempfile.mkdtemp()
os.environ["DREAM_ROUTER_CLAUDE_SETTINGS"] = os.path.join(os.environ["DREAM_ROUTER_HOME"], "claude-settings.json")
import dream_router as dr
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))

out = dr.cloudflare_messages([
    {"role": "user", "content": [{"type": "text", "text": "a"}, {"type": "text", "text": "b"}]},
    {"role": "assistant", "content": None, "tool_calls": [{"id": "1"}]},
    {"role": "tool", "tool_call_id": "1", "content": None},
    {"role": "user", "content": "plain"}])
ok(out[0]["content"] == "a\nb", "array content is flattened to one string")
ok(out[1]["content"] == "" and out[1]["tool_calls"] == [{"id": "1"}], "assistant null content becomes '' and tool_calls are kept")
ok(out[2]["content"] == "", "tool null content becomes ''")
ok(out[3]["content"] == "plain", "string content is unchanged")
ok(all(isinstance(m["content"], str) for m in out), "every content is a string")

req = {"model": "x", "max_tokens": 100, "messages": [{"role": "user", "content": [{"type": "text", "text": "hi"}]}]}
cf = dict(dr.PROVIDERS["cloudflare"])
body = dr.to_openai(req, "@cf/meta/llama-3.3-70b-instruct-fp8-fast", cf)
ok(all(isinstance(m["content"], str) for m in body["messages"]), "to_openai sends plain strings to cloudflare")
other = {"base": "http://x", "key": "K", "max_tokens": 100}
ok(dr.to_openai(req, "m", other)["messages"] == dr.to_openai(req, "m", dict(other))["messages"], "other provider body is built the same")
ok("adapter" not in dr.PROVIDERS["groq"] and dr.model_context_limit(dr.PROVIDERS["groq"], "m") is None, "other providers have no context table")

fake = {"adapter": "cloudflare", "context_windows": [(r"coder", 32000), (r"big", 128000)], "context_default": 24000}
ok(dr.model_context_limit(fake, "@cf/qwen/qwen2.5-coder-32b") == 32000, "small model window found")
ok(dr.model_context_limit(fake, "@cf/x/big-model") == 128000, "big model window found")
ok(dr.model_context_limit(fake, "@cf/unknown") == 24000, "unknown model gets the default")
ok(dr.model_context_limit(dr.PROVIDERS["cloudflare"], "@cf/qwen/qwen2.5-coder-32b-instruct") == 32000, "real qwen2.5-coder is 32k")
need = 60000
ok(need > dr.model_context_limit(dr.PROVIDERS["cloudflare"], "@cf/qwen/qwen2.5-coder-32b-instruct"), "a 60k request is over the small window")
ok(need <= dr.model_context_limit(dr.PROVIDERS["cloudflare"], "@cf/openai/gpt-oss-120b"), "a 60k request fits the big window")

# --- route level: fake Cloudflare answers only, no live key and no network ---
SMALL = "@cf/qwen/qwen2.5-coder-32b-instruct"
BIG = "@cf/openai/gpt-oss-120b"
real = {n: getattr(dr, n) for n in ("providers", "keys", "endpoint", "provider_models", "_http",
                                    "note_daily_history", "note_weekly_vault")}
try:
    dr.providers = lambda: {"cloudflare": dict(dr.PROVIDERS["cloudflare"])}
    dr.keys = lambda: {"CLOUDFLARE_API_KEY": "acct:FAKE_TOKEN"}
    dr.endpoint = lambda p, k: ("https://cloudflare.invalid/client/v4/accounts/acct/ai/v1", "FAKE_TOKEN")
    dr.provider_models = lambda name, p, key, limit=20, explore=False: [SMALL, BIG][:limit]
    dr.note_daily_history = lambda: None
    dr.note_weekly_vault = lambda: None
    dr._write_json("routing.json", {"enabled": True, "chain": ["cloudflare"], "spread": False, "pinning": False,
                                    "explore": 0, "bandit": False, "trim_history": False})
    seen = []
    ANSWER = {"choices": [{"message": {"role": "assistant", "content": "fake cloudflare answer"},
                           "finish_reason": "stop"}], "usage": {"prompt_tokens": 10, "completion_tokens": 2}}
    def fake_http(url, key, payload=None, timeout=180):
        seen.append(payload)
        return ANSWER
    dr._http = fake_http

    def fresh():
        for k in ("cooldown", "breaker", "lockout", "pinned", "lists", "mturn", "v2skip", "bad", "mcool"):
            dr.STATE[k] = {}
        dr.STATE["last_ok"] = None
        del seen[:]

    fresh()
    flat = {"model": "x", "max_tokens": 8, "messages": [{"role": "user", "content": [
        {"type": "text", "text": "first"},
        {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": "AAAA"}}]}]}
    out, via, errs = dr.route(dict(flat))
    ok(via == "cloudflare/" + SMALL, "fake Cloudflare answer comes back from the small model")
    ok(seen[0]["messages"][0]["content"] == "first", "array parts are flattened in the body sent to Cloudflare")
    ok(all(isinstance(m["content"], str) for m in seen[0]["messages"]), "no array content reaches Cloudflare")
    ok(out["content"][0]["text"] == "fake cloudflare answer", "the fake answer becomes the router reply")

    fresh()
    huge = {"model": "x", "max_tokens": 8, "messages": [{"role": "user", "content": [
        {"type": "text", "text": "header"}, {"type": "text", "text": "x" * 200000}]}]}
    out, via, errs = dr.route(dict(huge))
    ok(via == "cloudflare/" + BIG, "a request too big for the small model is answered by the big one")
    ok([b["model"] for b in seen] == [BIG], "the small model is skipped: only the big model was called")
    ok(any("over its context window" in e for e in errs), "the skip is reported in the errors")
finally:
    for n, value in real.items():
        setattr(dr, n, value)
