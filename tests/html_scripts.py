"""One shared helper for the tests that check the inline scripts of a page (T-712, CodeQL "bad HTML filtering regexp").
inline_scripts(html) -> list of script bodies, read with html.parser (no regex): tags with a src are skipped, and so are
scripts whose type is not JavaScript (application/json, text/template, ...)."""
from html.parser import HTMLParser

_JS_TYPES = ("", "text/javascript", "application/javascript", "module")


class _Scripts(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.found = []
        self._cur = None

    def handle_starttag(self, tag, attrs):
        if tag != "script":
            return
        a = {k.lower(): (v or "") for k, v in attrs}
        self._cur = [] if ("src" not in a and a.get("type", "").strip().lower() in _JS_TYPES) else None

    def handle_data(self, data):
        if self._cur is not None:
            self._cur.append(data)

    def handle_endtag(self, tag):
        if tag == "script" and self._cur is not None:
            self.found.append("".join(self._cur))
        if tag == "script":
            self._cur = None


def inline_scripts(html):
    p = _Scripts()
    p.feed(html)
    p.close()
    return p.found
