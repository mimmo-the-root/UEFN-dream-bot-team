#!/usr/bin/env python3
"""T-862: archive retention and the console's "last tidy-up". Temp folders and a fake date only."""
import importlib.util
import json
import os
import shutil
import sys
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
sys.path[:0] = [HOOKS, os.path.join(ROOT, "tools")]
import cleanup  # noqa: E402

DAY = 86400
T0 = time.mktime((2030, 1, 10, 12, 0, 0, 0, 0, -1))   # the fake "today"


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="retention-")
        self.lab = os.path.join(self.tmp, "Claude")
        os.makedirs(self.lab)
        self.env = os.environ.get("KIT_GLOBAL_SETTINGS")
        os.environ["KIT_GLOBAL_SETTINGS"] = os.path.join(self.tmp, "no-global.json")

    def tearDown(self):
        if self.env is None:
            os.environ.pop("KIT_GLOBAL_SETTINGS", None)
        else:
            os.environ["KIT_GLOBAL_SETTINGS"] = self.env
        shutil.rmtree(self.tmp, ignore_errors=True)

    def put(self, rel, text=""):
        p = os.path.join(self.lab, *rel.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        return p

    def has(self, rel):
        return os.path.exists(os.path.join(self.lab, *rel.split("/")))

    def settings(self, days):
        self.put("config/kit-settings.json", json.dumps({"pipeline": {"archive_retention_days": days}}))

    def archive_one(self, when=T0):
        """A real run that archives one stale lease; returns its path inside the lab."""
        self.put("relay/lease/5.json", json.dumps({"state": "done"}))
        res = cleanup.self_clean(self.lab, apply=True, now=when)
        self.assertEqual(["5.json"], res["leases"], res)
        return "relay/archive/self-clean/%s/lease/5.json" % time.strftime("%Y%m%d-%H%M%S", time.localtime(when))


class Retention(Base):
    def test_default_keeps_29_days_and_deletes_after_30(self):
        kept = self.archive_one()
        self.assertEqual([], cleanup.self_clean(self.lab, apply=True, now=T0 + 29 * DAY)["pruned"])
        self.assertTrue(self.has(kept))
        res = cleanup.self_clean(self.lab, apply=True, now=T0 + 31 * DAY)
        self.assertEqual(1, len(res["pruned"]), res)
        self.assertEqual([], res["errors"])
        self.assertFalse(self.has(os.path.dirname(os.path.dirname(kept))))

    def test_setting_changes_the_age(self):
        self.settings(3)
        kept = self.archive_one()
        cleanup.self_clean(self.lab, apply=True, now=T0 + 4 * DAY)
        self.assertFalse(self.has(kept))

    def test_zero_keeps_forever(self):
        self.settings(0)
        kept = self.archive_one()
        cleanup.self_clean(self.lab, apply=True, now=T0 + 4000 * DAY)
        self.assertTrue(self.has(kept))

    def test_broken_settings_file_keeps_everything(self):
        kept = self.archive_one()
        self.put("config/kit-settings.json", "{ not json")
        cleanup.self_clean(self.lab, apply=True, now=T0 + 4000 * DAY)
        self.assertTrue(self.has(kept))

    def test_dry_run_deletes_nothing(self):
        kept = self.archive_one()
        res = cleanup.self_clean(self.lab, apply=False, now=T0 + 31 * DAY)
        self.assertEqual(1, len(res["pruned"]))
        self.assertTrue(self.has(kept))

    def test_only_what_self_clean_archived_is_deleted(self):
        kept = self.archive_one()
        stamp = os.path.dirname(os.path.dirname(kept))
        added = stamp + "/my-note.txt"                                   # put there by hand
        old = "relay/archive/self-clean/20200101-000000/inbox/1.md"      # no manifest
        other = "relay/archive/20200101-000000/2.md"                     # not a self-clean archive
        outside = "relay/done/3.md"
        for rel in (added, old, other, outside):
            self.put(rel, "mine")
        self.put(stamp + "/manifest.json", json.dumps({"files": ["lease/5.json", "../../../done/3.md"]}))
        cleanup.self_clean(self.lab, apply=True, now=T0 + 31 * DAY)
        self.assertFalse(self.has(kept))
        for rel in (added, old, other, outside):
            self.assertTrue(self.has(rel), rel)


class Console(Base):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("console_server_t862", os.path.join(HOOKS, "agent-console-server.py"))
        cls.srv = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.srv)

    def test_never_run(self):
        self.assertIsNone(self.srv._last_self_clean(self.lab))

    def test_last_run_is_shown_with_non_zero_counts_only(self):
        self.archive_one()
        got = self.srv._last_self_clean(self.lab)
        self.assertEqual({"leases": 1}, got["counts"])
        self.assertTrue(got["when"].startswith("2030-01-10"), got)
        cleanup.self_clean(self.lab, apply=True, now=T0 + DAY)
        self.assertEqual({}, self.srv._last_self_clean(self.lab)["counts"])

    def test_panel_has_a_text_for_every_count(self):
        with open(os.path.join(HOOKS, "console_problems_panel.js"), encoding="utf-8") as f:
            js = f.read()
        for key in cleanup.self_clean(os.path.join(self.tmp, "none")):
            self.assertIn('"console.problems.tidy.%s"' % key, js)
        for lang in ("en", "it"):
            with open(os.path.join(ROOT, "i18n", lang, "console.json"), encoding="utf-8") as f:
                cat = json.load(f)
            self.assertIn("console.problems.tidy.pruned", cat)
            self.assertIn("console.settings.pipeline.archive_retention_days.help", cat)


if __name__ == "__main__":
    unittest.main()
