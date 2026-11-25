# Gate rule decisions

- 2026-11-24: Gate rules pin MAX_FAILS=3 and ALLOWED=(python, python3, node, pytest); runnable refuses python -c, node -e and drive-letter or absolute paths; safe_output refuses absolute, drive-letter and .. paths. Applied by: OpenCode (T-136).
- 2026-11-25: Robustness targets (PIANO-modello-completo) are pinned in data/robustness-targets.json: max 1 blocked window per day, 0 context losses, paid tokens at most 20 percent, at least 80 percent first-pass acceptance, Pro use at most 50 percent, at most 2 owner interventions per day; the owner confirms or changes them in T-151. Applied by: Claude (T-150).
