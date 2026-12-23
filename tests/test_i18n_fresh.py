"""T-773: tools/i18n_fresh.py warns when an English source changed after its translation (never fails).
The checks run on a temporary tree; the kit's own translations are checked by run_all (warning step)."""
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import i18n_fresh  # noqa: E402


class I18nFreshTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = self.tmp.name
        self.saved = (i18n_fresh.ROOT, i18n_fresh.I18N)
        self.addCleanup(lambda: setattr(i18n_fresh, "ROOT", self.saved[0]) or setattr(i18n_fresh, "I18N", self.saved[1]))
        i18n_fresh.ROOT = base
        i18n_fresh.I18N = os.path.join(base, "i18n")
        os.makedirs(os.path.join(base, "i18n", "en"))
        os.makedirs(os.path.join(base, "i18n", "it", "docs"))
        with open(os.path.join(base, "README.md"), "w", encoding="utf-8", newline="\n") as f:
            f.write("# Kit\n\nEnglish text v1.\n")

    def write(self, rel, text):
        p = os.path.join(i18n_fresh.ROOT, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        return p

    def test_matching_version_is_fresh(self):
        digest = i18n_fresh.digest("# Kit\n\nEnglish text v1.\n")
        p = self.write("i18n/it/README.md", "<!-- i18n: lang=it source=README.md reviewed=no srcsha=%s -->\n# Kit IT\n" % digest)
        self.assertEqual(i18n_fresh.check("README.md", p), [])

    def test_changed_source_warns(self):
        p = self.write("i18n/it/README.md", "<!-- i18n: lang=it source=README.md reviewed=no srcsha=000000000000 -->\n# Kit IT\n")
        warnings = i18n_fresh.check("README.md", p)
        self.assertEqual(len(warnings), 1)
        self.assertIn("English source changed", warnings[0])

    def test_missing_version_warns(self):
        p = self.write("i18n/it/README.md", "<!-- i18n: lang=it source=README.md reviewed=no -->\n# Kit IT\n")
        self.assertIn("no source version", i18n_fresh.check("README.md", p)[0])

    def test_stamp_writes_header_and_json_key(self):
        md = self.write("i18n/it/README.md", "<!-- i18n: lang=it source=README.md reviewed=no -->\n# Kit IT\n")
        self.assertEqual(i18n_fresh.stamp("README.md", md), i18n_fresh.digest("# Kit\n\nEnglish text v1.\n"))
        self.assertEqual(i18n_fresh.check("README.md", md), [])
        self.assertIn("lang=it source=README.md reviewed=no srcsha=", i18n_fresh.read(md))
        self.write("i18n/en/console.json", '{"a": "one"}')
        js = self.write("i18n/it/console.json", json.dumps({"_i18n": {"lang": "it", "reviewed": "no"}, "a": "uno"}, indent=2) + "\n")
        self.assertIsNotNone(i18n_fresh.stamp("console.json", js))
        self.assertEqual(i18n_fresh.header_version(js), i18n_fresh.digest('{"a": "one"}'))

    def test_version_bump_is_not_a_text_change(self):
        a = i18n_fresh.digest("# Kit v1.124.137\n\nText.\n")
        b = i18n_fresh.digest("# Kit v1.124.138\n\nText.\n")
        c = i18n_fresh.digest("# Kit v1.124.138\n\nOther text.\n")
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)

    def test_restamp_overwrites_and_keeps_other_fields(self):
        md = self.write("i18n/it/README.md", "<!-- i18n: lang=it source=README.md reviewed=no srcsha=000000000000 -->\n# Kit IT\n")
        self.assertIsNotNone(i18n_fresh.stamp("README.md", md, force=True))
        text = i18n_fresh.read(md)
        self.assertIn("<!-- i18n: lang=it source=README.md reviewed=no srcsha=", text)
        self.assertNotIn("000000000000", text)
        self.assertEqual(i18n_fresh.check("README.md", md), [])

    def test_main_never_fails(self):
        self.write("i18n/it/README.md", "<!-- i18n: lang=it source=README.md reviewed=no srcsha=000000000000 -->\n# Kit IT\n")
        out = io.StringIO()
        with redirect_stdout(out):
            rc = i18n_fresh.main([])
        self.assertEqual(rc, 0)
        self.assertIn("1 stale", out.getvalue())


if __name__ == "__main__":
    unittest.main()
