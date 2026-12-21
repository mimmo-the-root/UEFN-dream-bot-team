#!/usr/bin/env python3
"""CodeQL js/incomplete-html-attribute-sanitization: every HTML-escaping helper of the console pages must also escape the double
quote, because its result is put inside attributes (title="...", data-id="..."). Static check on the page sources."""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
DEF = re.compile(r"(?:const|let|var|function)\s+(esc[A-Za-z0-9_]*|inlineEsc)\b")
fails, seen = [], 0
for path in sorted(glob.glob(os.path.join(HOOKS, "agent-console*.html"))):
    lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
    for i, ln in enumerate(lines):
        m = DEF.search(ln)
        if not m or "replace(" not in " ".join(lines[i:i + 3]):
            continue
        seen += 1
        block = " ".join(lines[i:i + 3])
        if "&quot;" not in block and "\\\"" not in block:
            fails.append("%s:%d %s" % (os.path.basename(path), i + 1, m.group(1)))
print("checked %d escape helpers" % seen)
if fails:
    print("FAIL helpers that do not escape the double quote:")
    for f in fails:
        print("  " + f)
    sys.exit(1)
print("ok console escape helpers escape the double quote")
