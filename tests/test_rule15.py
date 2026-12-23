"""install-rule15.py removes the old second-brain block from a user CLAUDE.md and never touches the rest."""
import os, subprocess, sys, tempfile, shutil
root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
S = os.path.join(root, "tools", "install-rule15.py")
ok = lambda c, m: (print(("PASS " if c else "FAIL ") + m), c or sys.exit(1))
d = tempfile.mkdtemp()
try:
    f = os.path.join(d, "CLAUDE.md")
    own = "# Mine\r\n\r\n**Second brain path**: `C:\\vault`\r\n"
    open(f, "w", newline="").write(own + "\r\n<!-- KIT:BEGIN second-brain-session -->\r\nold\r\n<!-- KIT:END second-brain-session -->\r\n")
    run = lambda: subprocess.run([sys.executable, S, f], capture_output=True, text=True).stdout
    ok("removed" in run(), "the old block is removed")
    t = open(f, newline="").read()
    ok(t.startswith(own) and "KIT:" not in t, "the user's own lines and line endings stay")
    ok("no old" in run() and open(f, newline="").read() == t, "running it again changes nothing")
    tpl = open(os.path.join(root, "user-level-memory", "CLAUDE.md"), encoding="utf-8").read()
    ok("wiki/hot.md" in tpl and "second-brain-session" not in tpl, "rule 11 of the profile template carries the session rule")
finally:
    shutil.rmtree(d, ignore_errors=True)
print("rule 15 tests OK")
