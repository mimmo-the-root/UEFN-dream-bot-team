"""T-819: tools/learn_from_runs.py groups repeated failures from real run files, reads only, writes one draft."""
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools", "learn_from_runs.py")


def put(root, rel, text, mtime=None):
    path = os.path.join(root, *rel.split("/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    if mtime:
        os.utime(path, (mtime, mtime))
    return path


def snapshot(root):
    out = {}
    for base, _, names in os.walk(root):
        for n in names:
            with open(os.path.join(base, n), "rb") as f:
                out[os.path.relpath(os.path.join(base, n), root).replace("\\", "/")] = f.read()
    return out


class LearnFromRuns(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.lab = self.tmp.name

    def run_script(self):
        r = subprocess.run([sys.executable, SCRIPT, "--lab", self.lab], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(os.path.join(self.lab, "plan", "LEARNING-DRAFT.md"), encoding="utf-8") as f:
            return r.stdout, f.read()

    def test_repeated_failure_has_count_evidence_and_proposal(self):
        put(self.lab, "relay/outbox/1-a.result.md", "# a\nmv refused by permissions\n")
        put(self.lab, "relay/done/2-b.result.md", "# b\nok\nthis command requires approval\n")
        out, draft = self.run_script()
        self.assertIn("## Command refused by permissions (2 files)", draft)
        self.assertIn("relay/outbox/1-a.result.md:2", draft)
        self.assertIn("relay/done/2-b.result.md:3", draft)
        self.assertIn("Proposal (", draft)
        self.assertIn("groups: 1", out)

    def test_single_occurrence_and_clean_lines_are_not_reported(self):
        put(self.lab, "relay/outbox/1-a.result.md", "mv refused by permissions\nmv refused by permissions\n")
        put(self.lab, "relay/outbox/2-b.result.md", "privacy_scan: clean\n0 failures\n")
        out, draft = self.run_script()
        self.assertIn("groups: 0", out)
        self.assertNotIn("## Command refused", draft)

    def test_same_failing_test_is_its_own_group(self):
        put(self.lab, "relay/outbox/1-a.result.md", "412/413; test_relay_plan.py fails\n")
        put(self.lab, "plan/PROBLEMS-X.md", "FAIL  test_relay_plan.py\n")
        _, draft = self.run_script()
        self.assertIn("## Failing test test_relay_plan.py (2 files)", draft)

    def test_only_the_newest_50_results_are_read(self):
        for i in range(52):
            text = "request timed out\n" if i < 2 else "fine\n"
            put(self.lab, "relay/outbox/%d-x.result.md" % i, text, mtime=1000000 + i)
        out, _ = self.run_script()
        self.assertIn("results read: 50", out)
        self.assertIn("groups: 0", out)

    def test_read_only_and_no_personal_data(self):
        line = "timed out in C:\\Users\\someone\\kit for a.person@example.com\n"
        put(self.lab, "relay/outbox/1-a.result.md", line)
        put(self.lab, "relay/outbox/2-b.result.md", line)
        before = snapshot(self.lab)
        _, draft = self.run_script()
        after = snapshot(self.lab)
        after.pop("plan/LEARNING-DRAFT.md")
        self.assertEqual(before, after)
        self.assertNotIn("someone", draft)
        self.assertNotIn("a.person", draft)
        self.assertIn("***anonymized***", draft)


if __name__ == "__main__":
    unittest.main()
