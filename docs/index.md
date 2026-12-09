# Agents Need a Platform

Have you ever pasted an error message into a chatbot, copied the answer back, and wondered why it worked on Tuesday but not on Friday?

This course will teach you how to share the load with your agent, rather than doing the hard part by hand:

1. Carrying context in.
2. Carrying output out.
3. Checking everything yourself.

Claude helped me build this course, but these are hard lessons I (Jarrett) learned while building with tools such as Claude Code, Codex, Gemini CLI (now Antigravity CLI), and others.

## Who this is for

Engineers who already live in Git, OpenTofu (Terraform for the heathen), the shell, and basic CI, but still use AI as a browser tab.

This workflow is harder to track than it seems:

- You get snippets, not changes. (2 from above)
- You re-verify every answer from scratch. (3 from above)
- Part of you thinks "it hallucinates, so it's useless."

That last one is half right, and the course shows why.

## The reframe

!!! note "One sentence"
    **An agent is a workload. Give it a platform.**

A CLI agent (Claude Code, Codex, Antigravity CLI) is a fast, confident, untrusted operator:

- Fast: it does in a minute what takes you an hour.
- Confident: it states stale facts in the same tone as true ones.
- Untrusted: you wouldn't hand a new team member prod admin on day one.

Only `claude` is tested here. `codex` and `agy` should work, but they are untested here; if one doesn't, open an issue.

Deep down, you already know how to run these kinds of workloads. Give them scoped access, budgets, receipts, and guards. This course helps you build that platform for your agent.

## What you will build

- A repo an agent can work in without needing a micromanager (you).
- Rules the agent reads (`AGENTS.md`) and hard rules it can't forget (hooks, checks, CI, the sandbox).
- Workflows that make it easier for the agent to fetch facts than recall them.

What you'll leave with:

- your own repo
- a canon file
- plan before mutate
- worktrees with atomic commits
- a subagent that investigates and one that reviews, with receipts
- at least one hook guard
- a sandbox

## How to use it

- **Self-paced.** Each module stands alone. Come back mid-project when something breaks.
- **Hands on.** Every module has a lab in the [labs repo](https://github.com/jarrettpettigrew/agents-need-a-platform-labs). The lab runs on a local Kubernetes cluster, so no cloud account is needed.
- **Share.** Stuck? Share the command and its output. Finished a module? Share a field note: Belief, Failure, Rule, Guard (template in the [appendix](appendix/field-notes.md)). Use your team's chat or the course's [Discussions](https://github.com/jarrettpettigrew/agents-need-a-platform/discussions).
- **Feedback, not grades.** `task lab:verify` prints a receipt of what passed. It is there to help you, not to score you.

Start with the [map](map.md), then [Module 0](modules/00-setup.md).

!!! warning "Asterisk"
    The course is in progress, so expect changes.
