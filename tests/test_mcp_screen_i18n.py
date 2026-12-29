#!/usr/bin/env python3
"""T-1012: every console language has every key of the MCP tools screen, and the server puts it into the page."""
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
LANGS = ["de", "es-419", "fr", "it", "ja", "ko", "pt-BR", "ru", "zh-Hans"]
fails = []


def check(name, cond):
    print(("ok   " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


def load(lang):
    with open(os.path.join(ROOT, "i18n", lang, "console.skills.json"), encoding="utf-8") as fh:
        return {k: v for k, v in json.load(fh).items() if k != "_i18n"}


with open(os.path.join(HOOKS, "agent-console-skills.html"), encoding="utf-8") as fh:
    page = fh.read()
block = {}   # the server translates every data-i18n-json block of the page (MCP screen, "Fix a text")
for text in re.findall(r'<script[^>]*data-i18n-json[^>]*>(.*?)</script>', page, re.S):
    block.update(json.loads(text))
en = load("en")
check("the English catalog is the text of the page", block == en)
used = set(re.findall(r'mt\("([a-z.]+)"\)', page))
check("every key the script asks for exists", all("mcp." + k in en for k in used if not k.endswith(".")))
for lang in LANGS:
    cat = load(lang)
    check("%s has every key and no extra one" % lang, set(cat) == set(en) and all(cat.values()))

import importlib.util
spec = importlib.util.spec_from_file_location("srv", os.path.join(HOOKS, "agent-console-server.py"))
srv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(srv)
out = srv._translate_page(page.encode("utf-8"), os.path.join(HOOKS, "agent-console-skills.html"), "it").decode("utf-8")
check("the Italian page carries the Italian states", '"mcp.working": "Funzionanti"' in out and '"mcp.totry": "Da provare"' in out)
print("OK test_mcp_screen_i18n" if not fails else "%d failure(s)" % len(fails))
sys.exit(1 if fails else 0)
