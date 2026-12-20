#!/usr/bin/env python3
"""T-783: model kinds, translation probe, best_for. Part 1 (step 1): the keeper never sets tool_call_ok."""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import model_health as mh  # noqa: E402
import model_keeper as mk  # noqa: E402
import model_kinds as kd  # noqa: E402
import router_select as rs  # noqa: E402

fails = []


def check(name, cond, detail=""):
    print(("ok    " if cond else "FAIL  ") + name + ((" | " + detail) if (detail and not cond) else ""))
    if not cond:
        fails.append(name)


def test_tool_call_ok():
    store = {}
    mh.ensure(store, "p", "m")["tool_call_ok"] = False   # the sweep saw a failed real tool call
    mh.record_result(store, "p", "m", {"ok": True, "latency_ms": 5, "context_ok": True}, 1000.0)
    check("a keeper result leaves the sweep's tool_call_ok False", store[mh.key_of("p", "m")]["tool_call_ok"] is False)
    src = open(mk.__file__, encoding="utf-8").read()
    check("the keeper source does not write tool_call_ok from the score", '"tool_call_ok": score' not in src)


test_tool_call_ok()


def cls(model, item):
    return kd.classify(model, kd.listing_meta(item))


def test_kinds():
    t = cls("a/chat", {"architecture": {"input_modalities": ["text"], "output_modalities": ["text"]}, "context_length": 8000})
    check("text only is chat", t["kinds"] == ["chat"], str(t))
    t = cls("a/big", {"architecture": {"input_modalities": ["text", "image"], "output_modalities": ["text"]},
                      "supported_parameters": ["reasoning"], "context_length": 200000})
    check("vision, reasoning, long context are separate kinds", t["kinds"] == ["chat", "long_context", "reasoning", "vision_in"], str(t))
    check("image output", cls("a/x", {"architecture": {"modality": "text->image"}})["kinds"] == ["image_out"])
    check("audio output", cls("a/x", {"architecture": {"output_modalities": ["audio"]}})["kinds"] == ["audio_out"])
    check("audio input", "audio_in" in cls("a/x", {"architecture": {"input_modalities": ["audio"], "output_modalities": ["text"]}})["kinds"])
    check("embedding output", cls("a/x", {"architecture": {"output_modalities": ["embeddings"]}})["kinds"] == ["embedding"])
    u = cls("mystery", {})
    check("unknown modality is other, never guessed", u["kinds"] == ["other"], str(u))
    h = cls("x/madlad-400", {"architecture": {"output_modalities": ["text"]}})
    check("a translation name is a hint that adds translation only to a text model", h["hints"] == ["translation"] and "translation" in h["kinds"], str(h))
    check("a name hint on an image model adds no kind", cls("flux-1", {"architecture": {"output_modalities": ["image"]}})["kinds"] == ["image_out"])
    check("code_agent only after the real tool call",
          "code_agent" not in kd.kinds_of({"kinds": ["chat"], "tool_call_ok": None}) and "code_agent" in kd.kinds_of({"kinds": ["chat"], "tool_call_ok": True}))


test_kinds()


def test_discovery_and_routing():
    entry = {"base_url": "https://p.test/v1", "auth": {"type": "keyless"}, "free_patterns": [".+"], "paid_patterns": [], "models": []}
    items = [{"id": "t1", "architecture": {"output_modalities": ["text"]}, "pricing": {"prompt": "0", "completion": "0"}},
             {"id": "img1", "architecture": {"output_modalities": ["image"]}, "pricing": {"prompt": "0", "completion": "0"}},
             {"id": "emb1", "architecture": {"output_modalities": ["embeddings"]}, "pricing": {"prompt": "0", "completion": "0"}},
             {"id": "nomod", "pricing": {"prompt": "0", "completion": "0"}},
             {"id": "paid1", "architecture": {"output_modalities": ["text"]}, "pricing": {"prompt": "0.5", "completion": "1"}}]
    store, meta = {}, {}
    mk.discover_provider("p", entry, items, store, 100.0, meta)
    got = sorted(r["model"] for r in store.values())
    check("non-text free models are registered, paid is not", got == ["emb1", "img1", "nomod", "t1"], str(got))
    check("registered as untested with kinds", store["p/img1"]["state"] == "untested" and store["p/img1"]["kinds"] == ["image_out"], str(store.get("p/img1")))
    check("raw metadata kept for each", sorted(meta) == ["p/emb1", "p/img1", "p/nomod", "p/t1"])
    called = []
    cat = {"p": dict(entry, models=["t1", "img1", "emb1", "nomod"])}
    state = {}
    mk.probe(store, state, cat, lambda pr, m, pt: called.append(m) or {"ok": True, "text": "OK\n5\n1,2,3", "latency_ms": 1}, now=1000.0,
             settings={"spacing_min": 0}, providers={"p": {"keyless": True}})
    for _ in range(5):
        mk.probe(store, state, cat, lambda pr, m, pt: called.append(m) or {"ok": True, "text": "OK\n5\n1,2,3", "latency_ms": 1}, now=1000.0 + len(called),
                 settings={"spacing_min": 0}, providers={"p": {"keyless": True}})
    check("the text probe only calls chat models", set(called) == {"t1"}, str(called))
    names = [r["model"] for r in rs.healthy(store, now=5000.0)]
    check("no non-text model in the router chain", names == ["t1"], str(names))


test_discovery_and_routing()

if __name__ == "__main__":
    print("test_model_kinds: " + ("ok" if not fails else "FAIL " + ", ".join(fails)))
    sys.exit(1 if fails else 0)
