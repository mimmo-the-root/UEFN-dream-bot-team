import json, os, sys
import os as _os, sys as _sys
_sys.path.append(_os.path.dirname(_os.path.abspath(__file__)))
from kit_messages import t as _msg  # noqa: E402
settings, script = sys.argv[1], sys.argv[2]
cmd = ("powershell.exe -NoProfile -ExecutionPolicy Bypass -Command \"& { if (Get-Command py -ErrorAction SilentlyContinue) "
       "{ py -3 '%s' } else { python '%s' } }\"" % (script, script))
d = {}
if os.path.isfile(settings):
    d = json.load(open(settings, encoding="utf-8"))
changed = False
ss = d.setdefault("hooks", {}).setdefault("SessionStart", [])
if any("kit-sync-global" in h.get("command", "") for e in ss for h in e.get("hooks", [])):
    print(_msg("install-global-hook.global_update_hook_already_present"))
else:
    ss.append({"matcher": "startup", "hooks": [{"type": "command", "command": cmd, "timeout": 30}]})
    changed = True
    print(_msg("install-global-hook.global_update_hook_added_to"))
# v1.109.1: Fab lab. A Fab product has no kit files, so the MCP ledger is recorded from the profile (fab_lab.py hook).
lab = os.path.join(os.path.dirname(script), "fab_lab.py")
lab_cmd = ("powershell.exe -NoProfile -ExecutionPolicy Bypass -Command \"& { if (Get-Command py -ErrorAction SilentlyContinue) "
           "{ py -3 '%s' hook } else { python '%s' hook } }\"" % (lab, lab))
for ev in ("PostToolUse", "PostToolUseFailure"):
    lst = d["hooks"].setdefault(ev, [])
    if any("fab_lab" in h.get("command", "") for e in lst for h in e.get("hooks", [])):
        print(_msg("install-global-hook.fab_lab_hook_already_present") % ev)
        continue
    lst.append({"matcher": "mcp__unreal-mcp__.*", "hooks": [{"type": "command", "command": lab_cmd, "timeout": 10}]})
    changed = True
    print(_msg("install-global-hook.fab_lab_hook_added_to") % ev)
for ev, matcher in (("PreToolUse", "Task|Agent"), ("SubagentStop", None)):
    lst = d["hooks"].setdefault(ev, [])
    if any("fab_lab" in h.get("command", "") for e in lst for h in e.get("hooks", [])):
        continue
    entry = {"hooks": [{"type": "command", "command": lab_cmd, "timeout": 10}]}
    if matcher:
        entry["matcher"] = matcher
    lst.append(entry)
    changed = True
    print(_msg("install-global-hook.fab_lab_hook_added_to") % ev)
stop_cmd = lab_cmd.replace(" hook }", " stop }").replace(" hook'" , " stop'") if False else ("powershell.exe -NoProfile -ExecutionPolicy Bypass -Command \"& { if (Get-Command py -ErrorAction SilentlyContinue) "
            "{ py -3 '%s' stop } else { python '%s' stop } }\"" % (lab, lab))
lst = d["hooks"].setdefault("Stop", [])
if not any("fab_lab" in h.get("command", "") for e in lst for h in e.get("hooks", [])):
    lst.append({"hooks": [{"type": "command", "command": stop_cmd, "timeout": 10}]})
    changed = True
    print(_msg("install-global-hook.fab_lab_hook_stop_added"))
if changed:
    json.dump(d, open(settings, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
