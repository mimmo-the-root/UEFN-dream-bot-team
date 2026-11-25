#!/usr/bin/env python3
"""resilience.py - five failure paths that degrade locally and log one cause line (T-154).

Every function returns a dict instead of raising to the owner: {"scenario","degraded","reason","fallback","log_line"}.
The log is append-only and contains one short cause per call; no prompt text, secrets or full paths.
"""
import contextlib
import io
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
USER_HOOKS = os.path.join(ROOT, "user-level-hooks")
HOOKS = os.path.join(ROOT, "project-template", "Claude", "hooks")
for path in (TOOLS, USER_HOOKS, HOOKS):
    if path not in sys.path:
        sys.path.insert(0, path)

import check_done_reachable as CR
import pipeline_guardian as PG
import provider_rating as PR
import router_errors as RE
import telemetry_run as TR


def _record(scenario, reason, fallback, log_path, extra=None):
    reason = str(reason).replace("\n", " ")[:160]
    line = "%s | %s | %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), scenario, reason)
    try:
        os.makedirs(os.path.dirname(os.path.abspath(log_path)), exist_ok=True)
        with open(log_path, "a", encoding="utf-8", newline="\n") as handle:
            handle.write(line + "\n")
    except OSError:
        pass
    out = {"scenario": scenario, "degraded": True, "reason": reason, "fallback": fallback, "log_line": line}
    if extra:
        out.update(extra)
    return out


def provider_429(chain, status, retry_after, clock, log_path):
    """A 429 rests one provider and tries the next one; the owner sees one cause line, not an exception."""
    try:
        provider = chain[0]
        skip = {}
        pause = RE.mark_failure(skip, provider, status, retry_after, rng=lambda: 0.5, clock=clock)
        remaining = RE.chain_after(chain, skip, clock)
        cause = RE.classify_status(status)
        return _record("provider_429", "%s: %s resting %g s" % (cause, provider, pause),
                       remaining[0] if remaining else "no provider left", log_path,
                       {"pause_s": pause, "chain": remaining})
    except Exception as error:
        return _record("provider_429", "caught %s: %s" % (type(error).__name__, str(error)[:80]),
                       "skip this provider and continue", log_path)


def empty_usage_file(path, t0, t1, log_path):
    """An empty or broken usage ledger resolves to unknown/none, never to an agent type or alias."""
    try:
        with open(path, encoding="utf-8") as handle:
            text = handle.read().strip()
        ledger = json.loads(text) if text else {}
        model, models, source = TR.resolve(t0, t1, ledger, {})
        return _record("empty_usage_file", "usage ledger has no model for this window: %s/%s" % (model, source),
                       "write unknown with model_source none", log_path, {"model": model, "source": source})
    except Exception as error:
        return _record("empty_usage_file", "caught %s: %s" % (type(error).__name__, str(error)[:80]),
                       "write unknown with model_source none", log_path, {"model": "unknown", "source": "none"})


def missing_hook(component, lab, log_path):
    """A hook file that is not installed is skipped once; the pipeline cycle keeps running."""
    try:
        name, command, warning = PG.safe_component(component, lab)
        if command is not None:
            return _record("missing_hook_file", "component %s is installed" % name, "run it", log_path)
        cause = warning or "missing hook: %s" % name
        if warning:
            cause = "missing script: %s" % os.path.basename(warning.split(": ", 1)[-1])
        return _record("missing_hook_file", cause,
                       "skip this component and continue", log_path)
    except Exception as error:
        return _record("missing_hook_file", "caught %s: %s" % (type(error).__name__, str(error)[:80]),
                       "skip this component and continue", log_path)


def unreachable_sha(repo, branch, task, sha, log_path):
    """A Done row whose sha is outside the release branch stays visible with one reachability cause."""
    try:
        row = "| %s | test | Done %s |" % (task, sha)
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            fails, count, warnings = CR.check(repo, branch, [(task, row)])
        reason = "sha %s not reachable from %s" % (sha, branch) if fails else "sha %s is reachable" % sha
        return _record("task_sha_not_reachable", reason,
                       "keep the row for the planner, do not crash the check", log_path,
                       {"fails": len(fails), "rows": count, "warnings": warnings})
    except Exception as error:
        return _record("task_sha_not_reachable", "caught %s: %s" % (type(error).__name__, str(error)[:80]),
                       "keep the row for the planner, do not crash the check", log_path)


def dead_free_provider(usage, provider, chain, log_path):
    """A free provider with no successful requests is rested; the next one answers."""
    try:
        models = [m for m in usage.get("models", {}).values() if isinstance(m, dict)
                  and (m.get("provider") or "").split("/")[0] == provider]
        rating = PR.rate_provider(provider, models, paid=False)
        dead = bool(rating["requests"]) and (rating["success_rate"] or 0) <= 0.5
        remaining = [p for p in chain if not (dead and p == provider)]
        reason = ("%s has %d%% success over %d requests" %
                  (provider, round(100 * (rating["success_rate"] or 0)), rating["requests"])) if dead else \
                 ("%s is usable: %d%% success" % (provider, round(100 * (rating["success_rate"] or 0))))
        return _record("dead_free_provider", reason,
                       remaining[0] if remaining else "no provider left", log_path,
                       {"rating": rating["rating"], "chain": remaining})
    except Exception as error:
        return _record("dead_free_provider", "caught %s: %s" % (type(error).__name__, str(error)[:80]),
                       "skip this provider and continue", log_path)
