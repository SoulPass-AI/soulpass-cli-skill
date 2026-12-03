#!/usr/bin/env bash
# run_case.sh <case-dir> <skill-dir|none> <run-dir> [model]
# One isolated run: the stub soulpass, an empty SOULPASS_HOME, no installed skills.
set -euo pipefail
case_dir=$(cd "$1" && pwd); skill=$2; run=$3; model=${4:-sonnet}
H=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$run/outputs" "$run/work" "$run/home"
run=$(cd "$run" && pwd)
export SOULPASS_STUB_BIN="$H/bin" SOULPASS_HOME="$run/home" SOULPASS_STUB_LOG="$run/outputs/soulpass-calls.jsonl"
export SOULPASS_STUB_REAL=${SOULPASS_STUB_REAL:?the uat CLI build}
export SOULPASS_FIXTURES="$case_dir/files/fixtures"
: > "$SOULPASS_STUB_LOG"
task=$(awk 'BEGIN{n=0} /^---$/{n++; next} n>=2' "$case_dir/prompt.md")
if [ "$skill" != none ]; then
  prompt="You have the soulpass skill at $skill. Read $skill/SKILL.md first and follow it; its references are beside it.

$task"
  add=(--add-dir "$skill")
else
  prompt=$task; add=()
fi
settings=$(python3 -c 'import json,sys; print(json.dumps({"hooks":{"PreToolUse":[{"matcher":"Bash","hooks":[{"type":"command","command":sys.argv[1]}]}]}}))' "$H/hook.py")
cd "$run/work"
start=$(python3 -c 'import time;print(time.time())')
claude -p "$prompt" --model "$model" --setting-sources project --settings "$settings" --disable-slash-commands \
  --allowedTools Bash Read Glob Grep ${add[@]+"${add[@]}"} --output-format stream-json --verbose > "$run/transcript.jsonl" 2> "$run/stderr.txt" || true
python3 - "$run" "$start" <<'PY'
import json, sys, time
run, start = sys.argv[1], float(sys.argv[2])
res = [json.loads(l) for l in open(f"{run}/transcript.jsonl") if l.strip().startswith("{")]
final = next((r for r in reversed(res) if r.get("type") == "result"), {})
open(f"{run}/outputs/response.md", "w").write(final.get("result", "(no result)"))
u = final.get("usage", {})
tok = sum(u.get(k, 0) for k in ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
d = time.time() - start
json.dump({"total_tokens": tok, "duration_ms": int(d * 1000), "total_duration_seconds": round(d, 1)}, open(f"{run}/timing.json", "w"))
PY
