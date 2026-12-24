#!/usr/bin/env python3
"""T-792: build the Settings panel script that sits in every agent-console page from ONE source.

  python tools/console_settings_build.py            # write the block into the 9 pages (project-template/Claude/hooks)
  python tools/console_settings_build.py --check    # exit 1 if a page differs from what the source would give
  python tools/console_settings_build.py --dir D    # another hooks folder (the Lab copy)

Sources: tools/console-settings-panel.html (the script), project-template/Claude/config/console-settings-groups.json (key -> group, main),
i18n/<lang>/console.json (console.settings.<key>.label|help, console.settings.group.<id>, TEXTS and console.bugs.*). Only the first script of the config-tab block is replaced.
"""
import glob
import json
import os
import re
import sys
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402
import kit_config  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
SRC = os.path.join(ROOT, "tools", "console-settings-panel.html")
GROUPS = os.path.join(ROOT, "project-template", "Claude", "config", "console-settings-groups.json")
LANGS = kit_config.LANGUAGES   # T-886: every console language goes into the pages
TEXTS = ("reset_all", "reset_all_confirm", "reset_all_done", "reset_all_failed", "ui.title", "ui.intro", "ui.search", "ui.saved",
         "ui.not_saved", "ui.confirm_risky", "ui.read_error", "ui.details", "value.dark", "value.light", "value.contrast",
         "value.every-change", "value.gated")
BUG_TEXTS = ("col_task", "no_task", "fix_one", "fix_many", "plus_one", "plus_many", "new_tasks", "for")   # console.bugs.* (T-883)
PAT = re.compile(r"(<!-- config-tab:begin -->\n)<script>.*?</script>\n(?=<!-- problems-panel:begin -->)", re.S)


def _load(p):
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def payload():
    g = _load(GROUPS)
    cat = {lang: _load(os.path.join(ROOT, "i18n", lang, "console.json")) for lang in LANGS}
    out = {"groups": g["groups"], "titles": {}, "keys": {}}
    for grp in g["groups"]:
        out["titles"][grp["id"]] = {lang: cat[lang].get("console.settings.group." + grp["id"], "") for lang in LANGS}
    out["languages"] = list(kit_config.LANGUAGES)
    out["names"] = {code: cat["en"]["console.settings.language_name." + code] for code in kit_config.LANGUAGES}
    out["text"] = {name: {lang: cat[lang]["console.settings." + name] for lang in LANGS} for name in TEXTS}
    out["text"].update({"bugs." + name: {lang: cat[lang]["console.bugs." + name] for lang in LANGS} for name in BUG_TEXTS})
    for k, v in g["keys"].items():
        if v["group"] == "hidden":
            continue
        out["keys"][k] = {"group": v["group"], "main": bool(v["main"]),
                          "label": {lang: cat[lang].get("console.settings.%s.label" % k, "") for lang in LANGS},
                          "help": {lang: cat[lang].get("console.settings.%s.help" % k, "") for lang in LANGS}}
    return out


def block():
    with open(SRC, encoding="utf-8") as fh:
        src = fh.read()
    js = json.dumps(payload(), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return src.replace("__GROUPS_JSON__", js)


def build(page_text, blk):
    if not PAT.search(page_text):
        raise ValueError("config-tab script not found")
    return PAT.sub(lambda m: m.group(1) + blk, page_text, count=1)


def main(argv):
    check = "--check" in argv
    hooks = HOOKS
    if "--dir" in argv:
        hooks = argv[argv.index("--dir") + 1]
    blk = block()
    bad = 0
    for p in sorted(glob.glob(os.path.join(hooks, "agent-console*.html"))):
        with open(p, encoding="utf-8", newline="") as fh:
            old = fh.read()
        new = build(old, blk)
        if new != old:
            bad += 1
            if not check:
                with open(p, "w", encoding="utf-8", newline="") as fh:
                    fh.write(new)
            print(("differs: " if check else "written: ") + os.path.basename(p))
    print(_msg("console_settings_build.console_settings_build") % ("%d page(s) differ" % bad if check and bad else "ok"))
    return 1 if (check and bad) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
