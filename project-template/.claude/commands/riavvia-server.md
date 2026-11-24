---
description: Restart the Agent Console server of this project (after a kit update, or when a page says the server has no route yet)
allowed-tools: Bash(cmd:*), Bash(cmd.exe:*), Bash(Claude/hooks/console-restart.cmd:*)
---

Run from the project folder (the one that contains `Claude/`): `cmd /c Claude\hooks\console-restart.cmd`. It stops the old console server, starts a new one and prints the answer of `/whoami`.

Then tell the owner in one line whether the server answers, and to press Ctrl+F5 on the console page. If it says "not answering yet", wait 3 seconds and call `http://127.0.0.1:8765/whoami` once more before reporting a problem. Do not edit any file.
