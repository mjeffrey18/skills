# review-loop-antigravity

Version 1

User-invoked entry point for a cross-agent review loop with Antigravity (Gemini 4 Neon) as the read-only reviewer. Invoke as `review-loop-antigravity [neon] [target] [rounds=N]`.

## When to use

- You work in Claude Code, Codex, pi, omp, or OpenCode and want an independent Gemini 4 Neon review with up to 3 fix-and-re-review rounds.

## Setup

- Install the Antigravity CLI (`agy`) and sign in interactively once (`agy`).
- Install [review-loop-engine](../review-loop-engine/README.md), [review-critic](../review-critic/README.md), and [antigravity](../antigravity/README.md).

## Related skills

- [review-council](../review-council/README.md) for a parallel multi-model panel.
- [review-loop-claude](../review-loop-claude/README.md), [review-loop-codex](../review-loop-codex/README.md), and [review-loop-pi](../review-loop-pi/README.md) for other reviewer CLIs.

## Install

See [Install](../../README.md#install) in the repository README. Install the related skills listed above as well.

## Credits

Original work.
