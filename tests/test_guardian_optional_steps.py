#!/usr/bin/env python3
"""1.124.66: optional guardian steps get valid arguments, never stall the queue; watchdog hides its console."""
import os
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TOOLS = os.path.join(ROOT, "tools")
sys.path.insert(0, TOOLS)
import pipeline_guardian as pg  # noqa: E402


class OptionalSteps(unittest.TestCase):
    def setUp(self):
        self.lab = os.path.join(tempfile.mkdtemp(prefix="guardian-optional-"), "Claude")
        os.makedirs(os.path.join(self.lab, "scratch"))

    def test_dc_auto_skipped_without_proposal(self):
        self.assertIsNone(pg.resolve_component("dc_auto", self.lab)[1])

    def test_dc_auto_gets_the_lab_when_proposal_exists(self):
        with open(os.path.join(self.lab, "scratch", "T-028-proposal.md"), "w") as f:
            f.write("x")
        cmd = pg.resolve_component("dc_auto", self.lab)[1]
        self.assertEqual(cmd[-1], self.lab)

    def test_brain_hot_command_has_no_lab_flag(self):
        cmd = pg.resolve_component("brain_hot_update", self.lab)[1]
        self.assertIsNotNone(cmd)
        self.assertNotIn("--lab", cmd)

    def test_brain_hot_accepts_lab_flag_from_older_guardians(self):
        r = subprocess.run([sys.executable, os.path.join(TOOLS, "brain_hot.py"), "--lab", self.lab,
                            "--home", os.path.join(self.lab, "home")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_optional_failures_do_not_stall(self):
        results = [{"name": "dc_auto", "result": "failed (rc=2)"},
                   {"name": "brain_hot_update", "result": "failed (rc=2)"}]
        self.assertEqual(pg.failure_fingerprint(results), "")
        results.append({"name": "watchdog", "result": "failed (rc=1)"})
        self.assertNotEqual(pg.failure_fingerprint(results), "")


class WatchdogWindow(unittest.TestCase):
    def test_cod_run_has_no_console_window(self):
        src = open(os.path.join(TOOLS, "watchdog.py"), encoding="utf-8").read()
        m = re.search(r'kw\["creationflags"\] = ([^#\n]+)#', src)
        self.assertTrue(m)
        flags = eval(m.group(1))
        self.assertTrue(flags & 0x08000000, "CREATE_NO_WINDOW missing")
        self.assertFalse(flags & 0x00000008, "DETACHED_PROCESS shows child consoles")


if __name__ == "__main__":
    unittest.main(verbosity=2)
