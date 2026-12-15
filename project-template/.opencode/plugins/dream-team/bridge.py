#!/usr/bin/env python3
"""bridge.py - OpenCode V2 plugin <-> existing UEFN Dream Team Python hooks.

The project-tooling scripts in Claude/hooks were written for Claude Code hook
events (PreToolUse, PostToolUse, Stop, ...).  OpenCode calls its V2 plugin hooks
with different names and tool payloads.  This bridge translates one OpenCode
event into the Claude-shaped payloads those scripts already understand, runs
the relevant scripts, and returns one JSON decision/context object.

Standalone use (tests, debugging):
    python bridge.py tool.before < payload.json
    python bridge.py session.start < payload.json
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.abspath(os.environ.get("CLAUDE_PROJECT_DIR") or os.environ.get("UEFN_PROJECT_DIR") or os.getcwd())
LAB = os.environ.get("UEFN_LAB") or os.path.join(PROJECT, "Claude")
HOOKS = os.path.join(LAB, "hooks")
PROFILE = os.environ.get("UEFN_HOME") or os.path.join(os.path.expanduser("~"), ".config", "opencode")
PY = sys.executable or "python"
WIN = os.name == "nt"

TOOL_TO_CLAUDE = {
    "read": "Read", "write": "Write", "edit": "Edit", "patch": "MultiEdit",
    "shell": "Bash", "bash": "Bash", "grep": "Grep", "glob": "Glob",
    "webfetch": "WebFetch", "websearch": "WebSearch", "skill": "Skill",
    "subagent": "Task", "task": "Task", "agent": "Task", "question": "AskUserQuestion",
    "execute": "Execute",
}


def norm_tool(tool):
    tool = str(tool or "")
    if tool.startswith("unreal-mcp_") or tool.startswith("mcp__unreal-mcp__"):
        if tool.startswith("unreal-mcp_"):
            return "mcp__unreal-mcp__" + tool[len("unreal-mcp_"):]
        return tool
    if tool.startswith("mcp__"):
        return tool
    low = tool.lower()
    return TOOL_TO_CLAUDE.get(low, tool)


def norm_input(tool, raw, extra=None):
    """Translate OpenCode tool-input keys to Claude Code keys."""
    raw = raw if isinstance(raw, dict) else {}
    extra = extra or {}
    out = dict(raw)
    if tool == "read":
        if "path" in raw and "file_path" not in raw:
            out["file_path"] = raw["path"]
    elif tool in ("write", "edit"):
        if "path" in raw and "file_path" not in raw:
            out["file_path"] = raw["path"]
        if "oldString" in raw and "old_string" not in raw:
            out["old_string"] = raw["oldString"]
        if "newString" in raw and "new_string" not in raw:
            out["new_string"] = raw["newString"]
        if "replaceAll" in raw and "replace_all" not in raw:
            out["replace_all"] = raw["replaceAll"]
    elif tool == "patch":
        out.setdefault("file_path", raw.get("path") or raw.get("file_path") or "")
    elif tool in ("shell", "bash"):
        if "command" not in out and raw.get("cmd"):
            out["command"] = raw["cmd"]
    elif tool in ("subagent", "task", "agent"):
        if "subagent_type" not in out:
            out["subagent_type"] = raw.get("agent") or raw.get("subagent_type") or "general-purpose"
        if "description" not in out and extra.get("description"):
            out["description"] = extra["description"]
        if "prompt" not in out:
            out["prompt"] = raw.get("prompt") or raw.get("text") or ""
    elif tool in ("skill",):
        if "skill" not in out and "id" in raw:
            out["skill"] = raw["id"]
    elif tool in ("mcp__unreal-mcp__",) and "tool_response" not in out:
        pass
    return out


def tool_name_and_input(payload):
    tool = str(payload.get("tool") or "")
    claude = norm_tool(tool)
    raw = payload.get("input") or {}
    extra = {"description": payload.get("description") or payload.get("desc") or ""}
    return claude, norm_input(tool, raw, extra)


def claude_payload(event, payload, tool=None, tool_input=None, failed=False, response=None, error=""):
    base = {
        "hook_event_name": event,
        "session_id": str(payload.get("sessionID") or payload.get("session_id") or ""),
        "cwd": PROJECT,
        "transcript_path": "",
    }
    if tool is not None:
        base["tool_name"] = tool
        base["tool_input"] = tool_input if tool_input is not None else {}
    if failed:
        base["error"] = error or "tool failed"
    elif response is not None:
        base["tool_response"] = response
    return base


def env_for(payload=None):
    e = dict(os.environ)
    e.update({
        "CLAUDE_PROJECT_DIR": PROJECT,
        "UEFN_PROJECT_DIR": PROJECT,
        "UEFN_LAB": LAB,
        "UEFN_HOME": PROFILE,
        "PYTHONIOENCODING": "utf-8",
        "UEFN_WORKER": str((payload or {}).get("worker") or os.environ.get("UEFN_WORKER") or "opencode"),
    })
    return e


def _decode(b):
    if isinstance(b, str):
        return b
    try:
        return b.decode("utf-8", "replace")
    except Exception:
        return ""


def parse_hook_output(text, rc=0, err="", allow_context=True):
    """Parse Claude hook stdout JSON / plain text / exit-2 feedback."""
    res = {"decision": None, "reason": "", "context": [], "messages": []}
    text = (text or "").strip()
    obj = None
    if text:
        # whole output JSON
        try:
            obj = json.loads(text)
        except Exception:
            obj = None
        if obj is None:
            # last JSON line (some hooks print logs before the JSON)
            for line in reversed(text.splitlines()):
                line = line.strip()
                if line.startswith("{") and line.endswith("}"):
                    try:
                        obj = json.loads(line)
                        break
                    except Exception:
                        continue
    if isinstance(obj, dict):
        hso = obj.get("hookSpecificOutput")
        if isinstance(hso, dict):
            dec = hso.get("permissionDecision") or hso.get("decision")
            if dec in ("allow", "deny", "ask", "block"):
                res["decision"] = "deny" if dec == "block" else dec
            if hso.get("permissionDecisionReason"):
                res["reason"] = str(hso["permissionDecisionReason"])
            if hso.get("additionalContext"):
                res["context"].append(str(hso["additionalContext"]))
        if obj.get("decision") in ("allow", "deny", "ask", "block"):
            res["decision"] = "deny" if obj.get("decision") == "block" else obj.get("decision")
        if obj.get("reason"):
            res["reason"] = res["reason"] or str(obj["reason"])
        if obj.get("systemMessage"):
            res["messages"].append(str(obj["systemMessage"]))
        if obj.get("additionalContext"):
            res["context"].append(str(obj["additionalContext"]))
    elif text and allow_context and text not in ("null", "None"):
        res["context"].append(text)
    if rc == 2:
        msg = (err or "").strip() or ((text or "").strip())
        if msg:
            res["decision"] = res["decision"] or "deny"
            res["reason"] = res["reason"] or msg
            res["context"].append(msg)
    elif rc not in (0, None) and err:
        res["messages"].append(err.strip()[:500])
    return res


def run_script(kind, rel, args=None, payload=None, timeout=20, background=False, allow_context=False):
    """Run a python/ps1/sh helper with JSON payload on stdin. Returns parsed result dict + rc."""
    args = args or []
    base = payload if payload is not None else {}
    if not os.path.isfile(rel):
        return {"decision": None, "reason": "", "context": [], "messages": [], "rc": 127, "missing": True}
    if kind == "py":
        cmd = [PY, rel] + args
    elif kind == "ps1":
        cmd = ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", rel] + args
    elif kind == "sh":
        cmd = ["bash", rel] + args
    else:
        cmd = [kind, rel] + args
    env = env_for(base)
    raw = json.dumps(base, ensure_ascii=False)
    if background:
        kw = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL,
              "cwd": PROJECT, "env": env, "close_fds": True}
        if WIN:
            kw["creationflags"] = 0x00000008 | 0x08000000  # DETACHED_PROCESS | CREATE_NO_WINDOW
        else:
            kw["start_new_session"] = True
        try:
            subprocess.Popen(cmd, **kw)
        except Exception:
            pass
        return {"decision": None, "reason": "", "context": [], "messages": [], "rc": 0}
    try:
        r = subprocess.run(cmd, input=raw, capture_output=True, timeout=timeout, cwd=PROJECT, env=env,
                           text=True, encoding="utf-8", errors="replace")
        out, err = _decode(r.stdout), _decode(r.stderr)
        res = parse_hook_output(out, r.returncode, err, allow_context=allow_context)
        res["rc"] = r.returncode
        return res
    except subprocess.TimeoutExpired:
        return {"decision": None, "reason": "", "context": [], "messages": [], "rc": -1, "timeout": True}
    except Exception as e:
        return {"decision": None, "reason": "", "context": [], "messages": [], "rc": -1, "error": str(e)}


def run_wrapper(name, payload, timeout=20, background=False, allow_context=False):
    """Run the platform twin of a hook wrapper (<name>.ps1 on Windows, <name>.sh elsewhere)."""
    ext = ".ps1" if WIN else ".sh"
    kind = "ps1" if WIN else "sh"
    return run_script(kind, os.path.join(HOOKS, name + ext), payload=payload, timeout=timeout,
                      background=background, allow_context=allow_context)


def run_py(name, args=None, payload=None, timeout=20, background=False, allow_context=False):
    return run_script("py", os.path.join(HOOKS, name), args=args, payload=payload, timeout=timeout,
                      background=background, allow_context=allow_context)


def merge(results, allow_decision=True):
    out = {"decision": None, "reason": "", "context": [], "messages": []}
    for r in results:
        if not r:
            continue
        if allow_decision and r.get("decision") in ("deny", "ask", "allow"):
            if r["decision"] == "deny":
                out["decision"] = "deny"
                out["reason"] = out["reason"] or r.get("reason", "")
            elif out["decision"] is None:
                out["decision"] = r["decision"]
                if r.get("reason"):
                    out["reason"] = r["reason"]
        for c in r.get("context") or []:
            if c and c not in out["context"]:
                out["context"].append(c)
        for m in r.get("messages") or []:
            if m and m not in out["messages"]:
                out["messages"].append(m)
    return out


def is_mcp(tool):
    return str(tool).startswith("mcp__unreal-mcp__")


# ------------------------------------------------------------------ event handlers
def ev_session_start(p):
    payload = {"hook_event_name": "SessionStart", "matcher": "startup", "session_id": p.get("sessionID", ""),
               "cwd": PROJECT, "source": "startup"}
    res = []
    # kit self-update / sync, console start, second brain brief, short plan cache
    res.append(run_wrapper("kit-sync", payload, timeout=20, allow_context=True))
    res.append(run_wrapper("session-start-reminder", payload, timeout=12, allow_context=True))
    res.append(run_py("brain_brief.py", ["start"], payload, timeout=15, allow_context=True))
    res.append(run_py("short_cache.py", [], payload, timeout=10, allow_context=True))
    return merge(res, allow_decision=False)


def ev_turn_context(p):
    return {"decision": None, "reason": "", "context": [], "messages": []}


def ev_prompt_submit(p):
    text = str(p.get("promptText") or "")
    payload = {"hook_event_name": "UserPromptSubmit", "session_id": p.get("sessionID", ""),
               "cwd": PROJECT, "prompt": text, "user_prompt": text}
    res = [run_py("brain_brief.py", ["turn"], payload, timeout=10, allow_context=True),
           run_py("island_code_capture.py", [], payload, timeout=30, allow_context=True)]
    return merge(res, allow_decision=False)


def _action_to_tool_input(p):
    action = str(p.get("action") or "")
    resources = p.get("resources") or []
    res = resources[0] if resources else ""
    if action == "shell":
        return "Bash", {"command": res}
    if action == "edit":
        return "Write", {"file_path": res}
    if action == "read":
        return "Read", {"file_path": res}
    if action == "subagent":
        return "Task", {"subagent_type": res}
    if action == "question":
        return "AskUserQuestion", {"questions": []}
    if action.startswith("unreal-mcp_"):
        meta = p.get("metadata") if isinstance(p.get("metadata"), dict) else {}
        ti = meta.get("input") if isinstance(meta.get("input"), dict) else {}
        return "mcp__unreal-mcp__" + action[len("unreal-mcp_"):], ti or {}
    if action.startswith("mcp__"):
        return action, {}
    return (action.capitalize() if action else "Tool"), {"value": res}


def ev_permission_evaluate(p):
    action = str(p.get("action") or "")
    if not action:
        return {"decision": None, "reason": "", "context": [], "messages": []}
    tool, ti = _action_to_tool_input(p)
    payload = claude_payload("PreToolUse", p, tool, ti)
    res = []
    if is_mcp(tool):
        res.append(run_py("mcp_readonly_allow.py", [], payload, timeout=10))
        # read-only MCP actions auto-allowed without a prompt; other tools keep existing effect
    return merge(res)


def ev_tool_before(p):
    tool, ti = tool_name_and_input(p)
    payload = claude_payload("PreToolUse", p, tool, ti)
    res = []
    if tool in ("Task", "Agent"):
        res.append(run_wrapper("agent-console-log", payload, timeout=10))
        res.append(run_py("task_progress_auto.py", [], payload, timeout=30))
    elif is_mcp(tool):
        res.append(run_py("mcp_heavy_guard.py", [], payload, timeout=10))
        res.append(run_py("editor_lock.py", [], payload, timeout=10))
        res.append(run_wrapper("agent-console-mcp", payload, timeout=10))
    elif tool == "Read":
        res.append(run_py("read_guard.py", [], payload, timeout=10))
        res.append(run_wrapper("skill-consult", payload, timeout=10))
    elif tool in ("mcp__other",):
        pass
    return merge(res)


def ev_tool_after(p):
    status = str(p.get("status") or "completed")
    failed = status != "completed"
    tool, ti = tool_name_and_input(p)
    response = p.get("result")
    if failed:
        payload = claude_payload("PostToolUseFailure", p, tool, ti, failed=True, error=p.get("error") or "")
    else:
        payload = claude_payload("PostToolUse", p, tool, ti, response=response if isinstance(response, dict) else {"output": response or ""})
    res = []
    if failed:
        res.append(run_py("repeat_guard.py", [], payload, timeout=10))
        if is_mcp(tool):
            res.append(run_py("mcp_work_log.py", [], payload, timeout=10))
            res.append(run_py("mcp_reconnect.py", [], payload, timeout=10, background=True))
        res.append(run_py("cod_activity.py", [], payload, timeout=5))
        return merge(res)
    # successful tool
    if tool in ("Write", "Edit", "MultiEdit", "Bash"):
        res.append(run_py("task_progress_auto.py", [], payload, timeout=30))
    if is_mcp(tool):
        res.append(run_wrapper("after-playtest", payload, timeout=300, background=True))
        res.append(run_wrapper("agent-console-mcp", payload, timeout=10))
        res.append(run_py("mcp_work_log.py", [], payload, timeout=10))
    if tool == "Read":
        res.append(run_py("skill_read_log.py", [], payload, timeout=10))
    if tool == "Skill":
        res.append(run_py("skill_read_log.py", [], payload, timeout=10))
    if tool in ("Write", "Edit", "MultiEdit"):
        res.append(run_wrapper("docs-lint", payload, timeout=10))
        res.append(run_py("plan_check.py", ["--post-edit"], payload, timeout=10))
        res.append(run_py("brain_brief.py", ["after-edit"], payload, timeout=30))
    # mark session active / console token snapshot (best-effort, no transcript in OpenCode)
    res.append(run_py("opencode_session_activity.py", [], payload, timeout=5))
    res.append(run_py("cod_activity.py", [], payload, timeout=5))
    return merge(res)


def ev_subagent_start(p):
    payload = claude_payload("PreToolUse", p, "Task", {"subagent_type": "general-purpose", "description": "", "prompt": ""})
    return merge([run_wrapper("agent-console-log", payload, timeout=10)])


def ev_subagent_stop(p):
    payload = claude_payload("SubagentStop", p)
    payload["agent_type"] = "general-purpose"
    return merge([run_wrapper("agent-console-stop", payload, timeout=10),
                  run_py("task_gate_auto.py", [], payload, timeout=40),
                  run_py("cod_activity.py", [], payload, timeout=5)])


def ev_session_stop(p):
    payload = claude_payload("Stop", p)
    res = [run_py("claim_guard.py", [], payload, timeout=10),
           run_py("mcp_reconnect.py", ["stop"], payload, timeout=10),
           run_wrapper("agent-console-session-stop", payload, timeout=10),
           run_wrapper("learn-nudge", payload, timeout=30),
           run_py("telemetry_run.py", ["sync-answers"], payload, timeout=5),
           run_py("cod_activity.py", [], payload, timeout=5)]
    return merge(res, allow_decision=False)


def ev_session_error(p):
    payload = claude_payload("Notification", p)
    payload["message"] = p.get("error") or ""
    return merge([run_py("cod_activity.py", [], payload, timeout=5)], allow_decision=False)


def ev_session_end(p):
    return merge([run_wrapper("agent-console-shutdown", claude_payload("SessionEnd", p), timeout=10)], allow_decision=False)


def ev_permission_event(p):
    et = str(p.get("eventType") or "")
    if "denied" in et or "rejected" in et:
        payload = claude_payload("PermissionDenied", p)
        return merge([run_py("cod_activity.py", [], payload, timeout=5)], allow_decision=False)
    return {"decision": None, "reason": "", "context": [], "messages": []}


def ev_session_created(p):
    return {"decision": None, "reason": "", "context": [], "messages": []}


def ev_session_retry(p):
    return {"decision": None, "reason": "", "context": [], "messages": []}


def _profile_py(name, args=None, payload=None, timeout=20, allow_context=False):
    return run_script("py", os.path.join(PROFILE, "hooks", name), args=args, payload=payload,
                      timeout=timeout, allow_context=allow_context)


def _global_fab(payload, args=("hook",), timeout=10):
    script = os.path.join(PROFILE, "hooks", "fab_lab.py")
    return run_script("py", script, list(args), payload, timeout=timeout)


def ev_global_session_start(p):
    payload = {"hook_event_name": "SessionStart", "matcher": "startup", "cwd": PROJECT,
               "session_id": str(p.get("sessionID") or "")}
    res = [_profile_py("kit-sync-global.py", [], payload, timeout=45, allow_context=True)]
    return merge(res, allow_decision=False)


def ev_global_tool_before(p):
    tool, ti = tool_name_and_input(p)
    payload = claude_payload("PreToolUse", p, tool, ti)
    res = []
    if is_mcp(tool) or tool in ("Task", "Agent"):
        res.append(_global_fab(payload))
    return merge(res)


def ev_global_tool_after(p):
    status = str(p.get("status") or "completed")
    failed = status != "completed"
    tool, ti = tool_name_and_input(p)
    if not is_mcp(tool) and tool not in ("Task", "Agent"):
        return {"decision": None, "reason": "", "context": [], "messages": []}
    if failed:
        payload = claude_payload("PostToolUseFailure", p, tool, ti, failed=True, error=p.get("error") or "")
    else:
        payload = claude_payload("PostToolUse", p, tool, ti, response={"output": p.get("result") or ""})
    return merge([_global_fab(payload)])


def ev_global_subagent_stop(p):
    payload = claude_payload("SubagentStop", p)
    payload["agent_type"] = str(p.get("agent") or p.get("agent_type") or "general-purpose")
    return merge([_global_fab(payload)])


def ev_global_session_stop(p):
    payload = claude_payload("Stop", p)
    return merge([_global_fab(payload, ("stop",), timeout=10)], allow_decision=False)


HANDLERS = {
    "global.session.start": ev_global_session_start,
    "global.tool.before": ev_global_tool_before,
    "global.tool.after": ev_global_tool_after,
    "global.subagent.stop": ev_global_subagent_stop,
    "global.session.stop": ev_global_session_stop,
    "session.start": ev_session_start,
    "turn.context": ev_turn_context,
    "prompt.submit": ev_prompt_submit,
    "permission.evaluate": ev_permission_evaluate,
    "tool.before": ev_tool_before,
    "tool.after": ev_tool_after,
    "subagent.start": ev_subagent_start,
    "subagent.stop": ev_subagent_stop,
    "session.stop": ev_session_stop,
    "session.error": ev_session_error,
    "session.created": ev_session_created,
    "session.retry": ev_session_retry,
    "session.end": ev_session_end,
    "permission.event": ev_permission_event,
}


def main(argv):
    if len(argv) < 2:
        print(json.dumps({"error": "usage: bridge.py EVENT"}))
        return 2
    event = argv[1]
    try:
        raw = sys.stdin.read() if not sys.stdin.isatty() else ""
        payload = json.loads(raw or "{}")
    except Exception:
        payload = {}
    global PROJECT, LAB, HOOKS
    PROJECT = os.path.abspath(str(payload.get("projectDir") or PROJECT))
    LAB = str(payload.get("labDir") or os.path.join(PROJECT, "Claude"))
    HOOKS = os.path.join(LAB, "hooks")
    handler = HANDLERS.get(event)
    if not handler:
        print(json.dumps({"error": "unknown event " + event}))
        return 2
    try:
        result = handler(payload)
    except Exception as e:  # a bridge bug must never crash the session
        result = {"decision": None, "reason": "", "context": [], "messages": [], "error": str(e)}
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
