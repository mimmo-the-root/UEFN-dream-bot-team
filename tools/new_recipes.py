#!/usr/bin/env python3
"""new_recipes.py - the recipes proven since the last published version, saved for the console's "Editor tools" tab.

  python tools/new_recipes.py               compare recipes.json with the one of the last release tag
  python tools/new_recipes.py --published   empty the list (publish.ps1: they are going out now)

Writes project-template/Claude/hooks/recipes-release.json: {"since": tag, "new": {recipe key: status it had at the tag}}."""
import json
import os
import subprocess
import sys

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
REL = "user-level-skills/mcp-tool-contracts/references/areas/recipes.json"
OUT = os.path.join(REPO, "project-template", "Claude", "hooks", "recipes-release.json")


def new_since(now, old):
    return {k: (old.get(k) or {}).get("status") or "unverified" for k, v in sorted(now.items())
            if v.get("status") == "proven" and (old.get(k) or {}).get("status") != "proven"}


def git(*args):
    return subprocess.run(["git", "-C", REPO] + list(args), capture_output=True, text=True, encoding="utf-8", check=True).stdout


def build(published=False):
    try:
        tag = git("describe", "--tags", "--abbrev=0").strip()
        old = json.loads(git("show", "%s:%s" % (tag, REL)))
    except (OSError, subprocess.CalledProcessError, ValueError):
        return None   # no git or no release yet: leave the file as it is
    with open(os.path.join(REPO, REL), encoding="utf-8") as f:
        now = json.load(f)
    data = {"since": tag, "new": {} if published else new_since(now, old)}
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
        f.write("\n")
    return data


if __name__ == "__main__":
    d = build("--published" in sys.argv)
    print("new_recipes: %s" % ("no release tag, nothing written" if d is None else "%d new since %s" % (len(d["new"]), d["since"])))
