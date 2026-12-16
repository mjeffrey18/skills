# Antigravity CLI (`agy`) path

Use this path outside T3 Code, or when the task needs enforced read-only
permissions, `--json-schema`, `stream-json` tool auditing, or `--resume`.

## Authentication and models

`agy` uses cached credentials from an interactive `agy` sign-in. Verify sign-in
and model availability before running:

```sh
agy models
```

It exits 0 and lists the available model slugs, including:

- `gemini-4-neon-high` (default for reviews and deep analysis)
- `gemini-4-neon-medium` (faster general-purpose runs)
- `gemini-4-neon-xhigh` (maximum thinking)
- `gemini-4-neon-low`

If `agy models` exits non-zero or does not list the requested Neon slug, stop
and ask the user to sign in with `agy`.

## Headless execution

Pass the prompt attached to `-p=` (`-p="$prompt"`). A bare `-p` consumes the
following token as the prompt, so putting `--model` after `-p` fails.

```sh
agy --model gemini-4-neon-high \
  --disable-slash-commands \
  --sandbox \
  --output-format json \
  -p="Summarise the authentication flow in src/auth/."
```

Key flags (verified on `agy` v1.5.27):

| Flag                       | Purpose                                                                                 |
| -------------------------- | --------------------------------------------------------------------------------------- |
| `-p=<prompt>`              | Run one prompt non-interactively and exit                                               |
| `--model <slug>`           | Pin exact model and thinking tier (e.g. `gemini-4-neon-high`)                           |
| `--add-dir <path>`         | Add an extra readable directory to the workspace (repeatable)                           |
| `--disable-slash-commands` | Treat prompts starting with `/` as plain text (disables slash commands and skills)      |
| `--sandbox`                | Enable OS terminal sandbox restrictions                                                 |
| `--settings <json\|path>`  | Per-session settings overlay (never saved to disk)                                      |
| `--json-schema <str\|path>`| Enforce JSON Schema on the final reply (`structured_output`)                            |
| `--output-format <fmt>`    | `text`, `json` (single envelope), or `stream-json` (NDJSON `init`, `step_update`, `result`) |
| `--resume <id>`            | Continue a previous conversation by `conversation_id` (alias `--conversation`)          |
| `--print-timeout <dur>`    | Optional wall-clock limit (default `0s`, no limit)                                      |

## Notes on permissions and modes

- `--mode plan` has **no effect** when `--disable-slash-commands` is set (`agy`
  prints a warning). Enforce read-only access through `--settings` instead (see
  [review-rounds.md](review-rounds.md)).
- `"toolPermission": "strict"` prompts before every tool call, including
  `read_file`, even when `permissions.allow` matches; in headless mode that
  auto-denies all file reads. Use `"toolPermission": "request-review"` with
  explicit `permissions.allow` for `read_file(...)` and `permissions.deny` for
  writes, commands, network, and MCP.
- Any action denied in headless mode prints a notice to `stderr` and appears in
  `result.denied_actions`.
