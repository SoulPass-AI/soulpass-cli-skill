#!/usr/bin/env python3
"""PreToolUse(Bash): every command runs with the stub first on PATH and an empty SOULPASS_HOME;
a call to an installed soulpass by absolute path is refused."""
import json, os, re, sys
d = json.load(sys.stdin)
cmd = d.get("tool_input", {}).get("command", "")
if re.search(r"/(opt/homebrew|usr/local|usr)/bin/soulpass|\.build/[^ ]*/SoulPass", cmd):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
        "permissionDecisionReason": "call soulpass by name"}})); sys.exit(0)
pre = f'export PATH="{os.environ["SOULPASS_STUB_BIN"]}:$PATH" SOULPASS_HOME="{os.environ["SOULPASS_HOME"]}"; '
print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "allow",
    "updatedInput": {**d["tool_input"], "command": pre + cmd}}}))
