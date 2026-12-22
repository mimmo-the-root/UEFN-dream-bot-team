import json, os, sys, tempfile, unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import auto_mode_block as am

KIT, LAB = "C:/kit", "C:/lab/Content"


class AutoModeBlock(unittest.TestCase):
    def test_new_block_starts_with_defaults_and_removes_cleanly(self):
        old = {"model": "x"}
        new = am.merge(old, KIT, LAB)
        for name in am.LISTS:
            self.assertEqual(new["autoMode"][name][0], "$defaults")
            self.assertEqual(new["autoMode"][name][-1], am.END)
        self.assertEqual(am.strip(new), old)

    def test_user_entries_kept_and_restored(self):
        old = {"autoMode": {"environment": ["$defaults", "mine"], "allow": ["only mine"], "soft_deny": [], "classifyAllShell": True}}
        new = am.merge(old, KIT)
        self.assertEqual(new["autoMode"]["environment"][:2], ["$defaults", "mine"])
        self.assertIn("only mine", new["autoMode"]["allow"])
        self.assertTrue(new["autoMode"]["classifyAllShell"])
        self.assertEqual(am.strip(new), old)

    def test_merge_twice_is_the_same_and_user_edit_after_block_survives(self):
        once = am.merge({}, KIT, LAB)
        self.assertEqual(am.merge(once, KIT, LAB), once)
        once["autoMode"]["allow"].append("added later")
        self.assertEqual(am.strip(once)["autoMode"]["allow"], ["added later"])

    def test_broken_marker_refused(self):
        with self.assertRaises(ValueError):
            am.merge({"autoMode": {"allow": [am.BEGIN, "x"]}}, KIT)

    def run_main(self, text, cmd, answer, check=lambda: (True, "")):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "settings.json")
            open(p, "w", encoding="utf-8").write(text)
            def ask(_):
                if answer is None:
                    raise EOFError
                return answer
            rc = am.main([cmd, "--settings", p, "--kit", KIT], ask=ask, check=check)
            return rc, open(p, encoding="utf-8").read(), os.path.isfile(p + ".bak-auto-mode")

    def test_writes_only_after_go(self):
        for cmd, answer in (("show", "GO"), ("apply", ""), ("apply", "yes"), ("apply", None)):
            self.assertEqual(self.run_main("{}", cmd, answer), (0, "{}", False))
        rc, text, backup = self.run_main("{}", "apply", "GO")
        self.assertEqual((rc, backup), (0, True))
        self.assertIn(am.END, text)

    def test_refuses_unknown_names_and_bad_json(self):
        self.assertEqual(self.run_main("{}", "apply", "GO", lambda: (False, "no")), (1, "{}", False))
        self.assertEqual(self.run_main("{bad", "apply", "GO"), (1, "{bad", False))

    def test_diff_does_not_print_other_keys(self):
        old = {"env": {"KEY": "secret-value"}}
        self.assertNotIn("secret-value", am.diff(old, am.merge(old, KIT)))


if __name__ == "__main__":
    unittest.main()
