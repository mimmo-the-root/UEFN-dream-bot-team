import json, os, sys, tempfile, unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "project-template", "Claude", "hooks"))
import allow_rules as ar


def run(user=(), project=()):
    with tempfile.TemporaryDirectory() as d:
        home, proj = os.path.join(d, "home"), os.path.join(d, "proj")
        for base, rules in ((home, user), (proj, project)):
            os.makedirs(os.path.join(base, ".claude"))
            with open(os.path.join(base, ".claude", "settings.json"), "w", encoding="utf-8") as f:
                json.dump({"permissions": {"allow": list(rules)}}, f)
        os.makedirs(os.path.join(proj, "tools"))
        open(os.path.join(proj, "tools", "here.py"), "w").close()
        return ar.check(proj, home)


class AllowRules(unittest.TestCase):
    def test_broad(self):
        for r in ("Bash", "Bash(*)", "Bash(python*)", "Bash(python *)", "Bash(py:*)", "PowerShell(*)"):
            self.assertEqual([s for s, _ in run(user=[r])], ["NOTE", "OK"][:1], r)

    def test_push_is_a_problem(self):
        for r in ("Bash(git push *)", "Bash(git -C x push)", "PowerShell(git push:*)"):
            self.assertEqual(run(project=[r])[0][0], "PROBLEM", r)

    def test_stale_and_good(self):
        self.assertIn("stale", run(project=["Bash(python tools/gone.py *)"])[0][1])
        self.assertEqual(run(project=["Bash(python tools/here.py *)", "Bash(npm test)", "Read(*)"])[0][0], "OK")

    def test_no_secret_printed(self):
        text = run(user=["Bash(API_KEY=abc123secret python tools/gone.py)"])[0][1]
        self.assertNotIn("abc123secret", text)


if __name__ == "__main__":
    unittest.main()
