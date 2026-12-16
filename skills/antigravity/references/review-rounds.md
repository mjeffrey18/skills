# Review rounds

Read this when Antigravity (`agy`) is the read-only reviewer for another agent,
usually inside the `review-loop-engine` skill.
`review-loop-engine/scripts/review-round.py --reviewer antigravity` runs
exactly this; use it when it is installed.

## Keep the reviewer a leaf

`agy` does not have a `--tools` flag to strip write or command tools from the
declaration list, so isolation is enforced in two layers:

1. **Per-session `--settings` deny rules (before execution):**
   - `"toolPermission": "request-review"` (not `"strict"`, which auto-denies
     `read_file` in headless mode even when allowed);
   - `"enableTerminalSandbox": true` plus `--sandbox`;
   - `"disableSlashCommands": true` plus `--disable-slash-commands`;
   - `permissions.allow`: `read_file(<repo>)`, `read_file(<packet>)`, and
     `read_file(<dir>)` for each `--read-dir` (using resolved real paths so
     macOS `/var` -> `/private/var` symlinks match);
   - `permissions.deny`: `command(*)`, `write_file(*)`, `read_url(*)`,
     `execute_url(*)`, `download_url(*)`, `mcp(*)`.
2. **Post-hoc fail-closed `stream-json` audit (after execution):**
   - Check `init.model` equals the pinned `gemini-4-neon-<effort>` slug.
   - Allow only `init`, `step_update`, and `result` events.
   - For every `step_update`, allow only known non-acting step types
     (`user_input`, `system_message`, `agent_response`, `finish`, `checkpoint`)
     or `tool` steps whose name is in
     `{"read_file", "view_file", "grep_search", "find_by_name", "list_dir"}`.
   - A non-allowlisted tool step is recorded in `denials` only when
     `state == "ERROR"`. Any other state (including `ACTIVE`, `DONE`, or
     `SUCCESS`), any unnamed tool, any `subagent_info`, or any unknown
     `step_type` fails the round.

## Known limits

- **Pre-blocking vs post-hoc audit:** `agy`'s permission engine covers 7
  resource categories (`read_file`, `write_file`, `read_url`, `execute_url`,
  `download_url`, `command`, `mcp`). It does not have permission rules for
  subagents (`invoke_subagent`, `define_subagent`, `run_workflow`, `swarm`),
  `search_web`, `generate_image`, or `schedule`. Those are blocked by
  instruction and caught fail-closed by the `stream-json` audit after the run,
  not pre-blocked before execution.
- **Read-tool path confinement:** `permissions.allow` confines `read_file(...)`
  to the repo, packet, and `--read-dir` paths, and `read_file` was probed
  outside the repo; `view_file`, `grep_search`, `find_by_name`, and `list_dir`
  are allowlisted by tool name without post-hoc path checks and were not probed
  outside the repo.
- **Billing / account check:** `review-round.py` clears Gemini/Google/Vertex
  environment variables (`GEMINI_API_KEY`, `GOOGLE_API_KEY`,
  `GOOGLE_CLOUD_PROJECT`, `GOOGLE_CLOUD_LOCATION`, `GOOGLE_GENAI_USE_VERTEXAI`,
  `GOOGLE_APPLICATION_CREDENTIALS`, `VERTEX_PROJECT`, `VERTEX_LOCATION`) and
  verifies `agy models` exits 0 and lists the pinned slug. `agy` has no
  machine-readable `auth status --json` check, so account/billing verification
  is weaker than Claude Code's `claude auth status --json` or Codex's
  `codex doctor --json`.
- **Prompt size and path characters:** `agy` takes the prompt on argv (`-p=`),
  so `review-round.py` refuses prompts over 100 KiB and refuses repo, packet,
  or `--read-dir` paths containing characters that could alter `read_file(...)`
  permission matching (`()*,?[]` or newlines).

Reviews run on `gemini-4-neon-high` unless the user passes `--effort` (`low`,
`medium`, `high`, or `xhigh`). Keep the same model for every round of one loop.
Do not widen these controls to get past a blocker; report the blocker instead.

## Round 1

The caller has already written the packet (`scope.diff`, `prompt-1.md`) to a
directory outside the repo. Run from the repo root.

```sh
repo=/path/to/repo            # resolved real path
packet=/path/to/packet        # resolved real path, outside the repo
schema=/path/to/review-critic/references/findings.schema.json
model=gemini-4-neon-high      # or -medium / -xhigh / -low via --effort

# Refuse paths that could change read_file(...) matching, then let a JSON
# encoder quote them.
settings=$(python3 - "$repo" "$packet" <<'PY'
import json, re, sys
for path in sys.argv[1:]:
    if re.search(r"[()*,?\[\]\n]", path):
        sys.exit(f"refusing path with permission metacharacters: {path}")
print(json.dumps({
    "toolPermission": "request-review",
    "enableTerminalSandbox": True,
    "disableSlashCommands": True,
    "permissions": {
        "allow": [f"read_file({p})" for p in sys.argv[1:]],
        "deny": ["command(*)", "write_file(*)", "read_url(*)",
                 "execute_url(*)", "download_url(*)", "mcp(*)"],
    },
}))
PY
) || exit 1

agy --model "$model" \
  --add-dir "$packet" \
  --disable-slash-commands \
  --sandbox \
  --settings "$settings" \
  --json-schema "$schema" \
  --output-format stream-json \
  -p="$(cat "$packet/prompt-1.md")" \
  > "$packet/round-1.jsonl" 2> "$packet/round-1.err"
```

First run `agy models` and stop unless it exits 0 and lists the pinned model
slug.

## Reading the result

Parse the NDJSON stream in `round-<n>.jsonl`:

| Event / field                 | Use                                                                    |
| ----------------------------- | ---------------------------------------------------------------------- |
| `init.model`                  | Must equal the pinned `gemini-4-neon-<effort>` slug                    |
| `step_update` (`tool`)        | Non-allowlisted tools fail closed on any state other than `ERROR`, or if unnamed |
| `step_update.subagent_info`   | Any subagent invocation fails the round                                |
| `result.status`               | Must be `SUCCESS`; anything else fails the round                       |
| `result.conversation_id`      | Pass to `--resume` for the next round                                  |
| `result.structured_output`    | The findings, shaped by `--json-schema`                                |
| `result.denied_actions`       | Permission denials recorded by `agy`                                   |

Treat the round as failed if the exit status is non-zero, `result.status` is
not `SUCCESS`, `init.model` does not match, any stdout line is unparseable or
carries an unknown event/`step_type`, any non-allowlisted tool appears in a
state other than `ERROR`, a subagent ran, or `structured_output` is missing or
fails shape validation.

## Round 2 and later

Resume the same conversation so Antigravity keeps its earlier reading. Repeat
every flag (none are inherited), add `--resume "<conversation_id>"`, and pass
`-p="$(cat "$packet/prompt-<n>.md")"`.

## Evidence

Checked on 2026-12-09 with `agy` v1.5.27:
- `permissions.allow` with resolved paths allowed `read_file` in `--add-dir`
  outside the repo;
- `permissions.deny` blocked both `run_command` and `write_file` (verified no
  file created on disk);
- captured real `stream-json` transcripts confirming `init`, `step_update`
  (`user_input`, `system_message`, `agent_response`, `tool` with `ACTIVE`/
  `DONE`/`ERROR`, `finish`), and `result` with `structured_output` and
  `denied_actions`;
- `--json-schema` returned parsed JSON in `result.structured_output`;
- `--resume <conversation_id>` recalled prior turn context and returned a new
  schema-validated `structured_output`.

## Timeouts

A full review can take several minutes. Allow up to 30 minutes and wait on the
same process; check for a leftover `agy` process before retrying.
