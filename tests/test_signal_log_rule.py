#!/usr/bin/env python3
"""T-1031 (B-038): the QA agent is told that the Verse signals are in the editor log."""
import os
import sys

text = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "user-level-agents", "qa-regression.md"), encoding="utf-8").read()
if "UnrealEditorFortnite.log" not in text or "not in `FortniteGame.log`" not in text:
    sys.exit("FAIL qa-regression.md does not name the log with the signals")
print("test_signal_log_rule: ok")
