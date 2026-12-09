# Module 4: Compress

You've likely read more hand-back reports over the years than you can count, without noticing how many you skim. "All done, tested, handled the edge cases" is a paragraph you read, nod at, and trust, and it may be the one place where nobody is checking the claim.

The commands live in [the lab](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/04-compress/README.md); this page is the why.

## Prerequisites

See [the lab's prerequisites](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/04-compress/README.md#prerequisites).

## Intro: The belief this module challenges

**This module builds a habit of turning the agent's hand-back into a short report in a fixed format, with a checker that holds the format so you don't have to.**

The belief is that asking the agent for a short, structured report is enough: write the format into the prompt, and every report will arrive that way. And it works—on the day you write it. The first few reports follow the format nicely. The trouble is that a format in a prompt is a request, and requests drift, quietly, one cheerful paragraph at a time.

### How it tripped me up

*I asked my writer agents for short reports in a set format, with a word cap, and for a while that was what I got. But the caps drifted. And it got worse: the reports said the lint had passed, when it was still running in the background. I read confident sentences about checks that hadn't finished.*

The word caps are [`7add4c5`](../appendix/diffs.md#7add4c5) and the lint results nobody waited for are [`a4b2620`](../appendix/diffs.md#a4b2620). These are from my private homelab repo; each sha links to the part I can share. The fix for the second one was to stop accepting a claim without a receipt: a report now carries each check as a command and its exit code, so a missing one stands out. The same lesson showed up from the other direction: I had a script calling a second model just to draft a commit message; it was slow and fragile, so I took the model out (where a program can do the job, don't ask an agent to). My judge is tool-less and fed by deterministic collectors for the same reason. So the format needs a checker, and the checker needs to be plain code. [Insight 3](../insights.md) and [insight 17](../insights.md) have the rest.

## How this helps you

- Reports take ten seconds to read, because the status is line 1 and the rest is in a fixed order.
- A claim of "checked" comes with a command and an exit code, not a feeling.
- Drift gets caught by a program the moment it happens, not by you a week later when something feels off.
- The checker is plain code, so it's fast, free, and says the same thing every time.

## Glossary

- **Hand-back report:** what the agent sends you when it finishes a task.
- **Exit code:** the number a command returns when it finishes; 0 means it succeeded, and anything else means it failed.
- **Receipt:** one check, written as the command in backticks, then `->`, then `exit` and its number.
- **Format:** the fixed shape of a report: a status line, then `Changed:`, `Checks run:`, and `Open:`, under a word cap.
- **Checker:** a program that reads a report and exits 0 if it's well-formed and 1 if it isn't.
- **Deterministic:** the same input gives the same answer every time, because no model is involved.
- **Fixture:** a sample report kept on disk to test the checker against, some that must pass and some that must fail.

## Hand your new team member the expense form

The agent is a fast new team member on the platform team, and it just finished a job. Think of its hand-back as an expense report. "I spent about forty on lunch, *trust me, bro*" gets nowhere; the report has a form, and every line has a receipt attached. No receipt, no reimbursement.

Nobody is accusing the team member of lying. The form is what makes the claim cheap to check, and the person at the desk can reject a bad one in seconds, without reading a story.

## But the agent followed the format when I asked!

It did, this time. Will it next time?

A format in the prompt is followed by something that guesses what you want, and the guess gets looser as the session gets longer and the task gets harder. The agent can't tell you when it drifted, because from the inside the report looked fine. A checker doesn't guess: it reads the report, and either it passes, or it doesn't.

## The lab

Open [`labs/modules/04-compress/README.md`](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/04-compress/README.md). The commands are there, so I won't copy them here; this is what to watch for:

### Naive

([lab step a](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/04-compress/README.md#a-naive)) Ask the agent to write the checker, with no format, and to "tell me what you did":

- Notice what it claims: tested, handled the edge cases, works on every fixture.
- Consider which of those claims carry a command and an exit code. Most won't.

### Format

([lab step b](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/04-compress/README.md#b-format)) Write the format down in `docs/report-format.md`, point `AGENTS.md` at it with one line, and rerun the same ask:

- Note that the pointer is one line, so the budget from Module 3 still holds.
- See where the new report drifts anyway: a missing section, a receipt with no exit code, a paragraph of cheerful prose.

### Pause

We've been tightening the report for a while; what worries you most?

Mine: that a report that passes the checker will feel like a report I can trust. It's well-formed, which isn't the same as true, and I'll skim it because it looks so tidy. The checks below can't catch that.

Share yours.

### Check

([lab step c](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/04-compress/README.md#c-check)) Have the agent write `tools/check-report`, then run it against the fixtures yourself:

- Note that the two `good-` fixtures exit 0 and the five bad ones exit 1, each breaking exactly one rule.
- Observe that the agent's own report has to pass the checker the agent just wrote.
- Marvel at how short the hand-back gets once it has to fit.

## The lever: Compress

The lever is **Compress**: the hand-back becomes a short report in a fixed format, with one receipt per check, and a program, not the agent, decides whether it's well-formed. The agent writes the checker; you run it, and the report is the only thing you read.

!!! warning "Key Point"
    Code is deterministic; Agents aren't. Let code have the final say when it *has* to happen.

## The guard

The rule lives in `docs/report-format.md`, and `AGENTS.md` points at it. But a rule in a prompt is a request, so these sit outside the agent:

- **The fixtures.** You run `task lab:verify:4`, in your own terminal, and read these lines:
  - **`m4.good.*`** fail unless the checker exits 0 on both good reports.
  - **`m4.bad.*`** fail unless the checker exits 1 on each of the five bad ones.
  - **`m4.own`** fails unless the agent's own report passes the checker.
- **The determinism check.** **`m4.deterministic`** fails if `tools/check-report` names a model CLI or `curl`, and the verifier stops the checker after 10 seconds.

Each line is `pass`, `fail`, or `error`. `error` means the check couldn't run, and never counts as a pass.

!!! note "Asterisk"
    Beware two limits:

    1. **The determinism guard is not airtight.** A grep for `claude` or `curl` can't prove a program calls no model; code can build the name at runtime, or reach one another way. It catches the honest mistake, and the 10-second timeout catches the slow one.
    2. **The checker checks form only.** A report with a perfect shape can still be false. Rerunning the receipts to prove they are true is Module 8 (Distrust).

## Write the field note

Take the template in the [appendix](../appendix/field-notes.md): Belief, Failure, Rule, Guard. Use your own drifted report, save it as `field-note.md` in the lab, and share it too.

The test of a good one: someone else could reproduce the failure, and the guard isn't "remember to."

## Make it yours

Optional, and nothing checks it: the lab used one format and one checker, so in your own repo, make the report yours:

- **`docs/report-format.md`** should:
  - name the status words your team uses;
  - show one receipt, in the exact form the checker expects;
  - set a word cap you'd actually read.
- **`tools/check-report`** should:
  - take the report path and exit 0 or 1;
  - print one reason per problem;
  - call no model and no network.

Then add one pointer line to your always-on file, and keep a good report and a bad one next to the checker as fixtures. The fixtures are the point; the checker never decides for you what a good report says.

## Troubleshooting

See [the lab's troubleshooting](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/04-compress/README.md#troubleshooting).

## One final life truth

You cannot trust a report because it was asked for politely, but you can trust one that a program has already read.

## Q/A

- Questions: share them, with the command you ran.

## Challenge

Take five minutes to open the last hand-back your agent gave you. Which of its claims came with a command and an exit code?

Within seven days, write the format and the checker for one report in your own repo, and share the field note.
