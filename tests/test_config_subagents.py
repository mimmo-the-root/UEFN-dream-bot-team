#!/usr/bin/env python3
"""T-861: the sub-agent switch and maximum - validation in both kit_config copies, and on every console page."""
import glob, importlib.util, os, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class SubagentSettings(unittest.TestCase):
    def test_defaults_and_limits(self):
        for i, folder in enumerate((os.path.join(ROOT, "tools"), HOOKS)):
            kc = load(os.path.join(folder, "kit_config.py"), "kc_t861_%d" % i)
            self.assertIs(True, kc.defaults()["pipeline"]["subagents"])
            self.assertEqual(5, kc.defaults()["pipeline"]["max_subagents"])
            for good in ({"subagents": False}, {"max_subagents": 1}, {"max_subagents": 5}):
                self.assertEqual([], kc.validate({"pipeline": good}), good)
            for bad in ({"subagents": "no"}, {"max_subagents": 0}, {"max_subagents": 6}, {"max_subagents": True}):
                self.assertTrue(kc.validate({"pipeline": bad}), bad)

    def test_every_page_has_both_controls(self):
        pages = glob.glob(os.path.join(HOOKS, "agent-console*.html"))
        self.assertEqual(9, len(pages))
        for page in pages:
            with open(page, encoding="utf-8") as f:
                text = f.read()
            self.assertIn('"pipeline.subagents":["false","true"]', text, page)
            self.assertIn('"pipeline.max_subagents":[1,5,1]', text, page)


if __name__ == "__main__":
    unittest.main()
