#!/usr/bin/env python3
"""translation_screen.py - format check and screening of one proposed fix for an interface label or a manual text (T-885).

  validate(doc, handle, rel_path, root) -> list of errors (empty = valid)

`root` holds i18n/ and docs/manual/: the kit folder, or a project's Claude/ folder. The file is
contributions/translations/<language>/<t-id>/<handle>.json. Used by skills_lib.py (what you send) and by tools/ (the pull
request check and the maintainer command). It only reads; nothing here executes or writes anything."""
import hashlib, json, os, re, unicodedata

import recipe_screen as RS

LANGS = ("en", "it", "es-419", "pt-BR", "fr", "de", "ja", "ru", "zh-Hans", "ko")
TYPES = ("label", "manual")
FIELDS = ("schema_version", "kind", "language", "target_type", "target", "current", "proposed", "kit_version")
MAX = {"label": 500, "manual": 1500}
LABEL_RE = re.compile(r"(console(\.[a-z-]+)?|messages)/[A-Za-z0-9_.-]{1,80}")
PAGE_RE = re.compile(r"[a-z0-9-]{1,60}")
HANDLE_RE = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})|<your-github-handle>")
PH = re.compile(r"\{\{?[A-Za-z0-9_.]*\}?\}|%[sdif]|%\([A-Za-z_]+\)[sdif]|<[A-Z][A-Z0-9_]+>")   # same as tools/i18n_check.py
PARTS = (("code", re.compile(r"`[^`\n]*`")), ("link", re.compile(r"\]\([^)]*\)|(?:https?://|www\.)[^\s)\"'<>`]+")),
         ("markup", re.compile(r"<!--.*?-->|</?[A-Za-z][^<>\n]*>", re.S)), ("heading", re.compile(r"^#{1,6} ", re.M)))
PERSONAL = (("island code", re.compile(r"\b\d{4}-\d{4}-\d{4}\b")), ("IP address", re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")),
            ("phone number", re.compile(r"\+\d[\d ().-]{7,}\d")), ("secret or e-mail address", RS.SECRET))


def proposal_id(doc):
    key = json.dumps([doc.get(k) for k in ("language", "target_type", "target", "current", "proposed")], ensure_ascii=False)
    return "t-" + hashlib.sha256(key.encode("utf-8", "replace")).hexdigest()[:12]


def rel_path(doc, handle):
    h = handle if handle.startswith("<") else handle.lower()
    return "contributions/translations/%s/%s/%s.json" % (doc.get("language"), proposal_id(doc), h)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read().replace("\r\n", "\n")


def _under(root, *parts):
    """A path built from proposal fields must stay inside root (CodeQL py/path-injection)."""
    base = os.path.abspath(root)
    full = os.path.normpath(os.path.join(base, *parts))
    if not full.startswith(base + os.sep):
        raise ValueError("path outside the kit folder")
    return full


def catalog_dir(root, language):
    return _under(root, "i18n", language)


def manual_dir(root, language):
    if language == "en":
        return _under(root, "docs", "manual")
    return _under(root, "i18n", language, "docs", "manual")


def source_path(root, doc):
    """The file the proposal is about (the target must already have passed the format check)."""
    if doc["target_type"] == "label":
        return _under(catalog_dir(root, doc["language"]), doc["target"].split("/")[0] + ".json")
    return _under(manual_dir(root, doc["language"]), doc["target"] + ".md")


def labels(root, language):
    """-> {"<catalog>/<key>": text} of every catalog of one language found under root."""
    out, d = {}, catalog_dir(root, language)
    for fn in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if fn.endswith(".json"):
            try:
                data = json.loads(read(os.path.join(d, fn)))
            except (OSError, ValueError):
                continue
            out.update({"%s/%s" % (fn[:-5], k): v for k, v in data.items() if isinstance(v, str)})
    return out


def _protected(text):
    out = {name: sorted(rx.findall(text)) for name, rx in PARTS}
    out["placeholder"] = sorted(PH.findall(text))
    blocks, fence = [], False
    for line in text.split("\n"):
        mark = line.lstrip().startswith("```")
        if fence or mark:
            blocks.append(line)
        fence ^= mark
    out["code block"] = blocks
    return out


def _squash(text):
    plain = "".join(c for c in unicodedata.normalize("NFKD", text) if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z]", "", plain.translate(RS.LEET).lower())


def _mixed_script(text):
    for word in re.findall(r"[^\W\d_]+", text):
        scripts = {unicodedata.name(c, "?").split()[0] for c in word}
        if "LATIN" in scripts and scripts & {"CYRILLIC", "GREEK"}:
            return True
    return False


def screen(current, proposed):
    """Only what the proposal ADDS counts: the current text is already public."""
    err = []
    if any(c != "\n" and unicodedata.category(c) in ("Cc", "Cf", "Co", "Cn", "Zl", "Zp") for c in proposed):
        err.append("proposed: hidden or control characters")
    if _mixed_script(proposed) and not _mixed_script(current):
        err.append("proposed: look-alike letters")
    new, old = unicodedata.normalize("NFKC", proposed), unicodedata.normalize("NFKC", current)
    if any(p in _squash(proposed) and p not in _squash(current) for p in RS.SQUASH):
        err.append("proposed: instruction phrase")
    for name, rx in RS.BLOCK_TEXT:
        if len(list(rx.finditer(new))) > len(list(rx.finditer(old))):
            err.append("proposed: %s" % name)
    for name, rx in PERSONAL:
        if set(m.group(0) for m in rx.finditer(new)) - set(m.group(0) for m in rx.finditer(old)):
            err.append("proposed: personal data (%s)" % name)
    return err


def validate(doc, handle, rel, root, require_source=True):
    """require_source=False (a project without that source file): the text cannot be looked up here, the pull request check does it."""
    if not isinstance(doc, dict) or set(doc) != set(FIELDS):
        return ["file: fields must be exactly %s" % ", ".join(FIELDS)]
    if doc["schema_version"] != 1 or isinstance(doc["schema_version"], bool) or doc["kind"] != "translation":
        return ["file: schema_version must be 1 and kind 'translation'"]
    if not all(isinstance(doc[k], str) for k in FIELDS[1:]):
        return ["file: every other field must be text"]
    if doc["language"] not in LANGS:
        return ["language: one of %s" % ", ".join(LANGS)]
    if doc["target_type"] not in TYPES:
        return ["target_type: 'label' or 'manual'"]
    if not (LABEL_RE if doc["target_type"] == "label" else PAGE_RE).fullmatch(doc["target"]):
        return ["target: a label is <catalog>/<key>, a manual page is its name (for example faq)"]
    if not HANDLE_RE.fullmatch(handle or ""):
        return ["handle: not a GitHub handle"]
    if not re.fullmatch(r"\d{1,3}\.\d{1,3}\.\d{1,3}", doc["kit_version"]):
        return ["kit_version: must look like 1.99.0"]
    current, proposed, lim = doc["current"], doc["proposed"], MAX[doc["target_type"]]
    if not current.strip() or not proposed.strip():
        return ["current and proposed: both are needed"]
    if len(current) > lim or len(proposed) > lim:
        return ["current and proposed: at most %d characters" % lim]
    if current == proposed:
        return ["proposed: same as the current text"]
    err = screen(current, proposed)
    old, new = current, proposed
    path = source_path(root, doc)
    have = os.path.isfile(path) if doc["target_type"] == "label" else os.path.isdir(os.path.dirname(path))
    if have or require_source:
        if not os.path.isfile(path):
            return err + ["target: no such %s" % ("catalog" if doc["target_type"] == "label" else "manual page")]
        text = read(path)
        if doc["target_type"] == "label":
            value = json.loads(text).get(doc["target"].split("/", 1)[1])
            if value is None:
                return err + ["target: no such label key"]
            if value != current:
                err.append("current: not the text of that label today")
        else:
            if text.count(current) != 1:
                return err + ["current: must appear exactly once in the page source (found %d times)" % text.count(current)]
            old, new = text, text.replace(current, proposed)
    before, after = _protected(old), _protected(new)
    err += ["proposed: %s changed (keep placeholders, links, code and headings as they are)" % k for k in before if before[k] != after[k]]
    try:
        keep = json.loads(read(os.path.join(root, "i18n", "glossary.json"))).get("keep", [])
    except (OSError, ValueError):
        keep = []
    err += ["proposed: the name %r must stay" % t for t in keep if proposed.count(t) < current.count(t)]
    if (rel or "").replace("\\", "/").lower() != rel_path(doc, handle).lower():
        err.append("path: must be %s" % rel_path(doc, handle))
    return err
