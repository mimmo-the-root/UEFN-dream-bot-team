#!/usr/bin/env python3
"""T-851: claiming a package sets every task it covers to In progress; giving it back restores the rows; Done is never touched."""
import os, shutil, sys, tempfile

root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(root, "project-template", "Claude", "hooks"))
import relay_lease as rl

HEAD = "| ID | Feature | Status | Acceptance criteria | Priority | Release | Kind | Source |\r\n|---|---|---|---|---|---|---|---|\r\n"
ROWS = [("T-001", "a \\| b", "To do - waits for the reviewers gate"), ("T-002", "b", "Blocked - needs a look"), ("T-003", "c", "Done - ok"),
        ("T-004", "d", "Planned"), ("T-005", "e", "To do"), ("T-006", "f", "In progress - 40% - mine")]


def main():
    d = tempfile.mkdtemp()
    try:
        for sub in ("docs", "relay/inbox", "relay/running", "relay/done", "relay/outbox", "logs"):
            os.makedirs(os.path.join(d, sub))
        road = os.path.join(d, "docs", "ROADMAP.md")
        before = HEAD + "".join("| %s | %s | %s | x | P0 | P0-R1 | bug | |\r\n" % r for r in ROWS)
        open(road, "wb").write(before.encode("utf-8"))

        def status():
            return {l.split("|")[1].strip(): l.split("|")[-7].strip() for l in open(road, "rb").read().decode().split("\r\n")[2:] if l}

        name = "700-t-001-gate.md"
        with open(os.path.join(d, "relay", "running", name), "w", encoding="utf-8") as f:
            f.write("id: pkg-700\ntitle: gate of T-002, T-003\ndo: covers: T-004 and T-006. Mentions T-005 only.\n")
        assert rl.covered_tasks(d, name) == ["T-001", "T-002", "T-003", "T-004", "T-006"]
        lease = rl.claim(d, name, "cod", pid=0, now=1000)
        now = status()
        for tid in ("T-001", "T-002", "T-004"):
            assert now[tid] == "In progress - 10% - claimed by cod (pkg-700)", now
        assert now["T-003"] == "Done - ok" and now["T-005"] == "To do" and now["T-006"] == "In progress - 40% - mine", now
        assert sorted(lease["rows"]) == ["T-001", "T-002", "T-004"]
        lease = rl.claim(d, name, "cod", pid=0, now=1001)   # claimed again: the old cells are not lost
        assert lease["rows"]["T-002"] == "Blocked - needs a look", lease
        assert not os.path.exists(road + ".lock")

        rl._requeue(d, name, rl.read_lease(d, name), 2000, "test")
        assert os.path.isfile(os.path.join(d, "relay", "inbox", name))
        after = open(road, "rb").read().decode()
        assert sorted(after.split("\r\n")) == sorted(before.split("\r\n")), after   # every cell back, line ends kept
        assert "rows" not in rl.read_lease(d, name)

        # abandoned after the last attempt: rows go back too; a row the worker closed stays as the worker wrote it
        os.replace(os.path.join(d, "relay", "inbox", name), os.path.join(d, "relay", "running", name))
        rl.claim(d, name, "cod", pid=0, now=3000)
        s = open(road, "rb").read().decode().replace("In progress - 10% - claimed by cod (pkg-700) | x | P0 | P0-R1 | bug | |\r\n| T-004",
                                                     "Blocked - worker says why | x | P0 | P0-R1 | bug | |\r\n| T-004", 1)
        open(road, "wb").write(s.encode())
        closed = [t for t, c in status().items() if c == "Blocked - worker says why"]
        assert len(closed) == 1, status()
        lease = rl.read_lease(d, name)
        lease["attempt"] = rl.MAX_ATTEMPTS
        assert "abandoned" in rl._requeue(d, name, lease, 4000, "test")
        now = status()
        assert now[closed[0]] == "Blocked - worker says why" and now["T-004"] == "Planned", now

        # a task also covered by another running package stays In progress
        for n in ("701-t-005-a.md", "702-t-005-b.md"):
            open(os.path.join(d, "relay", "running", n), "w").write("id: x\ntitle: x\ndo: x\n")
        rl.claim(d, "701-t-005-a.md", pid=0, now=5000)
        rl.claim(d, "702-t-005-b.md", pid=0, now=5000)
        rl._requeue(d, "701-t-005-a.md", rl.read_lease(d, "701-t-005-a.md"), 6000, "test")
        assert status()["T-005"].startswith("In progress"), status()
        print("claim status tests OK")
    finally:
        shutil.rmtree(d, ignore_errors=True)


if __name__ == "__main__":
    main()
