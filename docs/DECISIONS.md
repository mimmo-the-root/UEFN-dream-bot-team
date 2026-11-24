# Gate rule decisions

- 2026-11-24: Gate rules pin MAX_FAILS=3 and ALLOWED=(python, python3, node, pytest); runnable refuses python -c, node -e and drive-letter or absolute paths; safe_output refuses absolute, drive-letter and .. paths. Applied by: OpenCode (T-136).
