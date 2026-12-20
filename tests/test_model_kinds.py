#!/usr/bin/env python3
"""T-783: model kinds, translation probe, best_for. Part 1 (step 1): the keeper never sets tool_call_ok."""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
import tempfile as _tf_iso  # the keeper reads the one per-machine health store: tests must never touch the real one
os.environ["DREAM_HEALTH_PATH"] = os.path.join(_tf_iso.mkdtemp(prefix="health-iso-"), "model-health.json")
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
    check("a name hint on an image model adds no kind", cls("imagegen-1", {"architecture": {"output_modalities": ["image"]}})["kinds"] == ["image_out"])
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

import model_translate as mt  # noqa: E402

GOOD_IT = ("1) {name}, non chiudere UEFN prima di eseguire `verse_check.py`.\n2) L'Agent Console non elimina mai i tuoi file, {name}. Usa `/relay status` per vedere la coda.\n"
           "3) {name}, non puoi pubblicare l'isola finché Verse non compila senza errori: digita `BuildAll`.\n"
           "4) Nessun compito è concluso per {name} finché il controllo MCP non passa. Esegui `task_status.py`.")


def test_translation():
    glossary = mt.keep_terms()
    check("every keep term of the probe is in the glossary", all(t[2] in glossary for t in mt.TEXTS))
    check("good answer scores 4", mt.lang_score("it", GOOD_IT) == 4)
    check("a <think> block is stripped before scoring", mt.lang_score("it", "<think>1) {name} no</think>\n" + GOOD_IT) == 4)
    check("English left over scores 0", mt.lang_score("it", "\n".join("%d) %s" % (i + 1, t[0]) for i, t in enumerate(mt.TEXTS))) == 0)
    broken = GOOD_IT.replace("{name}", "Marco", 1).replace("`BuildAll`", "BuildAll")
    check("lost placeholder and lost code span cost two lines", mt.lang_score("it", broken) == 2, str(mt.lang_score("it", broken)))
    check("empty answer scores 0", mt.lang_score("it", "") == 0)
    check("wrong script for ja scores 0", mt.lang_score("ja", GOOD_IT) == 0)
    check("kept keep-term check", mt.lang_score("it", GOOD_IT.replace("UEFN", "Fortnite editor")) == 3)
    ja = ("1) {name}、`verse_check.py` を実行する前に UEFN を閉じないでください。\n2) Agent Console があなたのファイルを削除することはありません、{name}。`/relay status` で待ち行列を確認します。\n"
          "3) {name}、Verse がエラーなしでビルドされるまで島を公開できません。`BuildAll` と入力してください。\n"
          "4) MCP のチェックが通るまで、{name} のタスクは完了していません。`task_status.py` を実行してください。")
    check("good Japanese scores 4", mt.lang_score("ja", ja) == 4, str(mt.lang_score("ja", ja)))
    check("every language has a name, a negation rule and a prompt", all(l in mt.LANG_NAMES and l in mt.NEGATION and mt.LANG_NAMES[l] in mt.build_prompt(l) for l in mt.LANGS))


test_translation()


def test_translate_probe_cap():
    entry = {"base_url": "https://p.test/v1", "auth": {"type": "keyless"}, "free_patterns": [".+"], "paid_patterns": [], "models": ["t1", "t2"]}
    cat = {"p": entry, "q": dict(entry, base_url="https://q.test/v1", models=["t3"])}
    entries = mk.catalog_entries(cat)
    store = {}
    for prov, m in (("p", "t1"), ("p", "t2"), ("q", "t3")):
        r = mh.ensure(store, prov, m)
        r.update(state="working", kinds=["chat"])
    calls, state = [], {}
    prov = {"p": {"keyless": True}, "q": {"keyless": True}}

    def caller(provider, model, prompt):
        calls.append((provider, model, prompt))
        return {"ok": True, "text": GOOD_IT, "latency_ms": 3}

    now = 1000.0
    for _ in range(4):
        mk.translate_probe(store, state, entries, caller, now, settings={"spacing_min": 2}, providers=prov)
    check("spacing: one provider is called at most once in 2 minutes", sorted(set(c[0] for c in calls)) == ["p", "q"] and len(calls) == 2, str([c[:2] for c in calls]))
    check("scores stored as lang_scores", any(r.get("lang_scores") for r in store.values()))
    langs = set()
    for step in range(1, 40):
        res = mk.translate_probe(store, state, entries, caller, now + 200 * step, settings={"spacing_min": 2}, providers=prov)
        if res["probe"]:
            langs.add(res["probe"]["lang"])
    check("languages rotate", len(langs) >= 6, str(sorted(langs)))
    day = [c for c in state["calls"] if c.get("day") == state["calls"][0]["day"]]
    res = mk.translate_probe(store, state, entries, caller, now + 9000, settings={"spacing_min": 0}, providers=prov, cap_limit=len(day))
    check("daily cap stops the probe", res["probe"] is None and res.get("reason") == "no_due_translation", str(res))
    check("no paid model is probed", not any("paid" in str(c[:2]) for c in calls))
    store2 = {}
    mh.ensure(store2, "p", "t1").update(state="working", kinds=["chat"])
    res = mk.translate_probe(store2, {"paid": ["p/t1"]}, entries, caller, 5000.0, settings={"spacing_min": 0}, providers=prov)
    check("a model marked paid is never probed", res["probe"] is None)


test_translate_probe_cap()

import model_route as mroute  # noqa: E402


def test_best_for():
    store = {}
    def add(prov, m, **kw):
        r = mh.ensure(store, prov, m)
        r.update(state="working", kinds=["chat"], **kw)
    add("p", "a", lang_scores={"it": 4, "ja": 1}, median_latency_ms=900.0, last_test=10)
    add("p", "b", lang_scores={"it": 4}, median_latency_ms=300.0, last_test=5)
    add("p", "c", lang_scores={"it": 3}, median_latency_ms=100.0, last_test=50)
    add("p", "d", tool_call_ok=True, median_latency_ms=50.0)
    add("p", "e", lang_scores={"it": 4}, median_latency_ms=10.0, permanent=True)
    store["p/img"] = dict(mh._new("p", "img"), state="working", kinds=["image_out"], non_text=True)
    store["claude-plan/z"] = dict(mh._new("claude-plan", "z"), state="working", kinds=["chat"], lang_scores={"it": 4})
    got = [r["model"] for r in mroute.best_for("translation", "it", n=3, store=store)]
    check("best_for translation: score, then latency, then recent; permanent and paid out", got == ["b", "a", "c"], str(got))
    check("a language nobody has is empty", mroute.best_for("translation", "ru", store=store) == [])
    check("code_agent needs the real tool call", [r["model"] for r in mroute.best_for("code_agent", store=store)] == ["d"])
    check("n limits", len(mroute.best_for("chat", n=2, store=store)) == 2)
    check("a non-text kind returns nothing", mroute.best_for("image_out", store=store) == [])
    check("the router chain never contains a non-text or paid model", all(r["model"] not in ("img", "z") for r in rs.healthy(store, now=1.0)))


test_best_for()

def test_view_and_page():
    store = {}
    a = mh.ensure(store, "p", "a"); a.update(state="working", kinds=["chat"], lang_scores={"it": 4, "fr": 2}, tool_call_ok=True)
    b = mh.ensure(store, "p", "b"); b.update(state="working", kinds=["chat"], lang_scores={"it": 1}, tool_call_ok=None)
    c = mh.ensure(store, "q", "c"); c.update(state="untested", kinds=["image_out"], non_text=True)
    old = mh.ensure(store, "q", "old"); old.update(state="failing")   # registered before kinds existed: chat
    old.pop("kinds", None)
    v = kd.kind_view(store)
    check("counts per kind", v["counts"]["chat"] == {"models": 3, "working": 2} and v["counts"]["image_out"] == {"models": 1, "working": 0}, str(v["counts"]))
    check("translation working = average score 2 or more", v["counts"]["translation"] == {"models": 2, "working": 1}, str(v["counts"].get("translation")))
    check("code_agent working = real tool call", v["counts"]["code_agent"] == {"models": 1, "working": 1})
    check("the note says what working means", "real tool call" in v["notes"]["code_agent"] and "2 or more" in v["notes"]["translation"] and "mini task" in v["notes"]["chat"])
    check("kinds per provider", v["kinds_by_provider"]["q"] == {"chat": 1, "image_out": 1}, str(v["kinds_by_provider"]))
    html = open(os.path.join(ROOT, "project-template", "Claude", "hooks", "agent-console-models.html"), encoding="utf-8").read()
    server = open(os.path.join(ROOT, "project-template", "Claude", "hooks", "agent-console-server.py"), encoding="utf-8").read()
    check("page has kind chips, a note line and a Kinds column", "kindBar" in html and "<th>Kinds</th>" in html and "kchip" in html)
    check("server sends the kinds view", "kind_view" in server)
    import json
    for lang in ("en", "it"):
        cat = json.load(open(os.path.join(ROOT, "i18n", lang, "console.json"), encoding="utf-8"))
        check("catalog %s has the model kind texts" % lang, all(("console.models.kind." + k) in cat for k in kd.KINDS if k != "code_agent") and "console.models.note.chat" in cat)


test_view_and_page()


def test_report():
    store = {}
    mh.ensure(store, "p", "a").update(state="working", kinds=["chat"], lang_scores={"it": 4})
    text = kd.report(store)
    check("report has kind counts, the translation-only line and top per language", "chat: 1 / 1" in text and "Working for translation but not for coding: 1" in text and "Top it: p/a (4)" in text and "Top ja: none tested yet" in text, text)


test_report()

if __name__ == "__main__":
    print("test_model_kinds: " + ("ok" if not fails else "FAIL " + ", ".join(fails)))
    sys.exit(1 if fails else 0)
