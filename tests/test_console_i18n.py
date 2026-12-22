"""T-864: both console servers translate elements marked with data-i18n while serving a page. A real server runs on a
temporary copy of the hooks folder; the news page is replaced by a small fixture and a temporary catalog plays the language."""
import http.client
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
HOOKS = os.path.join(HERE, "..", "project-template", "Claude", "hooks")

FIXTURE = """<!doctype html>
<html><head><title data-i18n="t">Page title</title></head><body>
<h1 data-i18n="head">
  Hello
</h1>
<button class="x" title="Old tip" data-i18n-title="tip" data-i18n="btn">Save</button>
<input data-i18n-placeholder="ph" placeholder='Search here'>
<span data-i18n="gone">Stays English</span>
<div data-i18n="nest">Keep <b>bold</b> text</div>
<p data-i18n="evil">plain</p>
<span data-i18n-title="evil" title="t">attr</span>
<!-- <i data-i18n="head">in a comment</i> -->
<script>var s = '<i data-i18n="head">in a script</i>';</script>
<script type="application/json" id="i18n-js" data-i18n-json>{"json.ok": "Hello", "json.keep": "English kept", "json.esc": "Plain"}</script>
</body></html>
"""
CATALOG = {
    "_i18n": {"lang": "it"}, "t": "Titolo", "head": "Ciao", "btn": "Salva", "tip": "Nuovo consiglio", "ph": "Cerca qui",
    "nest": "VIETATO", "evil": "<img src=x onerror=\"a('1')\">&",
    "json.ok": "Ciao <b>\"x\"</b>", "json.esc": "A\\B\nC",
}
JSON_BLOCK = ('{"json.ok": "Ciao \\u003cb>\\"x\\"\\u003c/b>", "json.keep": "English kept", "json.esc": "A\\\\B\\nC"}')
EVIL = "&lt;img src=x onerror=&quot;a(&#x27;1&#x27;)&quot;&gt;&amp;"


class Server:
    """Cases shared by the two servers; a subclass says how to start one and reads the page it serves."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.claude = os.path.join(self.tmp, "Claude")
        hooks = os.path.join(self.claude, "hooks")
        shutil.copytree(HOOKS, hooks, ignore=shutil.ignore_patterns("__pycache__", "manual"))
        with open(os.path.join(hooks, "ensure-router.ps1"), "w") as f:
            f.write("")   # the console must not start a real router from a test
        with open(os.path.join(hooks, "agent-console-news.html"), "wb") as f:
            f.write(FIXTURE.encode("utf-8"))
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            self.port = s.getsockname()[1]
        self.proc = None

    def tearDown(self):
        if self.proc:
            self.proc.kill()
            self.proc.wait(timeout=30)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def language(self, lang, catalog=CATALOG):
        os.makedirs(os.path.join(self.claude, "config"), exist_ok=True)
        with open(os.path.join(self.claude, "config", "kit-settings.json"), "w", encoding="utf-8") as f:
            json.dump({"console": {"language": lang}}, f)
        if catalog is not None:
            os.makedirs(os.path.join(self.claude, "i18n", "it"), exist_ok=True)
            with open(os.path.join(self.claude, "i18n", "it", "console.news.json"), "w", encoding="utf-8") as f:
                json.dump(catalog, f, ensure_ascii=False)

    def page(self):
        if not self.proc:
            env = dict(os.environ, USERPROFILE=self.tmp, HOME=self.tmp,
                       KIT_GLOBAL_SETTINGS=os.path.join(self.tmp, "global.json"))
            self.proc = subprocess.Popen(self.command(), cwd=self.tmp, env=env,
                                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        end = time.time() + 60
        while True:
            # keep-alive like a browser: the PowerShell server (HTTP.sys) resets a client that asks "Connection: close"
            c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
            try:
                c.request("GET", "/news")
                return c.getresponse().read()
            except (OSError, http.client.HTTPException):
                if time.time() > end:
                    raise
                time.sleep(0.2)
            finally:
                c.close()

    def translated(self, catalog=CATALOG):
        self.language("it", catalog)
        return self.page().decode("utf-8")

    def test_text_and_attributes_are_replaced(self):
        body = self.translated()
        self.assertIn('<title data-i18n="t">Titolo</title>', body)
        self.assertRegex(body, r'<h1 data-i18n="head">\s+Ciao\s+</h1>')
        self.assertIn('title="Nuovo consiglio" data-i18n-title="tip" data-i18n="btn">Salva</button>', body)
        self.assertIn('data-i18n-placeholder="ph" placeholder="Cerca qui">', body)

    def test_missing_key_stays_english(self):
        self.assertIn('<span data-i18n="gone">Stays English</span>', self.translated())

    def test_element_with_child_elements_is_left_unchanged(self):
        body = self.translated()
        self.assertIn('<div data-i18n="nest">Keep <b>bold</b> text</div>', body)
        self.assertNotIn("VIETATO", body)

    def test_markup_in_a_value_is_escaped(self):
        body = self.translated()
        self.assertIn('<p data-i18n="evil">%s</p>' % EVIL, body)
        self.assertIn('title="%s">attr</span>' % EVIL, body)
        self.assertNotIn("<img src=x", body)

    def test_json_block_values_are_replaced_and_escaped(self):
        # T-763: values of a data-i18n-json block come from the catalog; a key the catalog lacks stays English
        self.assertIn(JSON_BLOCK + "</script>", self.translated())

    def test_comments_and_scripts_are_not_touched(self):
        body = self.translated()
        self.assertIn('<!-- <i data-i18n="head">in a comment</i> -->', body)
        self.assertIn("""var s = '<i data-i18n="head">in a script</i>';""", body)


class PythonServer(Server, unittest.TestCase):
    def command(self):
        return [sys.executable, os.path.join(self.claude, "hooks", "agent-console-server.py"), str(self.port)]

    def test_english_is_byte_identical(self):
        self.language("en", None)
        without = self.page()
        self.language("en")   # a catalog is there, but English never reads it
        self.assertEqual(self.page(), without)

    def test_language_without_a_catalog_is_unchanged(self):
        self.language("en", None)
        english = self.page()
        self.language("it", None)
        self.assertEqual(self.page().replace(b'"it"', b'"en"'), english)


@unittest.skipUnless(os.name == "nt", "PowerShell server")
class PowerShellServer(Server, unittest.TestCase):
    def command(self):
        return ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                os.path.join(self.claude, "hooks", "agent-console-server.ps1"), "-Port", str(self.port)]

    def test_english_is_byte_identical(self):
        self.language("en")
        self.assertEqual(self.page(), FIXTURE.encode("utf-8"))

    def test_language_without_a_catalog_is_unchanged(self):
        self.language("it", None)
        self.assertEqual(self.page(), FIXTURE.encode("utf-8"))


if __name__ == "__main__":
    unittest.main()
