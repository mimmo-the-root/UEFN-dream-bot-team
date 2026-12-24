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

    def test_default_pages_include_the_review_page(self):
        self.assertIn(os.path.join(HOOKS, "console-review.html"), i18n_lint.DEFAULT)

    def test_emoji_on_a_cp1252_console_does_not_crash(self):
        with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
            f.write("<p>\U0001F680 Launch</p>")
            path = f.name
        raw = io.BytesIO()
        out = io.TextIOWrapper(raw, encoding="cp1252")
        try:
            with redirect_stdout(out):
                code = i18n_lint.main([path])
            out.flush()
        finally:
            os.unlink(path)
        self.assertEqual(code, 0)
        self.assertIn(b"? Launch", raw.getvalue())


if __name__ == "__main__":
    unittest.main()
