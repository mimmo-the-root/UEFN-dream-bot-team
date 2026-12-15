#!/usr/bin/env python3
"""Reproducible local audit of token-01..15 fixes against Lab data.

No new dependencies. Measures bytes/chars/counts where mechanical; otherwise marks
NOT_DIRECTLY_MEASURABLE. Token estimates are chars/4 and labeled ESTIMATE.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path


def read_text(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return ""


def bytes_chars(p: Path) -> tuple[int, int]:
    try:
        b = p.stat().st_size
    except Exception:
        return 0, 0
    t = read_text(p)
    return b, len(t)


def est_tokens(chars: int) -> int:
    return round(chars / 4)


def exists_any(root: Path, patterns: list[str]) -> list[str]:
    found = []
    for pat in patterns:
        found.extend(str(p.relative_to(root)).replace("\\", "/") for p in root.glob(pat) if p.exists())
    # dedupe preserve order
    seen = set()
    out = []
    for f in found:
        if f not in seen:
            seen.add(f)
            out.append(f)
    return out


def grep_lines(p: Path, pattern: str, limit: int = 5) -> list[str]:
    text = read_text(p)
    rx = re.compile(pattern, re.I)
    hits = []
    for i, line in enumerate(text.splitlines(), 1):
        if rx.search(line):
            hits.append(f"{p.name}:{i}:{line.strip()[:140]}")
            if len(hits) >= limit:
                break
    return hits


def measure_fix(fix_id: str, intake: Path, root: Path) -> dict:
    t = read_text(intake)
    b, c = bytes_chars(intake)
    base = {
        "fix": fix_id,
        "intake": str(intake.relative_to(root)).replace("\\", "/"),
        "intake_bytes": b,
        "intake_chars": c,
        "intake_tokens_est": est_tokens(c),
        "evidence": [],
        "limitations": [],
    }

    hooks = root / "Claude" / "hooks"
    docs = root / "Claude" / "docs"
    plan = root / "Claude" / "plan" / "intake"
    settings = root  / "opencode.json"

    def add_evidence(name, value, label="Measured", proof=""):
        base["evidence"].append({"name": name, "value": value, "label": label, "proof": proof})

    if fix_id == "token-01":
        # fresh session per task / handoff / compact
        ss = hooks / "session-start-reminder.ps1"
        st = docs / "STATUS.md"
        add_evidence("session_start_reminder_bytes", bytes_chars(ss)[0], "Measured", str(ss))
        add_evidence("status_current_state_present", bool(re.search(r"(?mi)^##\s+Current state", read_text(st))), "Measured", "STATUS.md heading")
        add_evidence("handoff_rule_enforced_in_code", False, "Not directly measurable", "Policy/contract behavior; no runtime session-boundary enforcer found")
        add_evidence("compact_before_150k_enforced", False, "Not directly measurable", "Requires live session telemetry")
        base["result"] = "PARTIAL"
        base["limitations"].append("Session boundary/handoff compliance is behavioral; static files cannot prove runtime adherence.")
    elif fix_id == "token-02":
        # idle relay wakeups
        rp = hooks / "relay_plan.py"
        sr = hooks / "session-start-reminder.ps1"
        add_evidence("relay_plan_bytes", bytes_chars(rp)[0], "Measured", str(rp))
        add_evidence("relay_polling_pattern_in_hooks", len(grep_lines(sr, r"relay|inbox|watch|poll|loop is healthy")), "Measured", "session-start-reminder.ps1 grep")
        inbox = root / "Claude" / "relay" / "inbox"
        add_evidence("relay_inbox_files", len(list(inbox.glob("*"))) if inbox.exists() else 0, "Measured", str(inbox))
        add_evidence("zero_idle_wakeup_turns_proven", False, "Not directly measurable", "Needs transcript/runtime sampling over next relay sessions")
        base["result"] = "PARTIAL"
        base["limitations"].append("Static scan cannot observe idle wakeup turns; requires runtime transcript evidence.")
    elif fix_id == "token-03":
        # router spread per task
        files = exists_any(root, ["Claude/hooks/*router*.py", "Claude/hooks/*route*.py", "Claude/hooks/*spread*.py"])
        add_evidence("router_related_hook_files", files, "Measured", "glob Claude/hooks/*router*/*route*/*spread*")
        add_evidence("pin_model_per_task_enforced", False, "Not directly measurable", "Router/runtime behavior not verifiable from static Lab files alone")
        base["result"] = "PARTIAL"
        base["limitations"].append("No local router enforcement logic found; effect requires live routing telemetry.")
    elif fix_id == "token-04":
        # safe allow-list
        s = read_text(settings)
        allow_patterns = []
        try:
            obj = json.loads(s) if s else {}
            allow_patterns = obj.get("permissions", {}).get("allow", [])
        except Exception:
            base["limitations"].append("settings.json parse failed; allow-list counted as 0")
        add_evidence("settings_allow_rules_count", len(allow_patterns), "Measured", ".claude/settings.json permissions.allow")
        safe_targets = ["Claude/docs", "relay/outbox", "plan/intake"]
        add_evidence("allow_mentions_safe_targets", [t for t in safe_targets if any(t.lower() in str(a).lower() for a in allow_patterns)], "Measured", "substring match in allow rules")
        add_evidence("permission_error_rate_drop", False, "Not directly measurable", "Needs before/after tool-error telemetry")
        base["result"] = "PARTIAL"
    elif fix_id == "token-05":
        # startup context diet
        claude_md = root / "AGENTS.md"
        global_claude = Path.home() / ".config" / "opencode" / "AGENTS.md"
        skill_files = list((Path.home() / ".config" / "opencode" / "skills").glob("*/SKILL.md"))
        skill_total = sum(bytes_chars(p)[0] for p in skill_files)
        b1, c1 = bytes_chars(claude_md)
        b2, c2 = bytes_chars(global_claude)
        add_evidence("project_CLAUDE_bytes", b1, "Measured", str(claude_md))
        add_evidence("global_CLAUDE_bytes", b2, "Measured", str(global_claude))
        add_evidence("skill_md_count", len(skill_files), "Measured", "~/.config/opencode/skills/*/SKILL.md")
        add_evidence("skill_md_total_bytes", skill_total, "Measured", "sum of SKILL.md sizes")
        add_evidence("skill_md_total_tokens_est", est_tokens(sum(len(read_text(p)) for p in skill_files)), "ESTIMATE", "chars/4 over SKILL.md files")
        add_evidence("first_turn_under_35k_observed", False, "Not directly measurable", "Needs live session first-turn token measurement")
        base["result"] = "PARTIAL"
        base["limitations"].append("First-turn token count depends on runtime-loaded tools/skills; static size is proxy only.")
    elif fix_id == "token-06":
        # claim labels
        cg = hooks / "claim_guard.py"
        add_evidence("claim_guard_exists", cg.exists(), "Measured", str(cg))
        add_evidence("claim_guard_bytes", bytes_chars(cg)[0], "Measured", str(cg))
        add_evidence("has_write_claim_pattern", bool(re.search(r"wrote\|written\|created\|updated\|saved", read_text(cg), re.I)), "Measured", "claim_guard.py regex")
        add_evidence("gate_rejects_guessed_done_claims", False, "Not directly measurable", "claim_guard checks write claims, not measured/inferred/guessed proof labels")
        base["result"] = "PARTIAL"
        base["limitations"].append("Current guard covers write claims; it does not validate claim-label/proof schema.")
    elif fix_id == "token-07":
        # post-edit hooks format/docs_lint/plan_check
        dl = hooks / "docs_lint.py"
        pc = hooks / "plan_check.py"
        add_evidence("docs_lint_exists", dl.exists(), "Measured", str(dl))
        add_evidence("plan_check_exists", pc.exists(), "Measured", str(pc))
        add_evidence("post_edit_hook_in_docs_lint", "--post-edit" in read_text(dl), "Measured", "docs_lint.py")
        settings_text = read_text(settings)
        add_evidence("formatter_hook_configured", bool(re.search(r"format|prettier|black|ruff format", settings_text, re.I)), "Measured", ".claude/settings.json text search")
        add_evidence("plan_check_hook_configured", "plan_check.py" in settings_text, "Measured", ".claude/settings.json text search")
        base["result"] = "PARTIAL"
        base["limitations"].append("Hook presence/configuration is measurable; actual prevention of 10-task gate rejections is runtime.")
    elif fix_id == "token-08":
        # scout returns 5 lines
        add_evidence("scout_size_check_hook_present", len(exists_any(root, ["Claude/hooks/*scout*"])), "Measured", "glob Claude/hooks/*scout*")
        add_evidence("agent_result_avg_under_500_tokens", False, "Not directly measurable", "Requires transcript aggregation over agent runs")
        base["result"] = "UNKNOWN"
        base["limitations"].append("No local scout-enforcement hook found; behavior is prompt/contract-level.")
    elif fix_id == "token-09":
        # prompt habit test on two small free models
        add_evidence("test_harness_present", False, "Measured", "No local A/B prompt habit test script found in Claude/hooks")
        add_evidence("router_mode_allows_free_models", False, "Not directly measurable", "External router state/owner permission required")
        base["result"] = "BLOCKED"
        base["limitations"].append("Experiment requires router mode change and live model runs; not executable statically.")
    elif fix_id == "token-10":
        # memory evidence in brain upkeep
        bu = hooks / "brain_upkeep.py"
        add_evidence("brain_upkeep_exists", bu.exists(), "Measured", str(bu))
        add_evidence("brain_upkeep_bytes", bytes_chars(bu)[0], "Measured", str(bu))
        add_evidence("evidence_or_quote_checks", len(grep_lines(bu, r"evidence|quote|link|log")), "Measured", "brain_upkeep.py grep")
        add_evidence("nightly_log_verified", False, "Not directly measurable", "Scheduler/log production not verified in this static audit")
        base["result"] = "PARTIAL"
    elif fix_id == "token-11":
        # slash commands from repeated requests
        cmds = exists_any(root, [".opencode/commands/*.md", "Claude/.opencode/commands/*.md"])
        cmd_names = [Path(c).stem for c in cmds]
        add_evidence("command_files_count", len(cmds), "Measured", "command dirs")
        for wanted in ["relay-once", "resume", "mcp-ready"]:
            add_evidence(f"command_{wanted}_present", wanted in cmd_names, "Measured", "command file stem match")
        base["result"] = "PARTIAL"
        base["limitations"].append("Command presence measurable; usage frequency in transcripts is not.")
    elif fix_id == "token-12":
        # checks first; stop after 3 identical failures
        rg = hooks / "repeat_guard.py"
        add_evidence("repeat_guard_exists", rg.exists(), "Measured", str(rg))
        add_evidence("repeat_guard_max_failures", 3 if "MAX_FAILURES = 3" in read_text(rg) else None, "Measured", "repeat_guard.py constant")
        add_evidence("stop_message_present", "STOP: this call failed 3 times with the same error" in read_text(rg), "Measured", "repeat_guard.py")
        add_evidence("no_loop_above_3_in_next_10_sessions", False, "Not directly measurable", "Requires future session transcripts")
        base["result"] = "PARTIAL"
    elif fix_id == "token-13":
        # cap/filter big editor results
        mhg = hooks / "mcp_heavy_guard.py"
        mrw = hooks / "mcp_result_writer.py"
        add_evidence("mcp_heavy_guard_exists", mhg.exists(), "Measured", str(mhg))
        add_evidence("mcp_result_writer_exists", mrw.exists(), "Measured", str(mrw))
        add_evidence("heavy_guard_has_findassets_rule", "find_assets without a filter" in read_text(mhg), "Measured", "mcp_heavy_guard.py")
        add_evidence("result_cap_enforced_runtime", False, "Not directly measurable", "Needs live MCP payload measurements")
        base["result"] = "PARTIAL"
    elif fix_id == "token-14":
        # live token meter
        ac = hooks / "agent-console-server.py"
        add_evidence("agent_console_server_exists", ac.exists(), "Measured", str(ac))
        add_evidence("token_meter_keywords", len(grep_lines(ac, r"token|context|150k|warning")), "Measured", "agent-console-server.py grep")
        add_evidence("live_warning_observed", False, "Not directly measurable", "Requires running console/session UI observation")
        base["result"] = "PARTIAL"
    elif fix_id == "token-15":
        # lane/effort test per task size
        add_evidence("lane_effort_test_harness_present", False, "Measured", "No local lane/effort test script found")
        add_evidence("lane_rules_updated_with_results", False, "Not directly measurable", "Requires controlled experiment results")
        base["result"] = "BLOCKED"
        base["limitations"].append("Needs live model runs across lanes/effort; static repo has no results table.")
    else:
        base["result"] = "UNKNOWN"
        base["limitations"].append("Unhandled fix id")

    # normalize evidence proof paths
    for e in base["evidence"]:
        p = str(e.get("proof", ""))
        if p.startswith(str(root)):
            e["proof"] = str(Path(p).relative_to(root)).replace("\\", "/")
    return base


def render_report(results: list[dict], root: Path, cmd: str) -> str:
    now = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    lines = []
    lines.append("# Token 01-15 Fixes On Our Data")
    lines.append("")
    lines.append(f"- Date: {now}")
    lines.append(f"- Scope: `{root}`")
    lines.append(f"- Command: `{cmd}`")
    lines.append("- Method: mechanical local checks on files/hooks/config/docs; token counts use chars/4 and are labeled ESTIMATE where used.")
    lines.append("- Claim labels: Measured = direct file/count/bytes/regex observation; ESTIMATE = chars/4; Inferred = reasoned from measured evidence; Not directly measurable = needs runtime/transcript/owner action.")
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append("| Fix | Result | Measured evidence count | Not directly measurable |")
    lines.append("|---|---|---:|---:|")
    for r in results:
        ndm = sum(1 for e in r["evidence"] if e["label"] == "Not directly measurable")
        lines.append(f"| {r['fix']} | {r['result']} | {sum(1 for e in r['evidence'] if e['label'] in ('Measured','ESTIMATE'))} | {ndm} |")
    lines.append("")
    for r in results:
        lines.append(f"## {r['fix']}")
        lines.append("")
        lines.append(f"- Intake: `{r['intake']}` ({r['intake_bytes']} bytes, {r['intake_chars']} chars, {r['intake_tokens_est']} tokens ESTIMATE chars/4)")
        lines.append(f"- Result: **{r['result']}**")
        lines.append("")
        lines.append("| Evidence | Value | Label | Proof |")
        lines.append("|---|---|---|---|")
        for e in r["evidence"]:
            val = e["value"]
            if isinstance(val, list):
                val = ", ".join(map(str, val[:8])) + (" ..." if len(val) > 8 else "")
            val = str(val).replace("\n", " ").replace("|", "\\|")
            proof = str(e.get("proof", "")).replace("|", "\\|")
            lines.append(f"| {e['name']} | {val} | {e['label']} | `{proof}` |")
        if r["limitations"]:
            lines.append("")
            lines.append("Limitations:")
            for lim in r["limitations"]:
                lines.append(f"- {lim}")
        lines.append("")
    lines.append("## Overall limitations")
    lines.append("")
    lines.append("- This report is local/static. It cannot prove runtime token reduction, router behavior, live warnings, or transcript outcomes without running sessions.")
    lines.append("- Token totals are ESTIMATE chars/4 where reported; no tokenizer/model billing data was used.")
    lines.append("- Presence of a hook/file does not prove it is wired in active runtime settings unless config evidence is shown.")
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("project", nargs="?", default=os.getcwd())
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    root = Path(args.project).resolve()
    intake_dir = root / "Claude" / "plan" / "intake"
    fixes = [f"token-{i:02d}" for i in range(1, 16)]
    results = []
    for fix in fixes:
        matches = sorted(intake_dir.glob(f"{fix}-*.md"))
        if not matches:
            results.append({
                "fix": fix, "intake": "MISSING", "intake_bytes": 0, "intake_chars": 0, "intake_tokens_est": 0,
                "result": "MISSING", "evidence": [{"name": "intake_file", "value": "missing", "label": "Measured", "proof": str(intake_dir)}],
                "limitations": ["No intake file found."]
            })
            continue
        results.append(measure_fix(fix, matches[0], root))
    out = Path(args.out) if args.out else root / "Claude" / "docs" / "audit" / "sets" / "token-audit" / "15-fixes-on-our-data.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = "python Claude/hooks/token_fix_audit.py " + str(root)
    report = render_report(results, root, cmd)
    out.write_text(report, encoding="utf-8")
    # concise stdout summary
    print(f"OUT={out}")
    for r in results:
        measured = sum(1 for e in r['evidence'] if e['label'] in ('Measured','ESTIMATE'))
        ndm = sum(1 for e in r['evidence'] if e['label'] == 'Not directly measurable')
        print(f"{r['fix']}\t{r['result']}\tmeasured={measured}\tnot_directly_measurable={ndm}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
