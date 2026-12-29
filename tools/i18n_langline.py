#!/usr/bin/env python3
"""i18n_langline.py - the language line at the top of the README, of every translated README and of the manual (T-773).

  python tools/i18n_langline.py          write (or refresh) the line in every file; run again after a language is added
  python tools/i18n_langline.py --check  write nothing; list the files whose line is missing or old, exit 1 if any

The line is the same everywhere, wrapped in markers that the checkers skip:
  <!-- langs -->
  **Languages:** [English](README.md) · [Italiano](i18n/it/README.md) · ...
  <!-- /langs -->
Each language name is written in its own script. A language with no folder yet is shown as plain text, never as a dead link.
Files: README.md, i18n/<code>/README.md, docs/manual/*.md, i18n/<code>/docs/manual/*.md. The HTML manual is built without the line (tools/build_manual.py)."""
import os, re, sys
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
I18N = os.path.join(ROOT, "i18n")
# order and names as the owner asked: each in its own script
LANGS = [("en", "English"), ("it", "Italiano"), ("es-419", "Español"), ("pt-BR", "Português (BR)"),
         ("fr", "Français"), ("de", "Deutsch"), ("ja", "日本語"), ("ru", "Русский"), ("zh-Hans", "简体中文"), ("ko", "한국어")]
BLOCK = re.compile(r"<!-- langs -->.*?<!-- /langs -->\n*", re.S)


def ascii_name(name):
    """Non-ASCII letters as HTML character references: the same on screen; the English manual stays plain ASCII (a test checks it)."""
    return "".join(c if ord(c) < 128 else "&#%d;" % ord(c) for c in name)


def rel(frm_dir, target):
    return os.path.relpath(target, frm_dir).replace("\\", "/")


def line_for(path, existing):
    here = os.path.dirname(path)
    parts = []
    for code, name in LANGS:
        name = ascii_name(name)
        if code == "en":
            if os.path.normpath(path) == os.path.normpath(os.path.join(ROOT, "README.md")):
                parts.append(name)
            else:
                parts.append("[%s](%s)" % (name, rel(here, os.path.join(ROOT, "README.md"))))
        elif os.path.isfile(os.path.join(I18N, code, "README.md")):
            parts.append("[%s](%s)" % (name, rel(here, os.path.join(I18N, code, "README.md"))))
        else:
            parts.append(name)   # no folder yet: plain text, not a dead link
    return "<!-- langs -->\n**Languages:** " + " &#183; ".join(parts) + "\n<!-- /langs -->\n"


def targets():
    out = [os.path.join(ROOT, "README.md")]
    for code in sorted(os.listdir(I18N)) if os.path.isdir(I18N) else []:
        if code != "en" and os.path.isdir(os.path.join(I18N, code)):
            if os.path.isfile(os.path.join(I18N, code, "README.md")):
                out.append(os.path.join(I18N, code, "README.md"))
    manual = os.path.join(ROOT, "docs", "manual")
    out += sorted(os.path.join(manual, f) for f in os.listdir(manual) if f.endswith(".md"))
    for code in sorted(os.listdir(I18N)):
        d = os.path.join(I18N, code, "docs", "manual")
        if code != "en" and os.path.isdir(d):
            out += sorted(os.path.join(d, f) for f in os.listdir(d) if f.endswith(".md") and f != "NEEDS-REVIEW.md")
    return out


def write_one(path, write=True):
    text = open(path, encoding="utf-8").read().replace("\r\n", "\n")
    block = line_for(path, BLOCK.search(text))
    if BLOCK.search(text):
        new = BLOCK.sub(lambda m: block + "\n", text, count=1)
    else:
        first, rest = (text.split("\n", 1) + [""])[:2]
        if first.startswith("<!-- i18n:"):
            new = first + "\n" + block + "\n" + rest.lstrip("\n")
        else:
            new = block + "\n" + text.lstrip("\n")
    if new != text:
        if not write:
            return True
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(new)
        return True
    return False


def main(argv):
    if argv not in ([], ["--check"]):
        print("usage: i18n_langline.py [--check]")
        return 2
    if argv:
        stale = [p for p in targets() if write_one(p, write=False)]
        for p in stale:
            print(os.path.relpath(p, ROOT).replace("\\", "/"))
        return 1 if stale else 0
    changed = 0
    files = targets()
    for p in files:
        changed += write_one(p)
    print(_msg("i18n_langline.i18n_langline_file_s_changed") % (len(files), changed))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
