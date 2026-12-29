#!/usr/bin/env python3
"""T-1053: the profile update never asks GO for the auto-mode block: no script runs it and no page says it is offered."""
import glob
import io
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
fails = []


def read(path):
    return io.open(path, encoding="utf-8", errors="replace").read()


runners = [p for ext in ("*.cmd", "*.ps1") for p in glob.glob(os.path.join(ROOT, ext))]
fails += ["runs the block: " + os.path.basename(p) for p in runners if "auto_mode_block.py\" apply" in read(p) or "auto_mode_block.py apply" in read(p)]
pages = [os.path.join(ROOT, "docs", "manual", "troubleshooting.md"), os.path.join(ROOT, "second-brain-template", "wiki", "kit", "troubleshooting.md")]
pages += glob.glob(os.path.join(ROOT, "i18n", "*", "docs", "manual", "troubleshooting.md"))
for p in pages:
    lines = [ln for ln in read(p).splitlines() if "auto_mode_block.py show" in ln]
    if not lines or "auto_mode_block.py apply" not in lines[0] or "update-my-profile.cmd" in lines[0]:
        fails.append("outdated text: " + os.path.relpath(p, ROOT))
for f in fails:
    print("FAIL  " + f)
print("\n%d failed" % len(fails) if fails else "all ok (%d pages)" % len(pages))
sys.exit(1 if fails else 0)
