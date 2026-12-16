---
name: antigravity
description: Delegate analysis, implementation, or review to Antigravity (Gemini 4 Neon) from another agent harness. Use when a task calls for an Antigravity worker, `agy` CLI commands, model and thinking selection, permission and sandbox controls, structured output, or session continuation. Does not cover configuring Antigravity, its hooks, MCP servers, or its interactive TUI.
user-invocable: false
---

# Antigravity

Use Antigravity as a bounded worker on Gemini 4 Neon. There are two ways to run
it. Pick one before you build the task.

## Choose the runtime

Use the **T3 Code path** - [t3code.md](references/t3code.md) - when both hold:

- the T3 Code `delegate_task` and `orchestrator_capabilities` tools are in
  your tool list (they may be deferred - search for `delegate_task` once);
- `orchestrator_capabilities` lists the `antigravity` provider with
  `canRunChildTask: true` (and `canRunCrossProviderChildTask: true` when it
  is not your own provider).

Otherwise use the **CLI path** - [cli.md](references/cli.md).

Use the CLI path even inside T3 Code when:

- Antigravity is the reviewer in a `review-loop-engine` round.
  `review-round.py` enforces the reviewer's read-only permission rules and
  validates its verdict; a T3 child has neither (see
  [review rounds](references/review-rounds.md));
- the work must be read-only with enforced deny rules;
- the task needs a CLI-only feature: `--json-schema` structured output,
  `stream-json` tool auditing, or resuming a CLI conversation (`--resume`);
- the user asks for the CLI.

One exception: `review-council` runs Antigravity as a T3 Code child for its
single review round. That skill names what it gives up and how it checks the
result.

## Rules for both paths

- Run on Neon only (`gemini-4-neon` in T3 Code; `gemini-4-neon-<effort>` in
  `agy`, defaulting to `gemini-4-neon-high`). Never inherit the configured
  default or fall back to Carbon, Hydrogen, or another provider. If Neon is
  unavailable, stop and report it.
- Stay within the user's signed-in Antigravity account: run only when the user
  asks in the current session, never on a schedule or for other people, and
  never read, copy, or pass on credentials.
- The child does not see your conversation. Pass the working directory,
  outcome, permitted changes, acceptance checks, and relevant paths in the
  task.
- Pass on the caller's scope and restrictions. Delegation does not extend
  authority to deploy, publish, delete, or use connected services.
- Every task says: do not commit, push, or deploy unless authorised, and do not
  invoke Claude Code, Codex, pi, Antigravity, or any other agent, or start
  subagents.
- If a run is blocked, report the blocker. Do not widen permissions, change the
  model, or repeat a potentially mutating task.
- A confident final message does not prove success. Inspect the result,
  changed files, and checks before you report completion.
