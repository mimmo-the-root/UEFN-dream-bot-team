"""Warns when visible text of a console page is hard-coded outside the catalogs (T-763).

Warning level only: it prints one WARN line per text and always exits 0.
A text is hard-coded when it is written in the page as plain text (a leaf element with
text) and the element has no data-i18n marker. Script texts are not checked here.

Usage: python tools/i18n_lint.py [page.html ...]   (default: the console pages of the kit)
"""
import glob
import os
import sys
from html.parser import HTMLParser
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
DEFAULT = sorted(glob.glob(os.path.join(HOOKS, "agent-console*.html")) + glob.glob(os.path.join(HOOKS, "console-*.html")))


class _Scan(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.stack = []
        self.hard = []   # (line, tag, text) leaf texts without data-i18n
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip += 1
            return
        if tag not in VOID:
            self.stack.append([tag, self.getpos()[0], "", "data-i18n" in dict(attrs), 0])

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip -= 1
            return
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                node = self.stack[i]
                del self.stack[i:]
                if node[4] == 0 and node[2].strip() and not node[3]:
                    self.hard.append((node[1], tag, node[2].strip()))
                if self.stack:
                    self.stack[-1][4] += 1
                break

    def handle_data(self, data):
        if not self.skip and self.stack:
            self.stack[-1][2] += data


def lint(path):
    scan = _Scan()
    with open(path, encoding="utf-8") as f:
        scan.feed(f.read())
    return scan.hard


def main(argv):
    pages = argv or DEFAULT
    total = 0
    for page in pages:
        hard = lint(page)
        total += len(hard)
        for line, tag, text in hard:
            msg = "WARN %s:%d <%s> hard-coded text: %s" % (os.path.basename(page), line, tag, text[:70])
            enc = sys.stdout.encoding or "utf-8"
            print(msg.encode(enc, "replace").decode(enc))  # a cp1252 console cannot print emoji
    print(_msg("i18n_lint.i18n_lint_hard_coded_text") % (total, len(pages)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
