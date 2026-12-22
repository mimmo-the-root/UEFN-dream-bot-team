#!/usr/bin/env python3
"""T-144 acceptance: installed skills page, live switch, router and settings fixture."""
import importlib.util
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SERVER = ROOT / "project-template" / "Claude" / "hooks" / "agent-console-server.py"
PAGE = ROOT / "project-template" / "Claude" / "hooks" / "agent-console-skills.html"


def ok(condition, message):
    print(("PASS " if condition else "FAIL ") + message)
    if not condition:
        sys.exit(1)


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def free_port():
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()
    return port


def test_catalog():
    builder = load_module("build_skills_catalog_t144", ROOT / "tools" / "build_skills_catalog.py")
    catalog = builder.build(ROOT)
    tiers = json.loads((ROOT / "data" / "tiers.json").read_text(encoding="utf-8"))
    expected = tiers["coverage"].get("skills_total", tiers["coverage"]["total_items"])
    ok(catalog["count"] == expected == len(list((ROOT / "user-level-skills").rglob("SKILL.md"))),"catalog count matches tiers.json (%d)" % expected)
    html = PAGE.read_text(encoding="utf-8")
    match = re.search(r'<template id="installed-skills" data-catalog="(.*?)"></template>', html, re.S)
    ok(match is not None, "page embeds the installed-skills catalog")
    embedded = json.loads(__import__("html").unescape(match.group(1)))
    ok(embedded == catalog, "embedded catalog equals catalog built from filesystem")
    rows = embedded["rows"]
    bad = []
    for row in rows:
        text = json.dumps(row, ensure_ascii=False).lower()
        if (not all(row.get(k) for k in ("key", "name", "tier", "release", "path"))
                or row["tier"] not in ("T1", "T2", "T3")
                or not (ROOT / row["path"]).is_file()
                or any(word in text for word in ("placeholder", "sample", "tbd", "todo"))):
            bad.append(row.get("key"))
    ok(not bad, "no placeholder rows in %d skills (%s)" % (len(rows), bad[:5]))
    ok(len({row["key"] for row in rows}) == len(rows), "every installed skill has a unique switch key")
    ok('["catalog","Installed"' in html and 'id="pn-catalog"' in html, "page has an Installed tab and pane")
    ok('cfgPost({key:"skills.disabled", value:next})' in html, "page writes skills.disabled through /config")


def test_live_switch_and_router():
    with tempfile.TemporaryDirectory(prefix="pkg335-") as tmp:
        project = Path(tmp)
        config = project / "Claude" / "config"
        config.mkdir(parents=True)
        (config / "kit-settings.json").write_text(json.dumps({"skills": {"disabled": []}}, indent=2), encoding="utf-8", newline="\n")
        port = free_port()
        env = dict(os.environ, CLAUDE_PROJECT_DIR=str(project), UEFN_FAB_LAB=str(project), KIT_GLOBAL_SETTINGS=str(project / "global.json"), UEFN_SKILLS_DIR=str(project / "skills"))
        server = subprocess.Popen([sys.executable, str(SERVER), str(port)], env=env,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        base = "http://127.0.0.1:%d" % port
        try:
            ready = False
            for _ in range(50):
                try:
                    urllib.request.urlopen(base + "/session", timeout=1).close()
                    ready = True
                    break
                except Exception:
                    time.sleep(0.2)
            ok(ready, "console server started with the fixture project")
            with urllib.request.urlopen(base + "/skills", timeout=10) as response:
                page = response.read().decode("utf-8")
                ok(response.status == 200, "Skills page answers 200")
                ok('id="installed-skills"' in page, "served page includes the installed-skills catalog")
            with urllib.request.urlopen(base + "/config", timeout=10) as response:
                setting = [s for s in json.load(response)["settings"] if s["key"] == "skills.disabled"]
            ok(len(setting) == 1 and setting[0]["default"] == [], "config exposes skills.disabled")
            body = json.dumps({"key": "skills.disabled", "value": ["console-ui"]}).encode("utf-8")
            request = urllib.request.Request(base + "/config", data=body, method="POST",
                                             headers={"Content-Type": "application/json", "X-Router-Action": "1"})
            with urllib.request.urlopen(request, timeout=10) as response:
                answer = json.load(response)
            ok(answer.get("ok") is True, "page-style config POST saved the switch")
            written = json.loads((config / "kit-settings.json").read_text(encoding="utf-8"))
            ok(written["skills"]["disabled"] == ["console-ui"], "fixture settings file records the switch")
            os.environ["CLAUDE_PROJECT_DIR"] = str(project)
            os.environ["KIT_GLOBAL_SETTINGS"] = str(project / "global.json")
            router = load_module("dream_router_t144", ROOT / "user-level-hooks" / "dream_router.py")
            ok(router.lookup_tier("console-ui") == "OFF", "router returns OFF for the switched-off skill")
            ok(router.lookup_tier("genre/survival") == "T1", "genre subskills still use their genre tier")
        finally:
            server.terminate()
            try:
                server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server.kill()


if __name__ == "__main__":
    for test in (test_catalog, test_live_switch_and_router):
        test()
    print("PASS console_skills_page: 2/2 cases")
