#!/usr/bin/env python3
"""Count token usage in local Claude transcripts; the transcript glob comes from argv or CLAUDE_TRANSCRIPTS_GLOB, never a baked-in personal path."""
import glob
import json
import os
import sys
from collections import Counter
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from hook_messages import t as _msg  # noqa: E402


def scan(pattern):
    totals = Counter()
    files = with_read = with_create = 0
    for path in glob.glob(pattern):
        try:
            handle = open(path, encoding="utf-8", errors="replace")
        except OSError:
            continue
        files += 1
        has_read = has_create = False
        for line in handle:
            try:
                event = json.loads(line)
            except ValueError:
                continue
            message = event.get("message")
            if not isinstance(message, dict):
                continue
            usage = message.get("usage")
            if not isinstance(usage, dict):
                continue
            read = usage.get("cache_read_input_tokens", 0) or 0
            create = usage.get("cache_creation_input_tokens", 0) or 0
            totals["input"] += usage.get("input_tokens", 0) or 0
            totals["output"] += usage.get("output_tokens", 0) or 0
            totals["cache_read"] += read
            totals["cache_creation"] += create
            has_read = has_read or read > 0
            has_create = has_create or create > 0
        handle.close()
        with_read += int(has_read)
        with_create += int(has_create)
    return files, with_read, with_create, dict(totals)


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    pattern = argv[0] if argv else os.environ.get("CLAUDE_TRANSCRIPTS_GLOB") or os.path.join(
        os.path.expanduser("~"), ".claude", "projects", "*", "*.jsonl")
    files, with_read, with_create, totals = scan(pattern)
    print(_msg("_tokcount.files_scanned"), files)
    print(_msg("_tokcount.files_with_cache_read_0"), with_read)
    print(_msg("_tokcount.files_with_cache_creation_0"), with_create)
    print("totals", totals)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
