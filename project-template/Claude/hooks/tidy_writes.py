#!/usr/bin/env python3
"""tidy_writes.py - T-1052: the kit writes only in its own folders of a project (Claude/, .claude/).

claude_lab(path): a --lab given as the project folder means its Claude/ folder.
tidy(project): moves the files the kit had written beside Claude/ into it. Only the known kit names; nothing is deleted or
overwritten (a second copy goes to Claude/_misplaced/). Returns one line, '' when there was nothing to move."""
import os
import shutil

MOVES = {"data/model-keeper.json": "data/model-keeper.json", "data/model-listing-meta.json": "data/model-listing-meta.json",
         "plan/FEEDBACK-FROM-COD.md": "plan/FEEDBACK-FROM-COD.md", "plan/PROBLEMS-FROM-COD.md": "plan/PROBLEMS-FROM-COD.md",
         "HANDOFF.md": "docs/HANDOFF.md"}
RELAY = ("inbox", "running", "done", "outbox", "lease", "abandoned")


def claude_lab(path):
    nested = os.path.join(path, "Claude")
    if os.path.basename(os.path.normpath(path)).lower() != "claude" and os.path.isdir(nested):
        return nested
    return path


def _found(project):
    """(relative path, wanted place under Claude/)."""
    for rel, dest in MOVES.items():
        if os.path.isfile(os.path.join(project, rel)):
            yield rel, dest
    for folder in RELAY:   # a stray mailbox is parked, never merged into the live one
        for base, _dirs, names in os.walk(os.path.join(project, "relay", folder)):
            for name in names:
                rel = os.path.relpath(os.path.join(base, name), project).replace("\\", "/")
                yield rel, "_misplaced/" + rel


def tidy(project):
    lab = os.path.join(project, "Claude")
    if not os.path.isdir(lab) or os.path.isfile(os.path.join(project, "tools", "model_keeper.py")):   # the kit's own folder
        return ""
    moved = 0
    for rel, dest in list(_found(project)):
        target = os.path.join(lab, *dest.split("/"))
        if os.path.exists(target):
            target = os.path.join(lab, "_misplaced", *rel.split("/"))
        n = 1
        while os.path.exists(target):
            n += 1
            target = os.path.join(lab, "_misplaced", "%d" % n, *rel.split("/"))
        try:
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.move(os.path.join(project, *rel.split("/")), target)
            moved += 1
        except OSError:
            pass   # busy: moved at the next update
    if not moved:
        return ""
    for folder in ["relay/" + f for f in RELAY] + ["relay", "plan", "data"]:
        try:
            os.rmdir(os.path.join(project, *folder.split("/")))   # only when empty
        except OSError:
            pass
    return "Kit files that were outside the Claude folder: %d moved inside it (nothing deleted)." % moved
