"""Tests for tools/reconcile_report.py on a temporary lab and a temporary git repo."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import reconcile_report as rr  # noqa: E402


def g(repo, *a):
    return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True, check=True).stdout.strip()


class ReconcileTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        self.lab, self.kit = t / "lab", t / "kit"
        for f in ("inbox", "running", "done", "later", "abandoned", "outbox", "lease"):
            (self.lab / "Claude" / "relay" / f).mkdir(parents=True)
        self.kit.mkdir()
        g(self.kit, "init", "-q", "-b", "main")
        g(self.kit, "config", "user.email", "t@t")
        g(self.kit, "config", "user.name", "t")
        (self.kit / "a").write_text("1")
        g(self.kit, "add", "a")
        g(self.kit, "commit", "-q", "-m", "base")
        g(self.kit, "branch", "release/stable-1.124.60")
        # pkg-494: committed on a side branch only
        g(self.kit, "checkout", "-q", "-b", "r1/pkg-494")
        (self.kit / "b").write_text("2")
        g(self.kit, "add", "b")
        g(self.kit, "commit", "-q", "-m", "pkg-494: side work")
        self.side = g(self.kit, "rev-parse", "--short", "HEAD")
        # pkg-495: committed on the stable branch
        g(self.kit, "checkout", "-q", "release/stable-1.124.60")
        (self.kit / "c").write_text("3")
        g(self.kit, "add", "c")
        g(self.kit, "commit", "-q", "-m", "pkg-495: on stable")
        self.stable_sha = g(self.kit, "rev-parse", "--short", "HEAD")
        rel = self.lab / "Claude" / "relay"
        (rel / "done" / "494-x.md").write_text("task")
        (rel / "abandoned" / "494-x.md").write_text("task")
        (rel / "outbox" / "494-x.result.md").write_text(f"branch: r1/pkg-494\ncommit: {self.side}\n")
        (rel / "lease" / "494.json").write_text(
            json.dumps({"state": "running", "attempt": 3, "cursor": {"calls": 7}}))
        (rel / "inbox" / "496-y.md").write_text("task")
        (rel / "done" / "495-z.md").write_text("task")

    def tearDown(self):
        self.tmp.cleanup()

    def rows(self):
        r = rr.Report(self.lab, self.kit)
        return {int(x[0]): x for x in (r.row(n) for n in (494, 495, 496, 497))}

    def test_side_branch_package(self):
        r = self.rows()[494]
        self.assertEqual(r[1], "done+abandoned")
        self.assertEqual(r[2:5], ["running", "3", "7"])
        self.assertEqual(r[5], "yes")
        self.assertEqual(r[6], f"r1/pkg-494 {self.side}")
        self.assertEqual(r[8], "no")
        self.assertTrue(r[9].startswith("yes: r1/pkg-494"))

    def test_stable_package_found_by_grep(self):
        r = self.rows()[495]
        self.assertEqual(r[1], "done")
        self.assertEqual(r[5], "no")
        self.assertTrue(r[7].startswith(self.stable_sha))
        self.assertEqual(r[8], "yes")
        self.assertTrue(r[9].startswith("no"))

    def test_missing_package(self):
        r = self.rows()[497]
        self.assertEqual(r[1], "none")
        self.assertEqual(r[2:5], ["-", "-", "-"])
        self.assertEqual((r[7], r[8]), ("-", "-"))
        self.assertEqual(self.rows()[496][1], "inbox")

    def test_cli_prints_table(self):
        p = subprocess.run([sys.executable, str(Path(rr.__file__)), str(self.lab), str(self.kit),
                            "--from", "494", "--to", "496"], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        lines = [ln for ln in p.stdout.splitlines() if ln.startswith("| 49")]
        self.assertEqual(len(lines), 3)

    def test_bad_lab(self):
        p = subprocess.run([sys.executable, str(Path(rr.__file__)), str(self.lab / "nope"), str(self.kit)],
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 2)


if __name__ == "__main__":
    unittest.main()
