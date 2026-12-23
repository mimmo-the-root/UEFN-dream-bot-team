"""Removes the old KIT block 'second-brain-session' from the user's CLAUDE.md: its text is now part of rule 11
(base-rules block). Never touches anything outside the block.
usage: install-rule15.py <CLAUDE.md>"""
import os, re, sys
dst = sys.argv[-1]
if not os.path.isfile(dst):
    sys.exit(0)
raw = open(dst, encoding="utf-8", newline="").read()
new, n = re.subn(r"(\r?\n)*<!-- KIT:BEGIN second-brain-session -->.*?<!-- KIT:END second-brain-session -->", "", raw, flags=re.S)
if n:
    open(dst, "w", encoding="utf-8", newline="").write(new)
print("  old second-brain block removed" if n else "  no old second-brain block")
