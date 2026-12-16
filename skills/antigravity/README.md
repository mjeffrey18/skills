# antigravity

Version 1

Delegate analysis, implementation, or review to Antigravity (Gemini 4 Neon) from another agent harness. Covers T3 Code child tasks, `agy` CLI headless runs, permission and sandbox controls, structured output, and resumed conversations.

## When to use

- You work in Claude Code, Codex, pi, or another harness and want a Gemini 4 Neon worker or reviewer.
- You need the right `agy` headless flags and read-only permission rules, and want the result checked rather than trusted.

## Setup

- Install the Antigravity CLI (`agy`) and sign in interactively once (`agy`).
- Optional: [T3 Code](https://github.com/pingdotgg/t3code) with the `antigravity` provider enabled. When its orchestration tools are present, the skill runs Antigravity as a T3 child task; without T3 Code it falls back to the `agy` CLI.

## Related skills

- [review-loop-engine](../review-loop-engine/README.md) and [review-loop-antigravity](../review-loop-antigravity/README.md) use this skill when Antigravity is the reviewer.
- [review-council](../review-council/README.md) runs Antigravity as a council member.

## Install

See [Install](../../README.md#install) in the repository README. Install the related skills listed above as well.

## Credits

Original work, written from the official Antigravity CLI documentation, `agy --help`, and live CLI probes on `agy` v1.5.27.
