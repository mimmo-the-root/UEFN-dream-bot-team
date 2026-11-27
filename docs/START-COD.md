# Start Cod

Run these from the project folder (the saved mode from the Models page is used when no flag is given).

- `cod.cmd` - starts with the saved mode (default mixed: work on free models; the plan is used only for the safety check while login and budget allow).
- `cod.cmd --paid` - work on your Claude plan through the router; at the weekly budget limit it switches to free by itself.
- `cod.cmd --mixed` - work on free models; the paid plan is used only for the safety check while login and budget allow, otherwise a local verdict.
- `cod.cmd --free` - free models only through the router; your plan is never used.

Other arguments are passed on to claude.
