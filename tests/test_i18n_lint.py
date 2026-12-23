"""T-763: tools/i18n_lint.py warns (never fails) about console texts hard-coded outside the catalogs."""
import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import i18n_lint  # noqa: E402

HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")


class I18nLintTest(unittest.TestCase):
    def test_translated_review_page_has_no_warning(self):
        self.assertEqual(i18n_lint.lint(os.path.join(HOOKS, "console-review.html")), [])

    def test_untranslated_news_page_warns(self):
        self.assertGreater(len(i18n_lint.lint(os.path.join(HOOKS, "agent-console-news.html"))), 0)

    def test_marked_and_unmarked_text(self):
        with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
            f.write('<div><h1 data-i18n="k.h">Title</h1><p>Plain words</p>'
                    '<script>var x = "Script text";</script></div>')
            path = f.name
        try:
            hard = i18n_lint.lint(path)
        finally:
            os.unlink(path)
        self.assertEqual([text for _line, _tag, text in hard], ["Plain words"])

    def test_warning_level_exits_zero(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = i18n_lint.main([os.path.join(HOOKS, "agent-console-news.html")])
        self.assertEqual(code, 0)
        self.assertIn("warning level, exit 0", out.getvalue())


if __name__ == "__main__":
    unittest.main()
