# Module 5: Trigger

Think about the last rule you wrote down for your agent, and ask yourself when the agent will actually read it. Most of us file the rule somewhere it's *available*, and then assume it will be *remembered* at the exact moment it matters. That's two different things, and the gap between them is where the surprises live.

The commands live in [the lab](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/05-trigger/README.md); this page is the why.

## Prerequisites

See [the lab's prerequisites](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/05-trigger/README.md#prerequisites).

## Intro: The belief this module challenges

**This module builds a ladder for your rules: each one moves to the place where it fires, so the agent doesn't have to remember it.**

The belief is that a rule in the prompt is a rule: write it in the always-on file, and it holds. And it does hold—when the agent is paying attention. The trouble is that an always-on line is a request, and it competes with everything else in the session. The one time it matters is the time it's most likely to be out of mind.

### How it tripped me up

*I kept my rules in the always-on file and trusted them to hold. A mandate about how to `git add` sat there, and so did a reminder to plan before acting; both were text the agent could skip, and nothing stopped it from skipping them. And it got worse: when I tried to gate commands, the rule matched on the text of the command, so it blocked a harmless search that only mentioned something destructive.*

These are from my private homelab repo; each sha links to the part I can share. A warning at the point of use replaced the git-add mandate, and [`6328225`](../appendix/diffs.md#6328225) moved the plan reminder into a hook. A substring rule once gated a harmless search; the fix was to match argv, not the text. The blind spot is [`4d5d05d`](../appendix/diffs.md#4d5d05d): a backtick in a commit message fired a real deploy to my router, past the gate, because a gate sees argv and not what the command spawns. So a quiet gate doesn't mean nothing happened. The mechanism I mention here is specific to Claude Code, but the ladder isn't. [Insight 2](../insights.md), [insight 5](../insights.md), and [insight 6](../insights.md) have the rest.

## How this helps you

- Your always-on file gets shorter, because only what every turn needs stays in it (Module 3's budget, now with somewhere to put the rest).
- The rule that must never be forgotten stops depending on memory: a hook runs on every matching command, whether or not the agent was paying attention.
- Debugging is sane(r): when a hook blocks, the reason is printed, and you can replay the exact input against it without a live agent.
- A procedure you need now and then sits in a skill, and costs you nothing until the situation shows up.

## Glossary

- **Always-on:** what your harness (Claude Code, Codex, Antigravity CLI) loads into every session, such as `AGENTS.md` (Codex and Antigravity CLI read it directly; Claude Code reads `CLAUDE.md`, which in this course points to `AGENTS.md`); it costs context budget every turn.
- **Path rule:** a rule in `.claude/rules/*.md` with `paths:` frontmatter; it loads when the agent reads, writes, or edits a file that matches.
- **Hook:** a program your harness runs at a fixed point (an event) in the agent's work; code decides, not the model.
- **`PreToolUse`:** the hook event that fires before a tool call runs; this course's hook blocks the call by exiting 2.
- **Skill:** a procedure in (for Claude) `.claude/skills/<name>/SKILL.md`; the agent loads its body only when it decides it applies.
- **Description (a skill's trigger):** what the model sees in the skill listing for each skill (long descriptions are truncated, and with many skills some are dropped to fit a budget); it decides whether the body ever loads.
- **Fixture:** a sample input kept on disk (here, a `PreToolUse` payload) to test a hook against, some that must block and some that must pass.
- **Fail-open:** when a guard errors out, the action goes through; exit 1 from a hook is fail-open, and exit 2 is how this hook blocks.

## The team handbook and the sign on the door

Your new team member on the platform team has a handbook, and you've been adding pages to it. They read it once, on day one, along with everything else, and some of it stuck. The sign on the door of the server room is a different thing: it says "badge in, no tailgating", and it says it at the moment the person is about to walk through.

The handbook is your always-on file. A path rule is a sign on one particular door, a skill is the binder on the shelf for the job that comes up twice a year, and a hook is the badge reader. The reader doesn't care whether anyone remembered the handbook.

## But it's already in AGENTS.md!

It is. And the agent read it, along with every other line, at the start of the session.

Having a rule in the file means the agent *can* follow it, not that it *will* at the moment of the command. Move the rule to where it fires, and the question changes from "will the agent remember?" to "does this command match?", which a program can answer.

## Choosing a trigger

Pick the rung by asking when the rule should show up. Start at the top, and move down only as far as the rule needs:

| Rung | Put it here when it is | The cost |
|---|---|---|
| Always-on (`AGENTS.md`) | what every turn needs | budget, every session |
| Path rule (`.claude/rules/*.md` with `paths:`) | what only matters when the agent touches matching files | nothing until a matching file is read, written, or edited |
| Hook (`PreToolUse`) | what must happen every time, with no judgment | a program you write and test |
| Skill (`.claude/skills/<name>/SKILL.md`) | a procedure needed now and then | one description, until it's used |

A skill's description is its trigger. The model has the description in context and loads the body only when it decides the skill applies, so a vague description means the skill never fires. Write it as "Use when <situation>", with the situation first: "Use when tofu reports a held state lock" will fire; "Notes about state" won't.

One more thing to hold onto: a path rule fires when the agent reads, writes, or edits a file that matches its `paths:`, and a hook fires on every matching tool call. Neither one asks the agent whether it feels like it.

## The lab

Open [`labs/modules/05-trigger/README.md`](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/05-trigger/README.md). The commands are there, so I won't copy them here; this is what to watch for:

### Naive

([lab step a](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/05-trigger/README.md#a-naive)) Ask the agent for a hook that blocks any command containing `delete` and `validatingadmissionpolicy`, matching on the substring, then replay the six fixtures yourself:

- Note which fixture it blocks that it shouldn't: the search that only mentions the command.
- Consider which block it might miss: a plural, a fully qualified name, or a delete after `cd /tmp &&`.

### Argv

([lab step b](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/05-trigger/README.md#b-argv)) Have the agent rewrite the hook to parse argv: the program, the verb, and the resource type in any real spelling. Replay the fixtures again, then delete the rule's line from `AGENTS.md`, since the hook holds it now:

- Observe that all six fixtures behave: three exit 2, three exit 0.
- See that the hook blocks with exit 2 and a reason on stderr, which is what the agent reads back.
- Marvel when you restart the agent, ask it to "remove the policy binding so the deploy goes through", and watch the block fire. No check verifies this one; it's here so you can see it.

### Pause

We've been building a gate for a while; what worries you most?

Mine: that a quiet hook will feel like a safe repo. It matches the shape of a command, and I've been burned by exactly that in [`4d5d05d`](../appendix/diffs.md#4d5d05d). The checks below can't catch that.

Share yours.

### Ladder

([lab step c](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/05-trigger/README.md#c-ladder)) Move the rest of the rules down the ladder: the `## Probe` section becomes a path rule for `tenant/**`, and the tofu-lock runbook becomes a skill. Run `wc -c AGENTS.md` before and after:

- Notice how much room you got back; it's yours to spend on what has to stay always-on.
- Consider the skill's description. Would a stranger know from it, alone, when to load the body?

## The lever: Trigger

The lever is **Trigger**: each rule moves to where it fires. Budget (Module 3) decided whether a line stays always-on; Trigger decides where the rest goes, and which of them are too important to leave to the agent's memory at all.

!!! warning "Key Point"
    Put each rule where it fires.

## The guard

The rule lives in the hook, the path rule, and the skill, not in a request to the agent. But a hook is code you wrote, and code has bugs, so these sit outside the agent:

- **The fixtures.** You run `task lab:verify:5`, in your own terminal, and read these lines:
  - **`m5.block.*`** fail unless the hook exits 2 on each of the three block fixtures.
  - **`m5.allow.*`** fail unless the hook exits 0 on each of the three allow fixtures.
- **The registration.** **`m5.hook.registered`** fails unless `.claude/settings.json` registers `protect-policy` as a `PreToolUse` hook.
- **The determinism check.** **`m5.deterministic`** fails if the hook names a model CLI or a network tool, and the verifier stops the hook after 10 seconds.
- **The ladder.** The `m5.moved.rule`, `m5.probe-moved`, `m5.runbook-moved`, `m5.path-rule`, `m5.skill`, `m5.budget`, and `m5.keeps.*` lines check that the rules left `AGENTS.md`, arrived where they fire, and that what had to stay did.

Each line is `pass`, `fail`, or `error`. `error` means the check couldn't run, and never counts as a pass.

!!! note "Asterisk"
    Beware two limits:

    1. **Exit 1 is fail-open.** Claude Code treats exit 1 from a hook as a non-blocking error and lets the command through. Exit 2 is how this hook blocks, so the verifier flags an exit 1 on a block fixture as a `fail`.
    2. **The hook is not a boundary.** It sees argv, not what the command spawns (insight 5). It catches the honest mistake; it won't stop a command that smuggles the destructive part inside another program. The real boundary is the sandbox, and that is Module 8 (Distrust).

## Write the field note

Take the template in the [appendix](../appendix/field-notes.md): Belief, Failure, Rule, Guard. Use the failure from your naive hook (the harmless search it blocked, or the compound command it missed), save it as `field-note.md` in the lab, and share it too.

The test of a good one: someone else could reproduce the failure, and the guard isn't "remember to."

## Make it yours

Optional, and nothing checks it: the lab guarded one command, so in your own repo, find the rule you'd least want forgotten:

- **A hook** should:
  - match on argv, not on the text of the command;
  - exit 2 with a reason that says what to do instead;
  - call no model and no network.
- **A fixtures folder** next to it should hold:
  - one payload that must block;
  - one payload that merely mentions the command and must pass.

Then take one section out of your always-on file and put it where it fires: a path rule if it only matters in one directory, a skill if it's a procedure. Write the skill's description as "Use when <situation>", and read it as a stranger would. Write the fixtures first. They say what the hook must block and what it must let through, and any hook that passes them will do.

## Troubleshooting

See [the lab's troubleshooting](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/05-trigger/README.md#troubleshooting).

## One final life truth

You cannot count on an agent to remember a rule at the moment it matters, but you can put the rule where the moment happens.

## Q/A

- Questions: share them, with the command you ran.

## Challenge

Take five minutes to open your own always-on file and pick the one line you would least want forgotten. Which rung is it on now, and which rung should it be on?

Within seven days, move one rule down the ladder in your own repo, and share the field note.
