# Remote Control compatibility by router mode

Claude Code turns Remote Control off when ANTHROPIC_BASE_URL points anywhere but api.anthropic.com.

| mode  | works | why                                         | what to do                          |
|-------|-------|---------------------------------------------|-------------------------------------|
| paid  | yes   | plan only, no router in the path            | restart Cod after switching to it   |
| auto  | no    | Cod goes through the router on this PC      | switch to paid and restart Cod      |
| safe  | no    | Cod goes through the router on this PC      | switch to paid and restart Cod      |
| free  | no    | router in the path, free models             | switch to paid and restart Cod      |

Notes:
- Starting one session with `cod.cmd --plan` also goes straight to Claude.
- Changing between paid and the other modes needs a restart of Cod.
- Source: https://code.claude.com/docs/en/remote-control (Requirements, API endpoint).
