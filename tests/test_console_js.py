"""Every script in the console pages must parse: one wrong quote stops the whole page (the Models page went blank in 1.124.52).
Uses node --check when node is installed; skips otherwise."""
import glob, os, re, shutil, subprocess, sys, tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
node = shutil.which("node")
if not node:
    print("ok console_js (skipped: node not installed)")
    sys.exit(0)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from html_scripts import inline_scripts  # noqa: E402
bad = []
checked = 0
for page in sorted(glob.glob(os.path.join(ROOT, "project-template", "Claude", "hooks", "agent-console*.html"))):
    html = open(page, encoding="utf-8").read()
    for i, js in enumerate(inline_scripts(html)):
        checked += 1
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
            f.write(js)
        r = subprocess.run([node, "--check", f.name], capture_output=True, text=True)
        os.unlink(f.name)
        if r.returncode:
            bad.append("%s script %d: %s" % (os.path.basename(page), i, (r.stderr.strip().splitlines() or ["?"])[-1]))
assert not bad, "\n".join(bad)
assert checked >= 110, "only %d scripts were checked (Models page removed: 110 scripts remain)" % checked
print("ok console_js (%d scripts)" % checked)
