#!/usr/bin/env python3
"""i18n_fresh.py - warns when an English source changed after its translation (T-773).

  python tools/i18n_fresh.py            check every translated file in i18n/<code>/ (warnings only, always exit 0)
  python tools/i18n_fresh.py --stamp    add the source version (srcsha=...) to files that have none
  python tools/i18n_fresh.py --restamp  recompute the source version of every file (use after a change of the rule)

Version numbers (1.124.138) are not part of a text: a release bump does not make the translations stale.

Every translated file carries the version of the English text it was made from:
  Markdown header:  <!-- i18n: lang=it source=README.md reviewed=no srcsha=3f2a9c0b1d4e -->
  JSON:             "_i18n": {"lang": "it", ..., "srcsha": "3f2a9c0b1d4e"}
srcsha = first 12 hex digits of the SHA-256 of the English source (line endings normalised to LF).
--stamp takes the source as it was at the last commit of the translation (git), so a translation
made from an older English text is flagged at once. A file that is not in git uses the current source.

The check never stops a release: publish.ps1 and tests/run_all.py print the WARN lines and go on."""
import hashlib, json, os, re, subprocess, sys
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
I18N = os.path.join(ROOT, "i18n")
HEADER = re.compile(r"<!--\s*i18n:([^>]*)-->")
SKIP = ("NEEDS-REVIEW.md",)   # a note for the owner, not a translation


LANGBLOCK = re.compile(r"<!-- langs -->.*?<!-- /langs -->\n*", re.S)   # the language line is not part of the text


VERSION = re.compile(r"(?<![\d.])v?\d+\.\d+\.\d+(?![\d.])")   # a kit version number (1.124.138 or v1.124.138): a release does not change the text


def digest(text):
    """Version of a text: the language line and version numbers are not part of it (a release bump is not a text change)."""
    text = VERSION.sub("X.Y.Z", LANGBLOCK.sub("", text).replace("\r\n", "\n"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def source_of(rel, code_dir):
    """English source of a translated file: i18n/en/<rel>, else the kit file <rel>."""
    for c in (os.path.join(I18N, "en", rel), os.path.join(ROOT, rel)):
        if os.path.isfile(c):
            return c
    return None


def header_version(path):
    """-> srcsha found in the header of the translated file, or None."""
    text = read(path)
    if path.lower().endswith(".json"):
        try:
            return json.loads(text).get("_i18n", {}).get("srcsha")
        except ValueError:
            return None
    m = HEADER.search(text[:600])
    if not m:
        return None
    for part in m.group(1).split():
        if part.startswith("srcsha="):
            return part.split("=", 1)[1]
    return None


def translated_files():
    for code in sorted(os.listdir(I18N)) if os.path.isdir(I18N) else []:
        d = os.path.join(I18N, code)
        if code == "en" or not os.path.isdir(d):
            continue
        for dp, _, files in os.walk(d):
            for f in sorted(files):
                if not f.lower().endswith((".md", ".json")) or f in SKIP:
                    continue
                p = os.path.join(dp, f)
                yield code, p, os.path.relpath(p, d).replace("\\", "/")


def check(rel_path, tr_path):
    """-> list of WARN messages for one translated file."""
    src = source_of(rel_path, None)
    if not src:
        return ["no English source for %s" % rel_path]
    now = digest(read(src))
    stamped = header_version(tr_path)
    if not stamped:
        return ["no source version in the header (srcsha); run tools/i18n_fresh.py --stamp"]
    if stamped != now:
        return ["English source changed after this translation (translated from %s, source now %s)" % (stamped, now)]
    return []


def git_source_digest(src, tr_path):
    """Digest of the English source at the last commit of the translation; None when git cannot tell."""
    try:
        commit = subprocess.run(["git", "-C", ROOT, "log", "-1", "--format=%H", "--", tr_path],
                                capture_output=True, text=True, timeout=30).stdout.strip()
        if not commit:
            return None
        rel_src = os.path.relpath(src, ROOT).replace("\\", "/")
        blob = subprocess.run(["git", "-C", ROOT, "show", "%s:%s" % (commit, rel_src)],
                              capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
        return digest(blob.stdout) if blob.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def stamp(rel_path, tr_path, force=False):
    """Write srcsha into the header of one file. Returns the value written, or None when it already has one (unless force)."""
    if header_version(tr_path) and not force:
        return None
    src = source_of(rel_path, None)
    if not src:
        return None
    value = git_source_digest(src, tr_path) or digest(read(src))
    text = read(tr_path)
    if tr_path.lower().endswith(".json"):
        data = json.loads(text)
        data.setdefault("_i18n", {})["srcsha"] = value
        out = json.dumps(data, ensure_ascii=False, indent=2) + ("\n" if text.endswith("\n") else "")
    else:
        m = HEADER.search(text[:600])
        if not m:
            return None
        fields = [f for f in m.group(1).split() if not f.startswith("srcsha=")]
        out = text[:m.start()] + "<!-- i18n: " + " ".join(fields) + " srcsha=" + value + " -->" + text[m.end():]
    with open(tr_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(out)
    return value


def main(argv):
    do_stamp = "--stamp" in argv or "--restamp" in argv
    n = stale = missing = 0
    for code, p, rel in translated_files():
        n += 1
        if do_stamp:
            stamp(rel, p, force="--restamp" in argv)
        for w in check(rel, p):
            print("WARN  %s: %s" % (os.path.relpath(p, ROOT).replace("\\", "/"), w))
            stale += "English source changed" in w
            missing += "no source version" in w
    print(_msg("i18n_fresh.i18n_fresh_translated_file_s") % (n, stale, missing))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
