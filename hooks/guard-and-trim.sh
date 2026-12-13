#!/usr/bin/env bash
# Claude Code PreToolUse Bash safety hook.
# Reads Claude Code tool JSON from stdin and exits 2 (block) on catastrophic commands
# or accidental secret dumps. Silent (exit 0) on normal developer commands.

set -euo pipefail

PAYLOAD="$(cat)"
CMD="$(python3 -c '
import json, sys
try:
    d = json.loads(sys.stdin.read())
    print(d.get("tool_input", {}).get("command", ""))
except Exception:
    print("")
' <<< "$PAYLOAD")"

[[ -z "$CMD" ]] && exit 0

block() {
  echo "BLOCKED by claude-devkit safety hook: $1" >&2
  exit 2
}

# shellcheck disable=SC2016
re_rm_rf='rm[[:space:]]+-[a-zA-Z]*r[a-zA-Z]*f[a-zA-Z]*[[:space:]]+(/|/\*|~|\$HOME)([[:space:]]|$)'
# shellcheck disable=SC2016
re_rm_fr='rm[[:space:]]+-[a-zA-Z]*f[a-zA-Z]*r[a-zA-Z]*[[:space:]]+(/|/\*|~|\$HOME)([[:space:]]|$)'
re_force='git[[:space:]]+push.*(--force|-f)'
re_branch='(main|master)'
re_reset='git[[:space:]]+reset[[:space:]]+--hard[[:space:]]+HEAD~'
re_secret='(cat|head|tail|less|more)[[:space:]]+[^|]*(\.env(\.|$)|id_rsa|id_ed25519|\.pem)'

# Catastrophic filesystem wipes
if [[ "$CMD" =~ $re_rm_rf ]] || [[ "$CMD" =~ $re_rm_fr ]]; then
  block "refusing recursive force delete on root or home directory"
fi

# Force push directly to protected default branches
if [[ "$CMD" =~ $re_force ]] && [[ "$CMD" =~ $re_branch ]]; then
  block "refusing force-push to main/master; push to a feature branch instead"
fi

# Hard reset discarding uncommitted work without explicit user intent
if [[ "$CMD" =~ $re_reset ]]; then
  block "refusing destructive git reset --hard HEAD~; stash or confirm first"
fi

# Direct printing of raw secret files to stdout
if [[ "$CMD" =~ $re_secret ]]; then
  block "refusing to print secret file contents to agent context"
fi

exit 0
