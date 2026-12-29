#!/usr/bin/env python3
"""log_archive.py - read a rotated log as one file: the archived days plus the live file (T-844).

tools/debug_log_rotate.py moves past days to <dir>/archive/<name>-<day>.gz. Every reader that counts lines goes through
here, so the numbers are the same before and after a rotation. Stdlib only, never raises."""
import glob
import gzip
import os

_CACHE = {}   # archive path -> ((mtime_ns, size), lines); the console asks every second
CACHE_LINES = 100000   # T-1046: lines kept in memory over all archived days; the least recently read day goes first


def archives(path):
    """The day archives of one log, oldest first."""
    path = os.fspath(path)
    if os.path.isfile(os.path.join(os.path.dirname(path), "archive", os.path.basename(path) + "-summary.json")):
        return []   # the first version's archives are copies of rows the live file still holds (the rotator sets them aside)
    pat = os.path.join(glob.escape(os.path.join(os.path.dirname(path), "archive")),
                       glob.escape(os.path.basename(path)) + "-[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9].gz")
    return sorted(glob.glob(pat))


def _split(data):
    return [ln.decode("utf-8", "replace") for ln in data.splitlines(True)]


def _archived(ap):
    try:
        st = os.stat(ap)
        key = (st.st_mtime_ns, st.st_size)
        hit = _CACHE.pop(ap, None)
        if not hit or hit[0] != key:
            with gzip.open(ap, "rb") as f:
                hit = (key, _split(f.read()))
        if len(hit[1]) <= CACHE_LINES:
            _CACHE[ap] = hit   # back at the end: most recently read
            while sum(len(v[1]) for v in list(_CACHE.values())) > CACHE_LINES:
                _CACHE.pop(next(iter(_CACHE)), None)
        return hit[1]
    except (OSError, EOFError):
        return []


def _live(path):
    try:
        with open(path, "rb") as f:
            return _split(f.read())
    except OSError:
        return []


def lines(path):
    """All lines (with their line end), archived days first."""
    out = []
    for ap in archives(path):
        out += _archived(ap)
    return out + _live(os.fspath(path))


def tail(path, n):
    """The last n lines; older archives are only opened when the newer ones are not enough."""
    out = _live(os.fspath(path))
    for ap in reversed(archives(path)):
        if len(out) >= n:
            break
        out = _archived(ap) + out
    return out[-n:]


def exists(path):
    return os.path.isfile(path) or bool(archives(path))
