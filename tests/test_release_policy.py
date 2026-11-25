#!/usr/bin/env python3
"""docs/RELEASE-POLICY.md exists, is linked from the relay docs, and its protected files exist."""
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
fails = []


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as handle:
        return handle.read()


policy = read("docs", "RELEASE-POLICY.md")
for rel in ("project-template/Claude/relay/RELAY-README.md",
            "project-template/Claude/relay/OPENCODE-WORKER.md"):
    if "RELEASE-POLICY.md" not in read(*rel.split("/")):
        fails.append("%s does not link docs/RELEASE-POLICY.md" % rel)

section = policy.split("## Protected files", 1)
if len(section) < 2:
    fails.append("no Protected files section")
else:
    body = section[1].split("\n## ", 1)[0]
    names = re.findall(r"`([^`]+)`", body)
    if not names:
        fails.append("protected list is empty")
    for name in names:
        candidates = [name, "project-template/" + name]
        if not any(os.path.exists(os.path.join(ROOT, c)) for c in candidates):
            fails.append("protected file does not exist: " + name)
for word in ("stable", "cherry-pick", "tag", "rollback", "Lab"):
    if word.lower() not in policy.lower():
        fails.append("policy misses: " + word)

for f in fails:
    print("FAIL " + f)
print("%d failure(s)" % len(fails) if fails else "ok test_release_policy")
sys.exit(1 if fails else 0)
