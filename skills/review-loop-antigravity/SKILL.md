---
name: review-loop-antigravity
description: User-invoked entry point - have Antigravity (Gemini 4 Neon) review the current change in a human-in-the-loop fix-and-re-review loop of up to 3 rounds. Invoke as `review-loop-antigravity [neon] [target]`, e.g. `review-loop-antigravity uncommitted`.
disable-model-invocation: true
---

# Antigravity review loop

Start a `review-loop-engine` with **Antigravity as the reviewer**.

## Arguments

Read the text after the command name:

- **Model** - `neon` (default and only allowed model; maps to `gemini-4-neon-high`
  unless `--effort` is requested):

  | Word   | `--model` |
  | ------ | --------- |
  | `neon` | `neon`    |

  Any other model name (`carbon`, `hydrogen`, `argon`, ...) is refused: say
  that Antigravity reviews run on Neon only, and stop.
- **Target** - the rest of the text, such as `uncommitted`, `last 2 commits`,
  `this branch`, or a GSD item. If there is none, scope from the current
  session's work.
- **Rounds** - `rounds=1` or `rounds=2` lowers the limit; the maximum is 3.

## Run

1. Load the `review-loop-engine` skill and the `antigravity` skill. If either
   is missing, say which and stop.
2. This command is not installed in Antigravity. If you are Antigravity anyway,
   say that an Antigravity-on-Antigravity review adds little and suggest Claude
   Code, Codex or pi.
3. Follow `review-loop-engine` with reviewer `antigravity`, the model and
   target above. It scopes the change, asks you to confirm the scope, runs the
   rounds and reports.
