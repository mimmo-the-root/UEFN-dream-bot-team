"""Reload console helper modules whose file changed after the server loaded them.

The console server is a long running process: without this, a kit update only reaches
the pages after a manual restart (new HTML talking to old Python).
"""
import importlib
import os
import sys
import time

NAMES = ("recipes_status", "mcp_map", "console_state", "new_recipes")
_STARTED = time.time()
_seen = {}


def refresh(names=NAMES):
    """Reload every loaded module in names whose source changed. Never raises."""
    done = []
    for name in names:
        mod = sys.modules.get(name)
        try:
            stamp = os.path.getmtime(mod.__file__)
            if stamp != _seen.get(name) and (name in _seen or stamp > _STARTED):
                importlib.reload(mod)
                done.append(name)
            _seen[name] = stamp
        except Exception:
            continue  # not loaded yet, or a half written file: keep the old code, retry next request
    return done
