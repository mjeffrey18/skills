# Antigravity T3 Code path

Use this path when the caller runs inside T3 Code and the conditions in
[SKILL.md](../SKILL.md) hold. T3 Code starts Antigravity as a native child
thread through its `antigravity` provider. The user sees the child in T3 Code,
can open its thread, and can stop it there.

## Run the task

T3 Code supplies the `delegate_task` schema and its own rules: call
`orchestrator_capabilities` once per thread, do not poll a running child, and
stop one you no longer need with `task_cancel`. Follow them. This file adds
only what is specific to Antigravity.

| Field                       | Value                                                                      |
| --------------------------- | -------------------------------------------------------------------------- |
| `target.providerInstanceId` | `antigravity`                                                              |
| `target.model`              | `gemini-4-neon` (use the exact ID `orchestrator_capabilities` lists)       |
| `target.options`            | `{"thought_level": "high"}` unless the user sets `medium` or `xhigh`       |
| `isolation`                 | `worktree` for risky or parallel changes; `shared` (the default) otherwise |
| `mode`                      | `wait` only when this turn needs the result; `async` otherwise             |
| `task`                      | The complete brief - see [SKILL.md](../SKILL.md) for what it must contain  |

With `wait`, a question or approval request from the child ends the wait;
answer it or report it.

Read the result from `summary`, and check that the returned `model` matches
`gemini-4-neon` when T3 Code reports one. Then inspect the changed files and
run the checks. For `isolation: worktree`, the changes are in the child's
worktree, not your checkout - inspect them there and say where they are.

Always set `thought_level` explicitly. Options inherited from a non-Antigravity
parent do not apply.

Leave `interactionMode` unset for reviews that must return JSON (`plan` mode
can end a turn with a plan or question). Leave `runtimeMode` unset unless the
user asks for a supervised child.

## What this path does not enforce

The CLI path builds its read-only guarantees from `--settings` deny rules and
`stream-json` tool checks. T3 Code launches Antigravity with the user's normal
configuration, so none of these apply:

- **Read-only by instruction only.** The child runs with the parent's runtime
  mode and shares the checkout unless `isolation: "worktree"` is set.
- **Not a leaf.** The child keeps Antigravity's subagent, workflow, browser,
  and MCP tools. T3 Code tells child threads not to start subagents, and the
  task repeats it, but nothing blocks it.
- **No enforced schema.** Replies are validated after the fact rather than
  constrained by `--json-schema`.

When a task needs any of these guarantees, use the CLI path. Know its own
limits first: it blocks writes, commands, network and MCP before they run and
enforces the schema, but it only detects subagents, web search and other
uncovered tools after the run (see [review rounds](review-rounds.md#known-limits)).
If a task needs a reviewer that cannot start a subagent at all, neither path
guarantees it - stop and say so.

## Evidence

Checked on 2026-12-09 inside T3 Code: `orchestrator_capabilities` listed
`antigravity` with `canRunChildTask: true`, `canRunCrossProviderChildTask: true`,
model `gemini-4-neon`, and `options.thought_level` accepting `medium`, `high`
(catalogue default), and `xhigh`.
