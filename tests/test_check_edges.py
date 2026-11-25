"""tools/check_edges.py: report relay after: waits without a crossing artifact, temp dirs only."""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import check_edges


def write(relay, folder, name, fields, body="do: x\n"):
    path = os.path.join(relay, folder, name)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("".join("%s: %s\n" % (k, v) for k, v in fields.items()) + body)


relay = tempfile.mkdtemp(prefix="t-edges-")
for folder in check_edges.FOLDERS:
    os.makedirs(os.path.join(relay, folder))
write(relay, "inbox", "010-a.md", {"id": "pkg-010", "after": "", "artifact": "tools/one.py"})
write(relay, "inbox", "011-b.md", {"id": "pkg-011", "after": "010", "needs": "tools/one.py"},
      "do: Need it. Needs artifact: tools/one.py from pkg-010.\n")
write(relay, "later", "012-c.md", {"id": "pkg-012", "after": "010"})
write(relay, "later", "013-d.md", {"id": "pkg-013", "after": "pkg-011, 999", "needs": "tools/two.py"})
write(relay, "running", "014-e.md", {"id": "pkg-014", "after": "pkg-010", "needs": "tools/one.py"})
edges = check_edges.scan(relay)
assert [(e["from"], e["after"]) for e in edges] == [("later/012-c.md", "010"),
                                                    ("later/013-d.md", "011"),
                                                    ("later/013-d.md", "999")], edges
proc = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "check_edges.py"), relay],
                      capture_output=True, text=True, timeout=30)
assert proc.returncode == 0 and "3 false wait(s)" in proc.stdout, proc.stdout
assert "later/013-d.md: after 999 names no crossing artifact" in proc.stdout, proc.stdout
assert "011-b.md" not in proc.stdout, proc.stdout
strict = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "check_edges.py"), relay, "--strict"],
                        capture_output=True, text=True, timeout=30)
assert strict.returncode == 1, strict.stdout
print("PASS check_edges")
