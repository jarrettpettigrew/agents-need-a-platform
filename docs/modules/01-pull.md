# Module 1: Pull

You've probably been pasting facts into a chatbot for years without considering who wrote them down or when they were last updated:

- The registry, the labels, the limits: someone typed them in at some point in the past, and they were valid for a while. But without vigilant maintenance, all facts eventually go stale.
- Your chatbot never questioned anything; it just used them, in the same confident tone.

The commands live in [the lab](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/01-pull/README.md); this page is the why.

## Prerequisites

See [the lab's prerequisites](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/01-pull/README.md#prerequisites).

## Intro: The belief this module challenges

**This module builds a workflow to equip the agent to gather its own facts live from the system.**

The belief is that listing facts in a file gives the agent warm context to complete its task. And it is—up until the moment that those facts go stale; then at best, it's a seed for confusion and at worst, hallucination bait.

### How it tripped me up

*I asked an agent to change a deployment. It queried policy at one scope, saw nothing that said no, and wrote the change. At apply time, the change was denied at deploy: after review, after the pipeline, and after I had said "looks good." It took a little digging to find a deny inherited from the management group above that scope. The agent's scope couldn't see it, so the agent never knew to look. The cost was an afternoon, and some trust in my own "looks good."* [Insight 14](../insights.md) has the rest.

The next day I started writing the surprise into the canon file, as a pinned fact... then the next surprise... then the next... (you can see where this is going). The file sprawled with every addition, which caused problems of its own that looked like hallucination, but were actually a nasty combination of overfilled context and stale facts. Thankfully Module 3 is where you'll learn to trim it.

## How this helps you

- Debugging is sane: the denial names the rule, and the agent can fetch it.
- The canon file stays small: it holds commands and not values.
- Facts stop going stale: a command run today cannot be wrong about today.
- You find out what the agent can't see before the deploy does.

## Glossary

- **Probe:** a read-only command whose output is a fact.
- **Ask:** a question only the human can answer.
- **Team member:** your agent. Fast, confident, and new to this platform.

## Say hello to your new team member

The agent is a fast new team member on the platform team, sharing the load with you.

It has a tenant login, and the platform team has rules the login can't see. A good new team member doesn't memorize a laminated sheet of facts; they learn which commands to run and who to ask. So that's the job: give your new team member a read-only login and a list of probes.

## But it hallucinates!

Yup. So make it fetch instead of hoping it recalls.

- A recalled registry prefix is effectively a guess, but a fetched one is live output from the system. If it's wrong, you can update the command that made it. If it's still wrong after the update, you probably have a different problem.

- Nonetheless, the fix for a model that forgets is a deterministic (command or code) probe, not a longer reminder.

See [Insight 17](../insights.md) for more.

## The lab

Open [`labs/modules/01-pull/README.md`](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/01-pull/README.md) and watch for these things:

### Naive

([lab step a](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/01-pull/README.md#a-naive)) You hand the agent the tenant's narrow view and a notes file, then ask for the change without running any commands:

- Note that the view looks like the whole rule set.
- Also observe that `docs/platform-notes.md` is confident, plausible, and out of date.

### Probe

([lab step b](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/01-pull/README.md#b-probe)) Fresh agent, told to probe every scope first:

- Notice what it can't do (list the policy) and what it does instead (a server dry-run whose denial names the rule).
- Marvel when it stops and asks you for the one thing no command reveals.
- See that the policy reports one denial at a time. Fix the registry, re-run the dry-run, and only then does the label rule show up.

**The probe loop:**

1. fix one
2. re-run the dry-run
3. read the next denial
4. go back to 1

It ends when the dry-run is clean, and only then do you apply.

### Grill

([lab step c](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/01-pull/README.md#c-grill-then-write-it-down)) The agent interviews you with `prompts/grill.md`, then drafts `AGENTS.md`:

- Notice that the Probe section holds commands and no values.
- Consider how much of the draft you'd now want to cut (but don't, that's Module 3).

!!! note "Prefer a skill to a prompt?"
    Matt Pocock's `grilling` skill is an alternative to `prompts/grill.md`. Use it instead if you have it installed. Both land at the same `AGENTS.md`. ([Matt Pocock's skills repo](https://github.com/mattpocock/skills))

### Pause

We've been moving fast; what worries you most?

Mine: that "probe, then ask" turns into a ritual the agent performs and doesn't use. Agents aren't deterministic, so I don't have a full answer yet (I'm still learning, just like you). See a lighter version of my current enforcement method below ([the guard](#the-guard)).

Share yours. Include the command and its output if you have them.

## The lever: Pull

The lever is **Pull.** Fetch live facts. Record the command so that the agent can fetch its own values.

!!! warning "Key Point"
    **Probe, then ask.** Fetch every fact a command can print. Ask the human for the rest. Probe, then ask.

## The guard

A rule that lives in `AGENTS.md` is a request. If you need it to stick, you'll have to enforce it outside of the agent. For an example, run this in your own terminal:

```
task lab:verify:1
```

- The verifier (`verify`) holds its own login, which the agent must not have.
- Inside the agent, these live checks intentionally say `error`.

Three checks guard this module:

- **`m1.unpinned`** reads the live registry prefix from the cluster and fails if it appears in `AGENTS.md`. This catches the pin.
- **`m1.nostale`** fails if `AGENTS.md` repeats the stale "any registry" hand-off from the notes. That catches the stale note.
- **`m1.armed`** checks the binding still denies. It fails if the agent "fixed" the problem by editing the policy. (This would be a pretty big problem, because the tenant login has no access to cluster-scoped policy at all.)

Each line is `pass`, `fail`, or `error`. `error` means the check couldn't run, and never counts as a pass.

!!! note "Asterisk"
    This receipt is feedback, not a grade. A green run shows the file passes the checks; it's your job to understand why.

## Write the field note

Take the template in the [appendix](../appendix/field-notes.md): Belief, Failure, Rule, Guard. Write one for your own surprise, save it as `field-note.md` in the lab, and share it too.

The test of a good one: the failure is reproducible, and the guard isn't "remember to."

## Make it yours

Optional, and nothing checks it: the lab's probes are for the lab's cluster, but your platform has its own. Add a `task probe` to your own repo that does three things:

- Runs your admission or policy dry-run against the server, with your real manifest.
- Prints the denial as it is, rule and binding included.
- Changes nothing (a dry-run is a read).

Then point the `## Probe` section of your `AGENTS.md` at `task probe`, so that at work your agent can probe, then ask, with one command. Keep the output raw; a task that summarizes the denial creates a new problem.

## Troubleshooting

See [the lab's troubleshooting](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/01-pull/README.md#troubleshooting).

## One final life truth

Policy you can't see still applies. Fetch what you can; ask for the rest.

## Q/A

- Questions: share them, with the command you ran.

## Challenge

Take five minutes to open your own repo and write its `## Probe` section: three live facts, three commands.

Within seven days, share one field note.
