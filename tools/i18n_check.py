#!/usr/bin/env python3
"""i18n_check.py - compares a translated file with its English source.

  python tools/i18n_check.py <translated> <source>     one pair (.md or .json)
  python tools/i18n_check.py --all [i18n-folder]       every file in i18n/<code>/ (source: i18n/en/<rel>, else <repo>/<rel>)

Errors (exit 1): different placeholders, code blocks, links, heading count; JSON keys missing or extra; keep-as-is terms missing.
Warnings: length over 1.6 times the source (2.2 for ja, zh-Hans, ko); missing header. With no language folder present --all passes."""
import json, os, re, sys
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
GLOSSARY = os.path.join(ROOT, "i18n", "glossary.json")
LANGS = ("it", "es-419", "pt-BR", "fr", "de", "ja", "ru", "zh-Hans", "ko")
WIDE = ("ja", "zh-Hans", "ko")
PH = re.compile(r"\{\{?[A-Za-z0-9_.]*\}?\}|%[sdif]|%\([A-Za-z_]+\)[sdif]|<[A-Z][A-Z0-9_]+>")
HEADER = re.compile(r"<!--\s*i18n:[^>]*lang=\S+[^>]*-->")
LANGBLOCK = re.compile(r"<!-- langs -->.*?<!-- /langs -->\n*", re.S)   # T-773: the language line differs per file (relative links), never compared


def keep_terms():
    try:
        return list(json.load(open(GLOSSARY, encoding="utf-8")).get("keep", []))
    except (OSError, ValueError):
        return []


def split_md(text):
    """-> (text without code blocks, list of code blocks)."""
    blocks, out, cur, fence = [], [], [], False
    for ln in text.splitlines():
        if ln.lstrip().startswith("```"):
            cur.append(ln)
            if fence:
                blocks.append("\n".join(cur)); cur = []
            fence = not fence
            continue
        (cur if fence else out).append(ln)
    if cur:
        blocks.append("\n".join(cur))
    return "\n".join(out), blocks


def flat(d, p=""):
    r = {}
    for k, v in d.items():
        if k == "_i18n":
            continue
        if isinstance(v, dict):
            r.update(flat(v, p + k + "."))
        else:
            r[p + k] = v
    return r


def lang_of(path, lang=None):
    if lang:
        return lang
    parts = os.path.normpath(path).split(os.sep)
    for p in parts:
        if p in LANGS:
            return p
    return ""


def check_pair(tr_path, src_path, lang=None):
    errors, warnings = [], []
    lang = lang_of(tr_path, lang)
    tr, src = open(tr_path, encoding="utf-8").read(), open(src_path, encoding="utf-8").read()
    if not tr_path.lower().endswith(".json"):
        tr, src = LANGBLOCK.sub("", tr), LANGBLOCK.sub("", src)
    keep = keep_terms()
    if tr_path.lower().endswith(".json"):
        try:
            a, b = json.loads(src), json.loads(tr)
        except ValueError as e:
            return ["invalid JSON: %s" % e], []
        fa, fb = flat(a), flat(b)
        for k in sorted(set(fa) - set(fb)):
            errors.append("key missing: " + k)
        for k in sorted(set(fb) - set(fa)):
            errors.append("key extra: " + k)
        for k in sorted(set(fa) & set(fb)):
            if sorted(PH.findall(str(fa[k]))) != sorted(PH.findall(str(fb[k]))):
                errors.append("placeholders differ in key " + k)
            for t in keep:
                if t in str(fa[k]) and t not in str(fb[k]):
                    errors.append("keep-as-is term %r missing in key %s" % (t, k))
        if "_i18n" not in b:
            warnings.append("missing header (_i18n)")
        la, lb = sum(len(str(v)) for v in fa.values()), sum(len(str(v)) for v in fb.values())
    else:
        ta, ba = split_md(src)
        tb, bb = split_md(tr)
        if sorted(PH.findall(ta + "".join(ba))) != sorted(PH.findall(tb + "".join(bb))):
            errors.append("placeholders differ")
        if ba != bb:
            errors.append("code blocks differ (%d vs %d)" % (len(ba), len(bb)))
        link = re.compile(r"\]\(([^)\s]+)")
        if link.findall(ta) != link.findall(tb):
            errors.append("links differ")
        head = re.compile(r"^#{1,6} ", re.M)
        if len(head.findall(ta)) != len(head.findall(tb)):
            errors.append("heading count differs (%d vs %d)" % (len(head.findall(ta)), len(head.findall(tb))))
        for t in keep:
            if t in src and t not in tr:
                errors.append("keep-as-is term missing: " + t)
        if not HEADER.search(tr[:600]):
            warnings.append("missing header (<!-- i18n: lang=.. source=.. reviewed=.. -->)")
        la, lb = len(src), len(HEADER.sub("", tr, count=1))
    limit = 2.2 if lang in WIDE else 1.6
    if la and lb / la > limit:
        warnings.append("length %.2f times the source (limit %.1f)" % (lb / la, limit))
    return errors, warnings


def run_all(folder):
    bad = n = 0
    base = os.path.join(folder)
    for code in sorted(os.listdir(base)) if os.path.isdir(base) else []:
        d = os.path.join(base, code)
        if code == "en" or not os.path.isdir(d):
            continue
        for dp, _, files in os.walk(d):
            for f in sorted(files):
                if not f.lower().endswith((".md", ".json")) or f == "NEEDS-REVIEW.md":
                    continue  # NEEDS-REVIEW.md is a note for the owner, not a translation
                p = os.path.join(dp, f)
                rel = os.path.relpath(p, d)
                src = next((c for c in (os.path.join(base, "en", rel), os.path.join(ROOT, rel)) if os.path.isfile(c)), None)
                if not src:
                    print("ERROR %s: no English source" % p); bad += 1; continue
                n += 1
                e, w = check_pair(p, src, code)
                for x in e: print("ERROR %s: %s" % (p, x))
                for x in w: print("WARN  %s: %s" % (p, x))
                bad += bool(e)
    print(_msg("i18n_check.i18n_check_file_s_with") % (n, bad))
    return 1 if bad else 0


def main(argv):
    if argv and argv[0] == "--all":
        return run_all(argv[1] if len(argv) > 1 else os.path.join(ROOT, "i18n"))
    if len(argv) != 2:
        print(__doc__); return 2
    e, w = check_pair(argv[0], argv[1])
    for x in e: print("ERROR " + x)
    for x in w: print("WARN  " + x)
    print(_msg("i18n_check.i18n_check_error_s_warning") % (len(e), len(w)))
    return 1 if e else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
