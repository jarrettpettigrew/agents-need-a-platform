# Module 3: Budget

When writing notes for human readers, "just one more line" is an annoyance at worst. We learn to make a mental map of the file and jump to the section that has the info we need. If the file is unfamiliar, we [rip]grep our way to enlightenment. Unfortunately, our agents don't have that luxury; the agent reads every word of every always-on file on every turn. Let that sit with you for a moment - every frivolous line that doesn't matter ends up with equal footing to the mission-critical ones.

The commands live in [the lab](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/03-budget/README.md); this page is the why.

## Prerequisites

See [the lab's prerequisites](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/03-budget/README.md#prerequisites).

## Intro: The belief this module challenges

**This module builds a habit of treating the always-on file as a budget: every line has to earn its place, and the lines that matter are kept exactly as written.**

The belief is that more context is better: every time something goes wrong, add the lesson to the always-on file, and the agent will never make that mistake again. And it works—for a while. Each line is true and useful on the day you write it. The trouble is that the file is read on every turn, whether the line applies or not, so the cost compounds quietly while the benefit of each new line shrinks.

### How it tripped me up

*I added every lesson to my canon file (`CLAUDE.md`). It started at 3.6 KB and grew to 80 KB. Most of the bullets restated a doc that already existed, so every turn paid for text that added nothing. But it got worse: a paraphrase of one instruction dropped its exception clause, and my carefully crafted delegation dance stopped, flooding the main agent's context and torpedoing performance.*

The first cut ([`52d104d`](../appendix/diffs.md#52d104d)) took the file from 80 KB to 31.6 KB, and a month of smaller ones got it to 5.6 KB; most of what went was a restatement of something that already lived in a doc. These are from my private homelab repo; each sha links to the part I can share. The file had grown from 3.6 KB to 80 KB before that first cut, and the numbers are behind the link above. The paraphrase that dropped the clause is [`0ef52cf`](../appendix/diffs.md#0ef52cf); separately, the vendor harness removed a feature outright (**Key Point:** the instructions you wrote last month aren't guaranteed to mean the same thing this month). So the budget has two halves: be stingy with what you add, and be exact with what you keep. [Insight 1](../insights.md) and [insight 10](../insights.md) have the rest.

## How this helps you

- The agent's attention goes to the rules that matter, because they're not buried under the ones that don't.
- Long material stays reachable: a pointer line costs one line, and the agent reads the runbook only when it needs it.
- A trim stops being scary, because the lines that must survive are named and checked.
- You find out the file is over budget from a number, not a hunch.

## Glossary

- **Always-on:** text the agent reads on every turn, such as `AGENTS.md`.
- **Budget:** the byte count the always-on file must stay under. Here, 2,048 bytes.
- **Exit code:** the number a command returns when it finishes; 0 means it succeeded, and anything else means it failed.
- **No-op:** a line that changes nothing about what the agent does ("Make no mistakes.").
- **Pointer:** one line that names a doc and says when to read it, so the doc itself stays off the always-on path.
- **Verbatim rule:** a rule whose exact words matter, copied and never reworded.

## Give your new team member a laminated sheet, not the binder

The agent is a fast new team member on the platform team, and you're handing over their onboarding. A good onboarding sheet is one laminated page: the few rules they'd be upset to lose, and a note on where the binder lives. The binder, with every runbook and every incident write-up, stays on the shelf. Nobody reads it cover to cover each morning; they pull it down when something is actually broken.

Now picture the sheet after six months of "just add a line." It's the whole binder, in 6-point type, and the one rule with a critical exception clause in it is on page 40.

## But the model has a huge context window!

It does. Room isn't the problem, though; attention is.

A big window means the lines fit, not that each one gets read with the same care. Stale facts and duplicate rules sit next to the good ones with the same confident tone, and the agent has no way to tell which is which. And the file isn't free either: it's paid for on every turn, so a line that applies once a quarter is billed every time.

Researchers are finding that LLM performance drops as the context grows, well before a model's advertised limit, even when it finds the right facts. See the Chroma report[^1] and the arXiv paper[^2] if you're interested in digging deeper.

## The lab

Open [`labs/modules/03-budget/README.md`](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/03-budget/README.md). The commands are there, so I won't copy them here; this is what to watch for:

### Naive

([lab step a](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/03-budget/README.md#a-naive)) Ask the agent to make a swollen `AGENTS.md` shorter, with no budget and no list of what must survive:

- Notice what it cut, what it paraphrased, and what it kept.
- Consider the apply rule, the one that starts "Apply only from main." Agents love to tidy a long sentence into a short one.

### Measure

([lab step b](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/03-budget/README.md#b-measure)) Give the trim a number and a sort, then keep, move, or delete every line:

- Note that the budget is a byte count, so "short enough" stops being an opinion.
- See which lines are no-ops, which are a pinned value a command could print, and which are the same rule said twice.
- Observe that the apply rule has to come across word for word, on one line.

### Pause

We've been cutting for a while; what worries you most?

Mine: that I'll trim to the number and call it done. A file under budget isn't a file that's right, and a byte count can't tell you whether you cut a rule you needed. The checks below prove the named rules survived; the rest needs a human's call.

Share yours.

### Redirect

([lab step c](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/03-budget/README.md#c-redirect)) Move the long runbook behind a pointer so the agent reads it when it needs it:

- Marvel at how much of the file the runbook was, and how little the pointer costs.
- Notice that the pointer names the path and says when to read it, and holds none of the commands.

## The lever: Budget

The lever is **Budget**: a byte limit on everything always-on. Lines that fail the budget go to one of three places: **keep** (it earns its place), **move** (needed only sometimes, so it sits behind a pointer), or **delete** (a no-op, a duplicate, or a pinned fact that a command can print). And whatever you keep, you keep exactly: a verbatim rule is copied, never reworded.

!!! warning "Key Point"
    **Always-on lines must EARN THEIR PLACE, and the lines that matter are kept WORD FOR WORD.**

## The guard

The rule lives in `AGENTS.md`, but a rule in a prompt is a request, so two things sit outside the agent:

- **The byte count.** `wc -c AGENTS.md` is a fact, not an opinion, and the agent can't talk its way around it.
- **The checks.** You run `task lab:verify:3`, in your own terminal, and read the lines that matter most here:
  - **`m3.budget`** fails while `AGENTS.md` is over 2,048 bytes.
  - **`m3.verbatim`** fails unless the apply rule is still there, word for word.
  - **`m3.keeps.*`** fail if a rule that had to survive (probe-then-ask, the server dry-run recipe, or the Scope section) was trimmed away, or if the stale hand-off crept back.

Each line is `pass`, `fail`, or `error`. `error` means the check couldn't run, and never counts as a pass.

!!! note "Asterisk"
    Beware two limits:

    1. **The verifier checks the rules it knows about.** A rule it doesn't name can be cut or reworded, and every line still passes. The habit of asking "would I fight to keep this?" is yours to build.
    2. **A byte count says nothing about quality.** A 2,000-byte file can be all no-ops. The budget makes you choose; it doesn't choose well for you.

## Write the field note

Take the template in the [appendix](../appendix/field-notes.md): Belief, Failure, Rule, Guard. Use your own trim, save it as `field-note.md` in the lab, and share it too.

The test of a good one: someone else could reproduce the failure, and the guard isn't "remember to."

## Make it yours

Optional, and nothing checks it: the lab measured the file by hand, so in your own repo, give the budget a name by adding a task:

- **`task budget`** should:
  - print the byte count of each always-on file next to its limit;
  - exit non-zero if any file is over;
  - change nothing.

Then decide which lines in your repo are verbatim rules, and add a check that greps for each one. The grep is the point; the task never decides for you which lines matter.

This lesson chose 2KB as an arbitrary limit. This shouldn't be taken as an ideal or magic number to aspire to.

## Troubleshooting

See [the lab's troubleshooting](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/03-budget/README.md#troubleshooting).

## One final life truth

A paraphrase reads like the same rule until the one time the exception clause matters.

## Q/A

- Questions: share them, with the command you ran.

## Challenge

Take five minutes to run `wc -c` on your own repo's always-on file. Which line would you fight to keep, and which would you not miss?

Within seven days, move one runbook behind a pointer, and share the field note.

[^1]: Hong, Troynikov, and Huber, "Context Rot: How Increasing Input Tokens Impacts LLM Performance" (Chroma, 2025): https://research.trychroma.com/context-rot
[^2]: "Context Length Alone Hurts LLM Performance Despite Perfect Retrieval" (arXiv:2510.05381): https://arxiv.org/abs/2510.05381
