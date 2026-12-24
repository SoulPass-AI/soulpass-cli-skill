#!/usr/bin/env python3
"""Fail when the skill names a command or flag the installed CLI does not have.

The CLI's `soulpass schema --full` is the source of truth for commands and flags; this
skill only points at them. In code spans and code blocks, every `soulpass <command> --flag` (and every
backticked `<command> --flag` in a table) in soulpass/SKILL.md, its references/ and README.md must
resolve to a command in the schema, each flag to that command (or an ancestor
or, for a group, a subcommand — the rule soulpass-ai's check-cli-docs.mjs
applies), and each `--chain X` to a name in the schema's `chains` (a read) or
`writeChains` (anything else).

    python3 scripts/check-cli.py                 # runs `soulpass schema --full`
    python3 scripts/check-cli.py schema.json     # or reads a saved schema
"""
import json, pathlib, re, subprocess, sys

root = pathlib.Path(__file__).resolve().parent.parent
skill = root / "soulpass"  # the folder that is installed; the repository around it is not
schema = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else json.loads(
    subprocess.run(["soulpass", "schema", "--full"], check=True, capture_output=True, text=True).stdout)

reads = set()  # paths whose effects are read_only: any `chains` name; the rest write
tree = {}  # path -> flags legal on it: its own, its ancestors' and (for a group) its descendants'
def walk(commands, prefix, inherited):
    for c in commands:
        path = f"{prefix} {c['name']}".strip()
        own = set()
        for a in c.get("arguments", []):
            if not a["name"].startswith("-"):
                continue
            own.add(a["name"]); own.update(a.get("aliases") or [])
            if str(a.get("inverse", "")).startswith("-"): own.add(a["inverse"])
        tree[path] = own | inherited
        if c.get("effects", {}).get("kind") == "read_only": reads.add(path)
        walk(c.get("commands") or [], path, own | inherited)
walk(schema["commands"], "", set())
for path in sorted(tree, key=len, reverse=True):  # a group also accepts what its subcommands take
    parent = path.rsplit(" ", 1)[0] if " " in path else None
    if parent: tree[parent] |= tree[path]
top = {p.split()[0] for p in tree}
if "chains" not in schema or "writeChains" not in schema:
    sys.exit(f"soulpass {schema.get('toolVersion')} prints a schema without `chains` / `writeChains`: it is older than this skill. "
             "Check against a newer build: `swift run SoulPass schema --full > schema.json` in soulpass-cli, then `python3 scripts/check-cli.py schema.json`.")
chains, write_chains = set(schema["chains"]), set(schema["writeChains"])

problems = []
for file in [skill / "SKILL.md", root / "README.md", *sorted((skill / "references").glob("*.md"))]:
    fenced, continued = False, ""
    for n, line in enumerate(file.read_text().splitlines(), 1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if fenced:
            line = continued + re.sub(r"(^|\s)#.*", "", line)
            continued = line[:-1] if line.endswith("\\") else ""
            if continued: continue
        # The product is written soulpass too, so a sentence or a comment that says it names no command.
        code = re.findall(r"`([^`]+)`", line)
        spans = [c for c in code if c.split()[0] in top]
        if fenced:
            code.append(line)
        spans += [m[len("soulpass "):] for c in code for m in re.findall(r"(?<!\[)soulpass [^|\n;]*", c)]  # not `[soulpass markets · …]`, a quoted block's header
        for span in spans:
            words = [w.split("|")[0] for w in span.split()]
            if not words or not re.fullmatch(r"[a-z][a-z-]*", words[0]):
                continue
            path = next((" ".join(words[:k]) for k in (3, 2, 1) if " ".join(words[:k]) in tree), None)
            if path is None:
                problems.append(f"{file.name}:{n}: no command `soulpass {span.strip()[:50]}`")
                continue
            for flag in re.findall(r"(?<![\w-])(--[a-z][a-z0-9-]*)", span):
                if flag not in tree[path]:
                    problems.append(f"{file.name}:{n}: `{path}` has no {flag}")
            for chain in re.findall(r"--chain ([A-Z][A-Z0-9_]*)", span):
                legal = chains if path in reads else write_chains
                if chain not in legal:
                    problems.append(f"{file.name}:{n}: `{path}` cannot use --chain {chain} in this release")

print("\n".join(problems) or f"PASS: skill matches soulpass {schema.get('toolVersion')}")
sys.exit(1 if problems else 0)
