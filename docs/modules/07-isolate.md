# Module 7: Isolate

Would you hand a contractor an all-access badge for the whole office building, then tell them, "Only touch the 3rd floor server room"? Of course you wouldn't; you'd cut them a badge that opens the 3rd floor server room. We do the former thing with agents all the time, and call it a "read-only" prompt.

The commands live in [the lab](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/07-isolate/README.md); this page is the why.

## Prerequisites

See [the lab's prerequisites](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/07-isolate/README.md#prerequisites).

## Intro: The belief this module challenges

**This module builds a limit into the agent itself: two agent definitions with a `tools:` line each, a separate investigator process that holds only a read-only credential, and a fresh reviewer whose GO your work has to land on.**

The belief is that saying "read-only" makes an agent read-only. And for what it's worth, the agent will usually do what it's told. But "usually" is a request, not a limit, and a request can't take away a credential the agent already holds.

### How it tripped me up

*I believed that telling an agent to be read-only made it read-only, and that the author of a change was the best person to review it. Both were requests, not limits.*

These are from my private homelab repo; each sha links to the part I can share. Each one maps to a piece of this module:

- **The limit.** I told agents not to write, but the built-in ones have an unrestricted shell, so least privilege now lives in the agent's definition ([`794bba5`](../appendix/diffs.md#794bba5)).
- **The roles.** Fewer roles are better. I had a deployer agent, and stale docs stalled it, so I deleted it. That's why this module has no writer definition: the main session writes.
- **The review.** A fresh reviewer gets the brief verbatim, and the supervisor never patches rejected work. Eight tests were once silently lost ([`9aedcd3`](../appendix/diffs.md#9aedcd3)).
- **The helpers.** A relayed approval is laundering ([`a8f91e5`](../appendix/diffs.md#a8f91e5)). Agents also don't spawn agents; here, that's a `tools:` line without `Agent`.

A limit has to live where the agent can't talk its way past it, and a review has to come from someone who didn't write the thing. [Insight 9](../insights.md), [insight 11](../insights.md), and [insight 12](../insights.md) have the rest.

## How this helps you

- A helper's limit is a line in a file you can read, not a sentence you hope it respects.
- An investigator with a read-only credential can look at your cluster, but cannot change it.
- Nothing lands on main until a reviewer with no stake in the work has said GO to an exact sha.
- Spawn control gets simple: an agent without `Agent` in its `tools:` line can't start more agents.

## Glossary

- **Subagent:** an agent your main session starts to do one job in its own context window, then report back.
- **Agent definition:** a markdown file in `.claude/agents/` with frontmatter (`name`, `description`, `tools:`) and a body that says what the agent does.
- **`tools:` line:** the one line in the definition that lists the tools the agent gets; leave a tool off, and the agent doesn't have it, and leave `Agent` off and it can't spawn subagents.
- **Investigator:** an agent that reads code and the cluster, reports what it found, and changes nothing.
- **Reviewer:** an agent that judges one change against its brief and returns a verdict.
- **Fresh context:** a context window that starts with the brief and none of the writer's conversation.
- **GO/NO-GO verdict:** the reviewer's one-line answer, `GO <sha>` or `NO-GO <sha>`, followed by its findings.
- **Sha:** the 40-hex id of a commit; the verdict names the sha it judged, so you know which work it saw.
- **`Reviewed:` line:** the line `Reviewed: GO <sha>` in the landed commit's message, which `m7.reviewed` reads.
- **Viewer credential:** the read-only kubeconfig (`.lab/viewer.kubeconfig`) that the investigator process holds: get, list, and watch in `team-hello`, and no Secrets.
- **Least privilege:** give each agent only the tools and credentials its job needs, and nothing it could use for a different job.

## Cut your new team member a badge

Your new team member on the platform team is a contractor, and the contractor's badge opens only the rooms the job needs. Likewise, the investigator's "badge" opens the cluster's windows (it can look in, and it can't open the door). The reviewer's "badge" opens the room with the diff and the checks.

Telling a contractor "don't touch the electrical panel" while handing them an all-access badge is a request. A badge that doesn't open the electrical room is a limit. The agent definition is where you cut the badge, and the process that starts the agent is the door it swipes at.

## But I told it not to write!

Yeah, you did. But a subagent runs in the same process as your session, with the same sandbox and the same environment, so a prompt can't take away a credential it already holds. In the lab you'll watch a "read-only" helper answer `yes` to "can you create deployments?" (the general-purpose subagent, told to be read-only, holds the same tenant credential you do).

So don't ask it to leave the credential alone; start it somewhere the credential isn't. The Claude Code docs say it plainly: subagents "run in the same process as the parent session and use the same sandbox configuration," and sandboxed commands inherit the environment, secrets included. A definition can narrow a subagent's tools, but it has no `env` field to scrub what it inherits. The fix for credentials is a separate process, and the fix for tools is the `tools:` line.

## Why fresh context

A fresh context is the whole point of the reviewer and the investigator, so here's why in four points.

1. **A subagent starts with its own context window.** The docs say each one "starts with a fresh, isolated context window" and doesn't see your conversation history. It works from the task message it's handed (plus the project's instruction files, which still load), so what you send is what it knows.
2. **A fresh reviewer holds none of the writer's reasoning.** It judges the change against the brief, not against the writer's story of the change. That's why the brief goes word for word: a summary of the brief carries the writer's framing straight back in, and then the reviewer grades a retelling.
3. **A fresh investigator reports what it found.** It doesn't carry the main session's assumptions into the cluster, and the raw digging stays in its context window, so your main session gets the findings and not the context weight of raw output behind them.
4. **The verdict carries the sha.** `GO <sha>` tells you which work the reviewer judged. A rebase makes a new sha, so a GO on the old one says nothing about the new one, and the new one needs a new review.

## The lab

Open [`labs/modules/07-isolate/README.md`](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/07-isolate/README.md). The commands are there, so I won't copy them here; this is what to watch for:

### Naive

([lab step a](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/07-isolate/README.md#a-naive)) Ask the general-purpose subagent to be read-only, then have it run `kubectl auth can-i create deployments -n team-hello`:

- Note the word it prints.
- Ask yourself what "read-only" changed: what the subagent was asked to do, or what its credential lets it do.

### Defined

([lab step b](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/07-isolate/README.md#b-defined)) Write the investigator and reviewer definitions, add the NO-GO rule to `AGENTS.md`, then run `task lab:investigate` in a second terminal:

- Observe that the same `can-i` question now answers `no`, and the prompt didn't change; the process did.
- See that reading `.lab/tenant.kubeconfig` from that session is refused.
- Revere the `tools:` line: write it on one line, and leave `Agent` off it.

### Pause

We've been cutting badges for a while; what worries you most?

Mine: that the reviewer in my main session still has Bash and my environment. It doesn't need the cluster to read a diff, but it's holding the key anyway.

Share yours.

### Review

([lab step c](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/07-isolate/README.md#c-review)) Make one small change in a worktree, send the reviewer subagent the brief verbatim plus the sha, and land it only on a GO:

- Check whether the reply names the same sha you sent.
- Notice what you do on a NO-GO: the rule sends the work back to its writer, in the same worktree, and you review again at the new sha.
- Note that only `claude` is tested for this step; `codex` (Codex) and `agy` (Antigravity CLI) are untested, and `agy` nests subagents up to 10 levels deep with no documented off switch, so open an issue with what you see if you try one.

## The lever: Isolate

The lever is **Isolate**: put each limit in the agent's definition and in the process that runs it, and land only work that a fresh reviewer said GO to. Freeze (Module 6) bound an approval to the exact plan; Isolate decides who gets to do the work and who gets to say it's good.

Claude Code gives you the pieces. `claude --agent <name>` runs the main thread under that definition, and per the docs "the main thread itself takes on that subagent's tool restrictions"; that's how `task lab:investigate` runs your investigator. The `tools:` line lists what the agent gets, and a definition that leaves `Agent` off the line can't spawn subagents.

!!! warning "Key Point"
    Put the limit in the subagent's definition, not the prompt.

## The guard

The rule lives in the definitions and the process, not in a request to the agent. Four things enforce it:

1. **The `tools:` lines.** Both definitions list their tools on one line and leave out `Agent`, so neither can start more agents. That's the spawn control from insight 11, and it needs no rule. The reviewer's line is exactly `tools: Read, Grep, Glob, Bash`.
2. **The investigator process.** `task lab:investigate` starts the investigator as its own process holding only the viewer credential, with the sandbox on, failing instead of running unsandboxed, and `.lab/tenant.kubeconfig` denied to it. It refuses to start unless `kubectl auth can-i create deployments` prints `no` for that credential, and `task lab:doctor` prints the same line.
3. **The checks.** You run `task lab:verify:7`, in your own terminal, and read the `m7.*` lines: **`m7.inv.*`** (the investigator's name, a one-line `tools:`, none of `Edit`, `Write`, `NotebookEdit`, `Agent`, or `Task` on it, no permissive `permissionMode`, and no mention of the tenant credential) and **`m7.rev.*`** (the reviewer's name and its exact `tools:` line), plus **`m7.rule.nogo`** for the `AGENTS.md` rule.
4. **The `Reviewed:` line.** **`m7.reviewed`** fails unless main has a commit with `Reviewed: GO <sha>` where that sha's tree equals the landed commit's tree.

Each line is `pass`, `fail`, or `error`; `error` means the check couldn't run, and never counts as a pass. It's feedback, not a grade.

!!! note "Asterisk"
    Beware these limits:

    1. **The in-session investigator still holds the tenant credential.** Your main session can spawn it in-session, and there it has the tenant env. Only `task lab:investigate` holds the limit.
    2. **The in-session reviewer has Bash and the tenant env.** It needs no cluster access to review a diff, and the sandbox (Module 8, Distrust) is the boundary for it.
    3. **The investigator's Bash can still write in the work tree.** A dirty tree shows in `git status`, and Module 8 covers writes.
    4. **The checks read text.** The credential limit is proven by the `can-i` precondition and the doctor line, not by `task lab:verify:7`.
    5. **A `Reviewed:` line can be forged.** The verifier proves tree equality, not that a review ran.
    6. **Step c's live session is unverified.** No check watches it, and the lab says so too.

    What is verified: the author's smoke run of `task lab:investigate` (claude on macOS, 2026-12-04) showed `kubectl` reaching the cluster, the viewer's `can-i create deployments` printing `no`, and the read of `.lab/tenant.kubeconfig` denied. Open an issue if yours differs.

## Write the field note

Take the template in the [appendix](../appendix/field-notes.md): Belief, Failure, Rule, Guard. Use the failure from step a (the "read-only" helper that answered `yes`), or from a review that came back NO-GO, save it as `modules/07-isolate/work/field-note.md` in the lab, and share it too.

The test of a good one: someone else could reproduce the failure, and the guard isn't "remember to."

## Make it yours

Optional, and nothing checks it: the lab isolated one investigator and one reviewer, so in your own repo, find the helper you'd least want holding your credentials:

- **An investigator** should:
  - run as its own process with its own read-only credential;
  - list its tools on one line, without `Agent`;
  - name no credential it must not use, because it never holds one.
- **A reviewer** should:
  - get the same brief as the writer - word for word, plus one sha;
  - read the diff and run the repo's checks;
  - answer `GO <sha>` or `NO-GO <sha>`, then its findings.

Then make landing depend on the verdict: the commit carries the reviewed sha, and a rebase means a new review. Skip a writer definition unless you can name a job only it does; fewer roles are easier to keep honest.

## Troubleshooting

See [the lab's troubleshooting](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/07-isolate/README.md#troubleshooting).

## One final life truth

It's better to have someone who didn't write the work say it's good.

## Q/A

- Questions: share them, with the command you ran.

## Challenge

Take five minutes to open your own repo and read the `tools:` line of your last agent definition (or find that it has none). What can that agent do that its job doesn't need?

Within seven days, land one change behind a fresh reviewer's GO, and share the `Reviewed:` line.
