#!/usr/bin/env python3
"""Move test-written lines (fake models) out of a router-calls.jsonl. Dry-run by default; --apply keeps a .bak copy.
Usage: clean_router_log.py <router-calls.jsonl> [--apply]"""
import json, os, shutil, sys

TEST_MODELS = {"fake-free", "claude-plan/claude-x", "ok/good-coder-model", "ok/pinned-model", "local-safety"}


def split(lines):
    keep, gone = [], []
    for ln in lines:
        try:
            model = json.loads(ln).get("model")
        except Exception:
            model = None
        (gone if model in TEST_MODELS else keep).append(ln)
    return keep, gone


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    apply = "--apply" in argv
    if len(args) != 1 or not os.path.isfile(args[0]):
        print("usage: clean_router_log.py <router-calls.jsonl> [--apply]")
        return 2
    path = args[0]
    with open(path, encoding="utf-8", newline="") as f:
        lines = [ln.rstrip("\r\n") for ln in f if ln.strip()]
    keep, gone = split(lines)
    print("%d of %d lines are test lines%s" % (len(gone), len(lines), "" if apply else " (dry-run, nothing changed; use --apply)"))
    if not apply or not gone:
        return 0
    shutil.copyfile(path, path + ".bak")
    side = os.path.join(os.path.dirname(os.path.abspath(path)), "router-calls.test-removed.jsonl")
    with open(side, "a", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(gone) + "\n")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(keep) + ("\n" if keep else ""))
    print("moved %d lines to %s; backup %s.bak" % (len(gone), side, path))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
