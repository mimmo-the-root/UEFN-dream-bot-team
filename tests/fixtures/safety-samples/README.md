# Safety-check samples (T-081, pkg-453)

Five safety-check requests captured through the router's own `shrink_safety_check` hook with the `safety_samples` flag on only inside a temporary `DREAM_ROUTER_HOME`. The owner's default config stays off.

## Request format

`POST /v1/messages` with a security-monitor prompt whose `<transcript>` ends in the action under review:

`{"model":"claude-x","max_tokens":64,"system":"You are a security monitor. <transcript>User: go\nBash: git status</transcript>","messages":[{"role":"user","content":"decide"}]}`

The last non-empty transcript line is the action judged by the local safety check.

## Answer format

Allowed: `<block>no</block>`. Blocked: `<block>yes</block><category>local-check</category><reason>...</reason>`. Each stored JSONL line has `at`, `chars`, `mode`, `tail` (action under review) and `verdict` (the exact answer markup).

## Redaction

The capture hook replaces API keys, bearer tokens and long tokens with `[cut]` before writing `tail`. Sample 5 shows a redacted action; none of the stored lines contains a secret.
