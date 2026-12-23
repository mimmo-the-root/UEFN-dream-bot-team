#!/usr/bin/env python3
"""T-783: the translation probe of the model keeper. One call asks for four fixed short English lines in one language; each line
carries a {name} placeholder, a `code span`, a keep-as-is term from i18n/glossary.json and a negation. Automatic checks only
(no second model judges): placeholder kept, code span kept, keep term kept, right script (ja, ru, zh, ko), no English left, negation
present, sensible length. lang_score = lines that pass every check, 0 to 4. <think> blocks are stripped before scoring."""
import json
import os
import re

LANGS = ("it", "es-419", "pt-BR", "fr", "de", "ja", "ru", "zh-Hans", "ko")
LANG_NAMES = {"it": "Italian", "es-419": "Latin American Spanish", "pt-BR": "Brazilian Portuguese", "fr": "French", "de": "German",
              "ja": "Japanese", "ru": "Russian", "zh-Hans": "Simplified Chinese", "ko": "Korean"}
# (source line, code span, keep term). The keep terms are all in i18n/glossary.json "keep" (test_model_kinds checks that).
TEXTS = (
    ("{name}, do not close UEFN before you run `verse_check.py`.", "`verse_check.py`", "UEFN"),
    ("The Agent Console never deletes your files, {name}. Use `/relay status` to see the queue.", "`/relay status`", "Agent Console"),
    ("{name}, you cannot publish the island until Verse builds without errors: type `BuildAll`.", "`BuildAll`", "Verse"),
    ("No task is finished for {name} until the MCP check passes. Run `task_status.py`.", "`task_status.py`", "MCP"),
)
ENGLISH_WORDS = frozenset("the do not before you never your use to see until can is are and no for this that with will run type "
                          "without errors builds finished task check passes publish island close files deletes queue".split())
NEGATION = {
    "it": r"\b(non|mai|nessun\w*|senza)\b", "es-419": r"\b(no|nunca|ning\w+|sin)\b", "pt-BR": r"\b(não|nunca|nenhum\w*|sem)\b",
    "fr": r"\b(ne|n'|pas|jamais|aucun\w*|sans)\b|n'", "de": r"\b(nicht|kein\w*|nie|ohne)\b",
    "ja": "ない|ません|せん|できず|ず|なけれ|無し|なし", "ru": r"\b(не|нет|ни|нельзя|без)\b", "zh-Hans": "不|没|无|别|未|非", "ko": "않|못|없|아니|마세요|마십시오|말아|안 |금지",
}
SCRIPT = {"ja": r"[\u3040-\u30ff\u4e00-\u9fff]", "ru": r"[\u0400-\u04ff]", "zh-Hans": r"[\u4e00-\u9fff]", "ko": r"[\uac00-\ud7a3]"}


def build_prompt(lang):
    lines = "\n".join("%d) %s" % (i + 1, t[0]) for i, t in enumerate(TEXTS))
    return ("Translate each numbered line from English into %s. Keep {name}, anything in `backticks` and product names exactly as written. "
            "Answer with the four numbered lines only, nothing else.\n%s\n" % (LANG_NAMES[lang], lines))


def strip_reasoning(text):
    text = re.sub(r"<think>.*?</think>", "", str(text or ""), flags=re.S | re.I)
    text = re.sub(r"^.*?</think>", "", text, flags=re.S | re.I)   # an opening tag cut off by the provider
    return text.strip()


def split_lines(text):
    """{1: line, 2: line, ...} from the numbered answer; an unnumbered answer is read line by line."""
    rows = [l.strip() for l in strip_reasoning(text).splitlines() if l.strip()]
    numbered = {}
    for line in rows:
        m = re.match(r"^\s*(\d)\s*[.)\]:-]\s*(.+)$", line)
        if m and int(m.group(1)) in (1, 2, 3, 4):
            numbered.setdefault(int(m.group(1)), m.group(2).strip())
    if len(numbered) >= 3 or not rows:
        return numbered
    return {i + 1: l for i, l in enumerate(rows[:4])}


def line_ok(lang, index, out):
    """True when this translated line passes every automatic check."""
    src, span, keep = TEXTS[index - 1]
    out = str(out or "")
    if "{name}" not in out or span not in out or keep not in out:
        return False
    if lang in SCRIPT and len(re.findall(SCRIPT[lang], out)) < max(3, len(out) // 6):
        return False
    bare = out.replace("{name}", " ").replace(span, " ").replace(keep, " ")
    words = re.findall(r"[a-zA-Z']+", bare.lower())
    if sum(1 for w in words if w in ENGLISH_WORDS) >= 2:
        return False
    if not re.search(NEGATION[lang], out, flags=re.I):
        return False
    low = 0.15 if lang in ("ja", "zh-Hans", "ko") else 0.5
    return low <= len(out) / float(len(src)) <= 3.0


def lang_score(lang, text):
    lines = split_lines(text)
    return sum(1 for i in (1, 2, 3, 4) if line_ok(lang, i, lines.get(i)))


def keep_terms(path=None):
    path = path or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "i18n", "glossary.json")
    try:
        with open(path, encoding="utf-8") as handle:
            return list(json.load(handle).get("keep") or [])
    except (OSError, ValueError):
        return []
