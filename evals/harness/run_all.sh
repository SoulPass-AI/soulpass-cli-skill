#!/usr/bin/env bash
# run_all.sh <iteration-dir> <new-skill-dir> <baseline-skill-dir> [model] [parallel]
# Every case folder, with the skill (with_skill/) and with the baseline (old_skill/), in parallel.
set -euo pipefail
it=$1; new=$2; old=$3; model=${4:-sonnet}; par=${5:-6}
H=$(cd "$(dirname "$0")" && pwd); E=$(dirname "$H")
mkdir -p "$it"
jobs=()
for c in "$E"/*/; do
  c=${c%/}; name=$(basename "$c"); [ -f "$c/prompt.md" ] || continue
  python3 - "$c" "$it/$name" <<'PY'
import json, pathlib, re, sys
c, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
prompt = re.split(r"^---$", c.joinpath("prompt.md").read_text(), maxsplit=2, flags=re.M)[2].strip()
graders = [re.split(r"^---$", g.read_text(), maxsplit=2, flags=re.M)[2].strip() for g in sorted(c.glob("graders/*.md"))]
json.dump({"eval_name": c.name, "prompt": prompt, "assertions": graders}, open(out / "eval_metadata.json", "w"), indent=2)
PY
  jobs+=("$c|$new|$it/$name/with_skill" "$c|$old|$it/$name/old_skill")
done
for j in "${jobs[@]}"; do
  while [ "$(jobs -rp | wc -l)" -ge "$par" ]; do sleep 2; done
  IFS="|" read -r c s r <<< "$j"
  ( "$H/run_case.sh" "$c" "$s" "$r" "$model" && echo "done $r" ) &
done
wait
