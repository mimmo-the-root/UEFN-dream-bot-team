#!/usr/bin/env python3
"""pkg-417: provider catalog and the keeper's free-only allowlist."""
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import model_catalog as mc  # noqa: E402
import model_keeper as mk  # noqa: E402

CATALOG_PATH = os.path.join(ROOT, "data", "provider-catalog.json")


def catalog():
    with open(CATALOG_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def keeper_free(provider, model):
    answer = mk.is_free(provider, model)
    return answer[0] if isinstance(answer, tuple) else bool(answer)


def test_free_suffix_ids():
    for provider, model in (("openrouter", "qwen/qwen3-coder:free"), ("kilo", "qwen/qwen3-coder:free"), ("airforce", "grok-4.1-mini:free")):
        assert mc.is_free(provider, model) is True, (provider, model)


def test_known_paid_zai_non_flash():
    assert mc.is_free("zai", "glm-4.6") is False
    assert mc.is_free("zai", "glm-4.5") is False


def test_unknown_price_is_not_free():
    assert mc.is_free("zai", "totally-unknown-model") is False
    assert mc.is_free("never-seen-provider", "anything") is False
    assert keeper_free("never-seen-provider", "anything") is False


def test_keeper_uses_catalog_rules():
    assert keeper_free("zai", "glm-4.7-flash") is True
    assert keeper_free("zai", "glm-4.6") is False
    assert keeper_free("openrouter", "qwen/qwen3-coder:free") is True


def test_catalog_shape():
    data = catalog()
    for name in ("gemini", "zai", "nvidia", "openrouter", "kilo"):
        assert name in data, name
    for name, entry in data.items():
        assert str(entry.get("base_url", "")).startswith("https://"), name
        auth = entry.get("auth") or {}
        assert isinstance(auth, dict) and auth.get("type"), name
        if "key_env" in auth:
            assert re.fullmatch(r"[A-Z][A-Z0-9_]*", auth["key_env"]), name
        assert isinstance(entry.get("free_rule"), str) and entry["free_rule"], name
        assert isinstance(entry.get("paid_patterns"), list), name


def test_keeper_gets_catalog_wiring():
    rows = [row for row in mk.catalog_entries(catalog()) if row["provider"] == "zai"]
    assert rows and rows[0]["entry"]["base_url"] == "https://api.z.ai/api/paas/v4"
    assert rows[0]["entry"]["auth"]["key_env"] == "ZAI_API_KEY"


def test_no_key_value_in_catalog():
    with open(CATALOG_PATH, encoding="utf-8") as handle:
        text = handle.read()
    patterns = (
        r"\bsk-(?:ant-)?[A-Za-z0-9_-]{24,}\b",
        r"\bAIza[0-9A-Za-z_-]{35}\b",
        r"\bnvapi-[A-Za-z0-9_-]{20,}\b",
        r"\bghp_[A-Za-z0-9]{30,}\b",
        r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b",
        r"\bAKIA[0-9A-Z]{16}\b",
        r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----",
    )
    for pattern in patterns:
        assert re.search(pattern, text) is None, pattern


def main():
    fails = []
    for fn in (test_free_suffix_ids, test_known_paid_zai_non_flash, test_unknown_price_is_not_free,
               test_keeper_uses_catalog_rules, test_keeper_gets_catalog_wiring, test_catalog_shape, test_no_key_value_in_catalog):
        try:
            fn()
            print("ok    " + fn.__name__)
        except (AssertionError, OSError, ValueError) as exc:
            fails.append(fn.__name__)
            print("FAIL  " + fn.__name__ + " | " + str(exc))
    print("test_provider_catalog: %s" % ("FAIL " + ", ".join(fails) if fails else "ok"))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
