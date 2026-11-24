---
description: Restart the Agent Console server of this project (after a kit update, or when a page says the server has no route yet)
allowed-tools: Bash(python Claude/hooks/console_restart.py), Bash(py -3 Claude/hooks/console_restart.py), Bash(python3 Claude/hooks/console_restart.py)
---

Run exactly ONE command from the project folder (the one that contains `Claude/`): `python Claude/hooks/console_restart.py` (if `python` is missing use `py -3`). Do not compose your own PowerShell, taskkill or Stop-Process command: the script already stops the old console server and starts the new one, and it is the only command that is pre-approved for this.

Report its single output line to the owner in one sentence, and remind them to press Ctrl+F5 on the console page. If it says it does not answer yet, wait 5 seconds and run the same command once more before reporting a problem. Do not edit any file.
