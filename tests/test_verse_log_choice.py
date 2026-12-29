#!/usr/bin/env python3
"""T-1021 (B-029): the Verse test reader reads the game log, never the version-control log. Temp folders only."""
import os
import sys
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "project-template", "Claude", "hooks"))
import verse_tests  # noqa: E402

base = tempfile.mkdtemp(prefix="t1021-")
os.environ["LOCALAPPDATA"] = base


def put(rel, text, age):
    path = os.path.join(base, *rel.split("/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)
    t = time.time() - age
    os.utime(path, (t, t))


E, G = "UnrealEditorFortnite/Saved/Logs/", "FortniteGame/Saved/Logs/"
put(E + "Lore.log", "lore", 1)
put(E + "urc-vscode-plugin.log", "urc", 2)
put(E + "UnrealRevisionControl.log", "urc", 3)
put(E + "UnrealEditorFortnite.log", "editor", 50)
put(G + "FortniteLauncher.log", "launcher", 4)
put(G + "FortniteGame.log", "[KIT-TEST] DONE pass=1 fail=0", 100)
names = [p.name for p in verse_tests.find_uefn_logs()]
ok = names[:1] == ["FortniteGame.log"] and set(names) == {"FortniteGame.log", "UnrealEditorFortnite.log"}
print(("ok    " if ok else "FAIL  ") + "the log with the test lines first, no version-control or launcher log | %s" % names)
put(G + "FortniteGame.log", "no tests here", 100)
names2 = [p.name for p in verse_tests.find_uefn_logs()]
ok2 = names2[:1] == ["UnrealEditorFortnite.log"]
print(("ok    " if ok2 else "FAIL  ") + "with no test lines the newest game or editor log | %s" % names2)
sys.exit(0 if ok and ok2 else 1)
