#!/usr/bin/env python3
# No-op formatter for Verse/UEFN project.
# Exists so the PostToolUse formatter hook exits cleanly on every Edit/Write.
# Verse has no auto-formatter; if one is added later, wire it here.
import sys
sys.exit(0)
