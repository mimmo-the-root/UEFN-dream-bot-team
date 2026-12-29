#!/usr/bin/env python3
"""translation_proposals.py - the maintainer's command for proposed translation fixes. Nothing is applied by itself.

  python tools/translation_proposals.py                 list the proposals (changes nothing)
  python tools/translation_proposals.py apply <path>    apply ONE of them to the catalog or manual page; review the diff, then commit"""
import json, os, re, sys

import contrib_translation as CT
from check_pr_paths import OK_PATH
T = CT.T

ROOT = CT.ROOT


def _state(root, rel):
    """-> (doc, "open" | "applied" | "invalid", errors)"""
    m = OK_PATH.fullmatch(rel)
    if not m or not rel.startswith("contributions/translations/"):
        return None, "invalid", ["not a translation proposal file"]
    try:
        doc = CT.load(os.path.join(root, rel))
        errs = T.validate(doc, m.group(1), rel, root)
        fmt = T.validate(doc, m.group(1), rel, os.path.join(root, "_nowhere"), require_source=False)
        if not fmt:
            text = T.read(T.source_path(root, doc))
            cur, new = doc["current"], doc["proposed"]
            if doc["target_type"] == "label":
                done = json.loads(text).get(doc["target"].split("/", 1)[1]) == new
            else:
                done = new in text and (cur in new or cur not in text)
            if done:
                return doc, "applied", []
    except (OSError, ValueError, RecursionError) as ex:
        return None, "invalid", ["file: %s" % ex]
    return doc, "invalid" if errs else "open", errs


def list_proposals(root=ROOT):
    out = []
    base = os.path.join(root, "contributions", "translations")
    for d, _, files in sorted(os.walk(base)):
        for fn in sorted(files):
            rel = os.path.relpath(os.path.join(d, fn), root).replace("\\", "/")
            doc, state, errs = _state(root, rel)
            out.append({"path": rel, "doc": doc, "state": state, "errors": errs})
    return out


def _write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def _in_pages(root, key, current, proposed):
    """An English label is also written in the console page itself: change it there too. -> files changed"""
    hooks = os.path.join(root, "project-template", "Claude", "hooks")
    k = re.escape(key)
    block = lambda v: '"%s": %s' % (key, json.dumps(v, ensure_ascii=False))
    changed = []
    for fn in sorted(os.listdir(hooks)) if os.path.isdir(hooks) else []:
        if not fn.endswith(".html"):
            continue
        path = os.path.join(hooks, fn)
        with open(path, encoding="utf-8", newline="") as f:
            old = f.read()
        new = re.sub(r'(data-i18n="%s"[^<>]*>\s*)%s(?=\s*<)' % (k, re.escape(current)), lambda m: m.group(1) + proposed, old)
        for attr in ("title", "placeholder"):
            new = re.sub(r'<[^<>]*data-i18n-%s="%s"[^<>]*>' % (attr, k),
                         lambda m, a=attr: m.group(0).replace(' %s="%s"' % (a, current), ' %s="%s"' % (a, proposed)), new)
        new = new.replace(block(current), block(proposed))
        if new != old:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(new)
            changed.append("project-template/Claude/hooks/" + fn)
    return changed


def apply(root, rel):
    rel = rel.replace("\\", "/")
    doc, state, errs = _state(root, rel)
    if state != "open":
        return {"ok": False, "error": "already applied" if state == "applied" else "; ".join(errs)}
    path = T.source_path(root, doc)
    text = T.read(path)
    changed, notes = [os.path.relpath(path, root).replace("\\", "/")], []
    if doc["target_type"] == "manual":
        _write(path, text.replace(doc["current"], doc["proposed"]))
        notes.append("run python tools/build_manual.py" if doc["language"] == "en" else "translated pages are not part of the built HTML manual")
    else:
        key = doc["target"].split("/", 1)[1]
        value = json.dumps(doc["proposed"], ensure_ascii=False)
        new, n = re.subn(r'("%s"\s*:\s*)"(?:\\.|[^"\\])*"' % re.escape(key), lambda m: m.group(1) + value, text)
        if n != 1:
            return {"ok": False, "error": "the key is not written exactly once in the catalog"}
        _write(path, new)
        if doc["language"] == "en" and doc["target"].startswith("console"):
            pages = _in_pages(root, key, doc["current"], doc["proposed"])
            changed += pages
            if not pages:
                notes.append("the English text was not found in a console page: change it by hand")
    if doc["language"] == "en":
        notes.append("the translations of this text are now stale: see python tools/i18n_fresh.py")
    return {"ok": True, "changed": changed, "notes": notes}


def main(argv):
    if argv[:1] == ["apply"] and len(argv) == 2:
        r = apply(ROOT, argv[1])
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0 if r["ok"] else 1
    if argv not in ([], ["list"]):
        print(__doc__)
        return 2
    found = list_proposals(ROOT)
    for p in found:
        doc = p["doc"] if isinstance(p["doc"], dict) else {}
        print("%-8s %s\n         %s %s: %r -> %r%s" % (p["state"], p["path"], doc.get("language"), doc.get("target"), doc.get("current"),
                                                    doc.get("proposed"), "".join("\n         ! " + e for e in p["errors"])))
    print("%d proposal(s)" % len(found))
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.exit(main(sys.argv[1:]))
