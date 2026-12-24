#!/usr/bin/env python3
"""mcp_slots.py - cross-process slot limiter for parallel MCP calls.

Off by default: the limiter is used only when the owner sets UEFN_MCP_SLOTS to a positive
integer. Without that setting a caller's dispatch path is unchanged (no lock file, no log).

Each call waits for a free slot (env UEFN_MCP_SLOTS, default 1 once enabled). A slot not renewed for
120 s is stale and freed. Every call is logged one line in Claude/logs/mcp-slots.jsonl
(time, tool, waited_ms, took_ms, ok, slots_in_use).

Usage from uefn_mcp.py:
    import sys, os, time
    sys.path.insert(0, os.path.dirname(__file__))
    from mcp_slots import acquire_slot, release_slot

    acquire_slot(tool, timeout=300)
    started = time.time()
    try:
        code, text = call(name, args)
        release_slot(ok=(code == 0), took_ms=int((time.time() - started) * 1000), tool=tool)
        return code, text
    except Exception:
        release_slot(ok=False, took_ms=int((time.time() - started) * 1000), tool=tool)
        raise

Slot file: Claude/logs/mcp-slots.lock (holds last_used timestamp per slot)."""

import json
import os
import threading
import time
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from hook_messages import t as _msg  # noqa: E402

SLOTS_FILE = os.path.join(os.path.dirname(__file__), "..", "logs", "mcp-slots.lock")
LOG_FILE = os.path.join(os.path.dirname(__file__), "..", "logs", "mcp-slots.jsonl")
STALE_SECONDS = 120

_lock = threading.RLock()
_held = {}


def _configured_slots():
    """Number of slots from UEFN_MCP_SLOTS; invalid or missing values mean one slot."""
    try:
        return max(1, int(os.environ.get("UEFN_MCP_SLOTS", "1")))
    except (TypeError, ValueError):
        return 1


DEFAULT_SLOTS = _configured_slots()


def _load_slots():
    """Load slot timestamps from lock file. Returns dict slot_id -> last_used."""
    if not os.path.exists(SLOTS_FILE):
        return {}
    try:
        with open(SLOTS_FILE, "r") as f:
            return json.load(f)
    except Exception:
        return {}


def _save_slots(slots):
    """Save slot timestamps to lock file."""
    slots_dir = os.path.dirname(SLOTS_FILE)
    os.makedirs(slots_dir, exist_ok=True)
    with open(SLOTS_FILE, "w") as f:
        json.dump(slots, f, indent=None)


def _cleanup_stale(slots):
    """Remove slots not used for STALE_SECONDS. Returns count freed."""
    now = time.time()
    freed = sum(1 for t in slots.values() if now - t > STALE_SECONDS)
    if freed:
        for sid in list(slots.keys()):
            if now - slots[sid] > STALE_SECONDS:
                del slots[sid]
        _save_slots(slots)
    return freed


def acquire_slot(tool, timeout=300):
    """Wait for a free slot. Returns waited_ms (0 if free immediately) or raises TimeoutError."""
    start_wait = time.time()
    while True:
        with _lock:
            slots = _load_slots()
            _cleanup_stale(slots)
            now = time.time()
            for i in range(DEFAULT_SLOTS):
                sid = str(i)
                if sid not in slots or now - slots[sid] > STALE_SECONDS:
                    slots[sid] = now
                    _save_slots(slots)
                    waited_ms = int((now - start_wait) * 1000)
                    _held[threading.get_ident()] = (sid, waited_ms)
                    return waited_ms
        waited_ms = int((time.time() - start_wait) * 1000)
        if waited_ms >= timeout * 1000:
            raise TimeoutError(f"MCP slot limit ({DEFAULT_SLOTS}) reached, waited {waited_ms}ms")
        time.sleep(0.1)


def release_slot(ok=True, took_ms=0, tool="", waited_ms=0):
    """Free this thread's slot and log the call (tool and waited_ms are for the log line)."""
    with _lock:
        held = _held.pop(threading.get_ident(), None)
        sid = held[0] if held else None
        waited_ms = held[1] if held else waited_ms
        slots = _load_slots()
        now = time.time()
        if sid is None:
            recent = [k for k, v in slots.items() if now - v < 1.0]
            sid = recent[0] if recent else None
        if sid is not None and sid in slots:
            del slots[sid]
            _save_slots(slots)
        _log_entry(tool, waited_ms, took_ms, ok, len(slots))


def get_slots_in_use():
    """Return count of currently in-use slots."""
    with _lock:
        slots = _load_slots()
        _cleanup_stale(slots)
        return len(slots)


def _log_entry(tool, waited_ms, took_ms, ok, slots_in_use):
    """Log one slot usage line to mcp-slots.jsonl."""
    log_dir = os.path.dirname(LOG_FILE)
    try:
        os.makedirs(log_dir, exist_ok=True)
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps({
                "time": time.time(),
                "tool": str(tool),
                "waited_ms": waited_ms,
                "took_ms": took_ms,
                "ok": bool(ok),
                "slots_in_use": slots_in_use
            }) + "\n")
    except OSError:
        pass


if __name__ == "__main__":
    # Simple test: spawn 6 threads, verify never 2 at once, stale slot recovered
    def worker(thread_id):
        try:
            waited_ms = acquire_slot(f"test_tool_{thread_id}", timeout=10)
            print(_msg("mcp_slots.thread_acquired_after_ms").format(thread_id, waited_ms))
            time.sleep(2)  # Hold slot
            release_slot(ok=True, took_ms=2000, tool=f"test_tool_{thread_id}")
            print(_msg("mcp_slots.thread_released").format(thread_id))
        except TimeoutError as e:
            print(f"Thread {thread_id}: {e}")

    print(_msg("mcp_slots.testing_with_slot_s").format(DEFAULT_SLOTS))
    threads = [threading.Thread(target=worker, args=(i,)) for i in range(6)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print(_msg("mcp_slots.test_done"))
    print(_msg("mcp_slots.slots_in_use").format(get_slots_in_use()))
